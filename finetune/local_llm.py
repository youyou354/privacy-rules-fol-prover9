"""local_llm.py -- run a Hugging Face model (plus an optional LoRA adapter) on this computer for run.py.

A model name `local:KEY` in run.py / nl2p9.py is looked up as KEY in finetune/models.json:

    {"qwen2.5-1.5b-ft": {"base": "Qwen/Qwen2.5-1.5B-Instruct", "adapter": "finetune/adapters/qwen2.5-1.5b-ft"}}

The base model is loaded in 4 bits on a CUDA GPU (the same way as in training), in float32 on a CPU.
Greedy decoding, no repetition penalty: the same settings for the base model and the tuned one,
so the only difference between `...-base` and `...-ft` is the adapter.
Answers go to the same cache folder as the Ollama ones, so a machine without a GPU can replay them.
"""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
_LOADED = {}


def _config(key):
    path = os.environ.get("LOCAL_LLM_REGISTRY", os.path.join(HERE, "models.json"))
    with open(path, encoding="utf-8") as f:
        registry = json.load(f)
    if key not in registry:
        sys.exit(f"local:{key} is not in {path}. Known names: {', '.join(registry)}")
    return registry[key]


def _load(key):
    if key in _LOADED:
        return _LOADED[key]
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    config = _config(key)
    tok = AutoTokenizer.from_pretrained(config["base"])
    kwargs = {}
    if torch.cuda.is_available() and os.environ.get("LOCAL_LLM_4BIT", "1") != "0":
        from transformers import BitsAndBytesConfig
        compute = torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16
        kwargs.update(dtype=compute, device_map={"": 0}, quantization_config=BitsAndBytesConfig(
            load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_use_double_quant=True, bnb_4bit_compute_dtype=compute))
    else:
        kwargs.update(dtype=torch.float32)
    model = AutoModelForCausalLM.from_pretrained(config["base"], **kwargs)
    if config.get("adapter"):
        from peft import PeftModel
        adapter = config["adapter"]
        adapter = adapter if os.path.isabs(adapter) else os.path.join(ROOT, adapter)
        if not os.path.exists(os.path.join(adapter, "adapter_config.json")):
            sys.exit(f"No adapter in {adapter}. Train it first (finetune/train.py).")
        model = PeftModel.from_pretrained(model, adapter)
    model.eval()
    print(f"[local:{key}] loaded on {model.device}", file=sys.stderr, flush=True)
    _LOADED[key] = (tok, model)
    return _LOADED[key]


def generate(key, messages, temperature=0.0, seed=1, max_new_tokens=600):
    import torch
    tok, model = _load(key)
    text = tok.apply_chat_template(messages, add_generation_prompt=True, tokenize=False)
    inputs = tok(text, return_tensors="pt", add_special_tokens=False).to(model.device)
    settings = {"max_new_tokens": max_new_tokens, "pad_token_id": tok.pad_token_id or tok.eos_token_id,
                "repetition_penalty": 1.0}
    if temperature and temperature > 0:
        torch.manual_seed(seed)
        settings.update(do_sample=True, temperature=temperature)
    else:
        settings.update(do_sample=False, temperature=None, top_p=None, top_k=None)
    with torch.no_grad():
        output = model.generate(**inputs, **settings)
    return tok.decode(output[0, inputs["input_ids"].shape[1]:], skip_special_tokens=True)
