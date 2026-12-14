"""train.py -- QLoRA fine-tuning of a small chat model on finetune/data/train.jsonl.

    python finetune/train.py --model Qwen/Qwen2.5-1.5B-Instruct --out finetune/adapters/qwen2.5-1.5b-ft

Made for a 6 GB laptop GPU: the base model is loaded in 4 bits (nf4), only small LoRA matrices are trained,
one example per step (16 steps are added up before each update), gradient checkpointing, and the output
layer is computed only for the answer tokens. Loss is computed on the answer only, never on the prompt.

The prompt of every example is the very prompt run.py sends (finetune/prompts.py).

    --max-minutes N   stop after N minutes (the adapter is saved at the end of every epoch and at the stop)
    --cpu-test        no GPU, no 4 bits: only to test the script on a computer without CUDA
"""

import argparse
import json
import math
import os
import random
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

import torch  # noqa: E402

from finetune import prompts  # noqa: E402


def load_jsonl(path, limit=None):
    with open(path, encoding="utf-8") as f:
        rows = [json.loads(line) for line in f if line.strip()]
    return rows[:limit] if limit else rows


def encode(tok, row, max_len):
    """(prompt token ids, answer token ids) or None when the example is longer than max_len."""
    messages = prompts.messages(row["task"], row["text"])
    prompt_text = tok.apply_chat_template(messages, add_generation_prompt=True, tokenize=False)
    full_text = tok.apply_chat_template(messages + [{"role": "assistant", "content": row["answer"]}], tokenize=False)
    if not full_text.startswith(prompt_text):
        sys.exit("The chat template does not start the assistant turn with the generation prompt: "
                 "this script cannot mask the prompt for this model.")
    prompt = tok(prompt_text, add_special_tokens=False)["input_ids"]
    answer = tok(full_text[len(prompt_text):], add_special_tokens=False)["input_ids"]
    return None if len(prompt) + len(answer) > max_len else (prompt, answer)


def example_loss(model, prompt, answer, device, autocast_dtype):
    ids = torch.tensor([prompt + answer], device=device)
    with torch.autocast(device_type=device.type, dtype=autocast_dtype, enabled=autocast_dtype is not None):
        # logits only for the last len(answer)+1 positions: the output layer is the memory hog (150k words)
        out = model(input_ids=ids, logits_to_keep=len(answer) + 1)
    logits = out.logits[0, :-1].float()
    return torch.nn.functional.cross_entropy(logits, torch.tensor(answer, device=device))


@torch.no_grad()
def dev_loss(model, examples, device, autocast_dtype):
    model.eval()
    losses = [example_loss(model, p, a, device, autocast_dtype).item() for p, a in examples]
    model.train()
    return sum(losses) / max(1, len(losses))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--model", required=True, help="Hugging Face model id or a local folder")
    parser.add_argument("--out", required=True, help="folder for the LoRA adapter")
    parser.add_argument("--data", default=os.path.join(HERE, "data"))
    parser.add_argument("--epochs", type=float, default=2)
    parser.add_argument("--lr", type=float, default=2e-4)
    parser.add_argument("--rank", type=int, default=16)
    parser.add_argument("--accum", type=int, default=16, help="examples added up before each update")
    parser.add_argument("--max-len", type=int, default=1024)
    parser.add_argument("--max-minutes", type=float, default=0, help="0 = no limit")
    parser.add_argument("--dev-examples", type=int, default=48)
    parser.add_argument("--limit", type=int, help="use only the first N training examples (tests)")
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--cpu-test", action="store_true")
    args = parser.parse_args()

    from peft import LoraConfig, get_peft_model
    from transformers import AutoModelForCausalLM, AutoTokenizer, get_cosine_schedule_with_warmup

    random.seed(args.seed)
    torch.manual_seed(args.seed)
    if args.cpu_test:
        device, compute, autocast_dtype = torch.device("cpu"), torch.float32, None
    else:
        if not torch.cuda.is_available():
            sys.exit("No CUDA GPU visible to PyTorch. Install the CUDA build of torch (see finetune/README.md).")
        device = torch.device("cuda")
        compute = torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16
        autocast_dtype = compute
        props = torch.cuda.get_device_properties(0)
        print(f"GPU: {props.name}, {props.total_memory / 2**30:.1f} GiB, compute dtype {compute}", flush=True)

    tok = AutoTokenizer.from_pretrained(args.model)
    train_rows = load_jsonl(os.path.join(args.data, "train.jsonl"), args.limit)
    dev_rows = load_jsonl(os.path.join(args.data, "dev.jsonl"))
    random.Random(0).shuffle(dev_rows)
    train = [e for e in (encode(tok, r, args.max_len) for r in train_rows) if e]
    dev = [e for e in (encode(tok, r, args.max_len) for r in dev_rows[:args.dev_examples]) if e]
    skipped = len(train_rows) - len(train)
    tokens_per_epoch = sum(len(p) + len(a) for p, a in train)
    print(f"{len(train)} training examples ({skipped} longer than {args.max_len} tokens skipped), "
          f"{tokens_per_epoch / 1e6:.2f}M tokens per epoch, {len(dev)} dev examples", flush=True)

    kwargs = {"dtype": compute}
    if not args.cpu_test:
        from transformers import BitsAndBytesConfig
        kwargs.update(device_map={"": 0}, quantization_config=BitsAndBytesConfig(
            load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_use_double_quant=True, bnb_4bit_compute_dtype=compute))
    model = AutoModelForCausalLM.from_pretrained(args.model, **kwargs)
    model.config.use_cache = False
    model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})
    model.enable_input_require_grads()
    model = get_peft_model(model, LoraConfig(
        r=args.rank, lora_alpha=2 * args.rank, lora_dropout=0.05, task_type="CAUSAL_LM",
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]))
    model.print_trainable_parameters()
    model.train()

    params = [p for p in model.parameters() if p.requires_grad]
    optimizer = torch.optim.AdamW(params, lr=args.lr, weight_decay=0.0)
    steps_per_epoch = math.ceil(len(train) / args.accum)
    total_steps = max(1, round(steps_per_epoch * args.epochs))
    scheduler = get_cosine_schedule_with_warmup(optimizer, max(1, total_steps // 20), total_steps)
    scaler = torch.amp.GradScaler("cuda", enabled=(not args.cpu_test and compute == torch.float16))

    os.makedirs(args.out, exist_ok=True)
    log = {"model": args.model, "args": vars(args), "steps": [], "dev": [], "stopped_early": False}

    def save(tag):
        model.save_pretrained(args.out)
        log["saved"] = tag
        with open(os.path.join(args.out, "train_log.json"), "w", encoding="utf-8") as f:
            json.dump(log, f, indent=1)

    if dev:
        log["dev"].append({"step": 0, "loss": round(dev_loss(model, dev, device, autocast_dtype), 4)})
        print(f"dev loss before training: {log['dev'][-1]['loss']}", flush=True)

    start = time.time()
    step, window, order_seed = 0, [], 0
    done = False
    try:
        while not done:
            order = list(range(len(train)))
            random.Random(args.seed + order_seed).shuffle(order)
            order_seed += 1
            for chunk_start in range(0, len(order), args.accum):
                chunk = order[chunk_start:chunk_start + args.accum]
                for i in chunk:
                    prompt, answer = train[i]
                    loss = example_loss(model, prompt, answer, device, autocast_dtype)
                    scaler.scale(loss / len(chunk)).backward()
                    window.append(loss.item())
                scaler.unscale_(optimizer)
                torch.nn.utils.clip_grad_norm_(params, 1.0)
                scaler.step(optimizer)
                scaler.update()
                scheduler.step()
                optimizer.zero_grad(set_to_none=True)
                step += 1
                elapsed = time.time() - start
                if step % 5 == 0 or step == total_steps:
                    mean = sum(window) / len(window)
                    window = []
                    eta = elapsed / step * (total_steps - step)
                    memory = f", peak GPU memory {torch.cuda.max_memory_allocated() / 2**30:.1f} GiB" if device.type == "cuda" else ""
                    print(f"step {step}/{total_steps}  loss {mean:.3f}  lr {scheduler.get_last_lr()[0]:.1e}  "
                          f"{elapsed / 60:.1f} min elapsed, about {eta / 60:.0f} min left{memory}", flush=True)
                    log["steps"].append({"step": step, "loss": round(mean, 4), "minutes": round(elapsed / 60, 2)})
                if step % steps_per_epoch == 0 or step == total_steps:
                    if dev:
                        log["dev"].append({"step": step, "loss": round(dev_loss(model, dev, device, autocast_dtype), 4)})
                        print(f"dev loss at step {step}: {log['dev'][-1]['loss']}", flush=True)
                    save(f"step {step}")
                if step >= total_steps:
                    done = True
                    break
                if args.max_minutes and elapsed > args.max_minutes * 60:
                    log["stopped_early"] = True
                    print(f"time limit of {args.max_minutes} minutes reached, stopping at step {step}", flush=True)
                    done = True
                    break
    except torch.cuda.OutOfMemoryError:
        sys.exit("Out of GPU memory. Close other programs that use the GPU, or run again with --max-len 768, "
                 "or use the smaller model.")
    save(f"final, step {step}")
    print(f"done in {(time.time() - start) / 60:.1f} min, adapter saved in {args.out}", flush=True)


if __name__ == "__main__":
    main()
