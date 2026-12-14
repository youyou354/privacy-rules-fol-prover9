"""nl2p9.py -- a language model translates English into Prover9 formulas; Prover9 gives the label.
Python standard library only. The model runs on your machine with Ollama.

Usage, from the folder exercises/lecture2/en/:

    python nl2p9.py check                                   Ollama, the model and Prover9 answer?
    python nl2p9.py ask "What is first-order logic?"        one question to the model
    python nl2p9.py sentences ex1_sentences.txt --prompt prompts/sentences.txt --out model_ex1.txt
                                                            one formula per sentence (exercise 1)
    python nl2p9.py translate problems/p01.txt --prompt prompts/rules.txt
                                                            one problem: answer, formulas, label
    python nl2p9.py experiment problems --prompt prompts/rules.txt --out results.csv
                                                            every problem of a folder, against gold.csv

Options:
    --model NAME        the Ollama model (default: ministral-3:3b, or the variable OLLAMA_MODEL)
    --temperature T     0 = always the most likely answer (default 0)
    --seed N            the seed of the random choices (default 1)
    --normalize         repair the notation before Prover9 reads it (symbols, 'not', constants u-z)
    --refine N          up to N new requests when the answer cannot be read, with the error message
    --votes K           K translations at temperature 0.8, then the most frequent label
    --show-prompt       print the messages sent to the model

Every answer of the model is saved in the folder cache/: the same request is not sent twice, and
you can read what the model answered. Delete cache/ to ask again.
"""

import argparse
import collections
import csv
import hashlib
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

import p9

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.environ.get("NL2P9_CACHE", os.path.join(HERE, "cache"))
OLLAMA = os.environ.get("OLLAMA_HOST", "http://localhost:11434").rstrip("/")
DEFAULT_MODEL = os.environ.get("OLLAMA_MODEL", "ministral-3:3b")
HOSTED = os.environ.get("HF_BASE_URL", "https://router.huggingface.co/v1").rstrip("/")
HOSTED_PREFIX = "hf:"     # a model name starting with hf: is sent to Hugging Face, any other to Ollama
LOCAL_PREFIX = "local:"   # local:KEY runs on this computer's GPU (finetune/local_llm.py, KEY in finetune/models.json)
VOTE_TEMPERATURE = 0.8
MAX_TOKENS = 600          # the longest answer, in tokens: a model sometimes repeats itself without end
LABELS = ("True", "False", "Uncertain")


# ----------------------------------------------------------------------------- the model

class Model:
    """Sends messages to Ollama and keeps every answer in a cache folder."""

    def __init__(self, name, cache_dir):
        self.name, self.cache_dir = name, cache_dir
        self.calls = 0            # requests actually sent to the model
        self.cached = 0           # answers read from the cache
        self.seconds = 0.0        # time spent by the model (cached answers count their first time)

    def chat(self, messages, temperature=0.0, seed=1):
        hosted = self.name.startswith(HOSTED_PREFIX)
        if hosted:      # a model run by Hugging Face Inference Providers: hf:Qwen/Qwen2.5-72B-Instruct
            request = {"model": self.name[len(HOSTED_PREFIX):], "messages": messages,
                       "temperature": temperature, "seed": seed, "max_tokens": MAX_TOKENS}
        else:
            request = {"model": self.name, "messages": messages,
                       "options": {"temperature": temperature, "seed": seed, "num_predict": MAX_TOKENS}}
        key = hashlib.sha1(json.dumps(request, sort_keys=True).encode("utf-8")).hexdigest()[:16]
        path = os.path.join(self.cache_dir, key + ".json")
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                saved = json.load(f)
            self.cached += 1
            self.seconds += saved["seconds"]
            return saved["answer"]
        if os.environ.get("NL2P9_CACHE_ONLY"):          # replay a recorded run, never ask the model
            sys.exit(f"NL2P9_CACHE_ONLY is set and this request is not in {self.cache_dir}")
        start = time.perf_counter()
        usage = None
        if hosted:
            answer, usage = self._ask_hosted(request)
        elif self.name.startswith(LOCAL_PREFIX):
            answer = self._ask_local(request)
        else:
            answer = self._ask_ollama(request)
        seconds = time.perf_counter() - start
        self.calls += 1
        self.seconds += seconds
        os.makedirs(self.cache_dir, exist_ok=True)
        saved = dict(request, answer=answer, seconds=round(seconds, 3))
        if usage:
            saved["usage"] = usage          # tokens billed by the provider, to estimate the cost
        with open(path, "w", encoding="utf-8") as f:
            json.dump(saved, f, ensure_ascii=False, indent=1)
        return answer

    def _ask_local(self, request):
        """A Hugging Face model, possibly with a fine-tuned adapter, on this computer (needs torch, transformers, peft)."""
        sys.path.insert(0, HERE)
        from finetune import local_llm
        options = request["options"]
        return local_llm.generate(self.name[len(LOCAL_PREFIX):], request["messages"], options["temperature"],
                                  options["seed"], options["num_predict"])

    def _ask_ollama(self, request):
        body = dict(request, stream=False)
        try:
            with urllib.request.urlopen(urllib.request.Request(
                    OLLAMA + "/api/chat", data=json.dumps(body).encode("utf-8"),
                    headers={"Content-Type": "application/json"}), timeout=600) as response:
                return json.load(response)["message"]["content"]
        except urllib.error.HTTPError as error:
            sys.exit(f"Ollama error {error.code}: {error.read().decode('utf-8', 'replace')}\n"
                     f"Is the model downloaded? Run: ollama pull {self.name}")
        except urllib.error.URLError:
            sys.exit("Cannot reach Ollama. Start the Ollama application, or run: ollama serve")

    def _ask_hosted(self, request):
        """One chat completion from Hugging Face Inference Providers (OpenAI-compatible API).
        The access token comes from the environment only: it is never written to a file or to the cache."""
        token = os.environ.get("HF_TOKEN") or os.environ.get("HUGGING_FACE_HUB_TOKEN")
        if not token:
            sys.exit("Set the environment variable HF_TOKEN to a Hugging Face access token "
                     "(huggingface.co/settings/tokens, permission: make calls to Inference Providers).")
        data = json.dumps(dict(request, stream=False)).encode("utf-8")
        hints = {400: "the model is not served for chat, or the name is wrong",
                 401: "the token is wrong, or it may not call Inference Providers",
                 402: "the monthly credits are used up",
                 403: "the model is gated: accept its licence on its Hugging Face page",
                 404: "no provider serves this model"}
        for attempt in range(5):
            req = urllib.request.Request(HOSTED + "/chat/completions", data=data, headers={
                "Content-Type": "application/json", "Authorization": "Bearer " + token,
                "User-Agent": "nl2p9-course-project"})
            try:
                with urllib.request.urlopen(req, timeout=300) as response:
                    reply = json.load(response)
                return reply["choices"][0]["message"].get("content") or "", reply.get("usage")
            except urllib.error.HTTPError as error:
                detail = error.read().decode("utf-8", "replace")[:400]
                if error.code in (429, 500, 502, 503, 504) and attempt < 4:
                    time.sleep(5 * 2 ** attempt)          # busy or rate-limited: wait and try again
                    continue
                sys.exit(f"Hugging Face error {error.code} ({hints.get(error.code, 'see the message')}): {detail}")
            except (urllib.error.URLError, TimeoutError) as error:
                if attempt < 4:
                    time.sleep(5 * 2 ** attempt)
                    continue
                sys.exit(f"Cannot reach Hugging Face: {error}")


def read_text(path):
    """A prompt or problem file without its comment lines (lines starting with #)."""
    with open(path, encoding="utf-8") as f:
        lines = [line.rstrip("\n") for line in f if not line.lstrip().startswith("#")]
    text = "\n".join(lines).strip() + "\n"
    if "???" in text:
        sys.exit(f"{path} still contains ???: replace them first.")
    return text


# ----------------------------------------------------------------------------- reading the answer

def clean_line(line):
    """Remove the decoration a model adds around a formula: bullets, numbers, code marks, final period."""
    line = line.strip().strip("`").strip()
    line = re.sub(r"^(\*|•|\d+[.)])\s+", "", line)          # "* ", "• ", "1. ", "1) "
    line = re.sub(r"^-\s+(?=\S)", "", line)                  # "- formula" (a bullet, not a negation)
    line = line.strip()
    while line.endswith("."):
        line = line[:-1].rstrip()
    return line


def parse_answer(answer):
    """Find the formulas in the answer. Returns (premises, conclusion), or None if the format is wrong."""
    premises, conclusion, section = [], [], None
    for raw in answer.splitlines():
        title = re.sub(r"[^A-Za-z]", "", raw).upper()
        if title == "PREMISES":
            section = premises
            continue
        if title == "CONCLUSION":
            section = conclusion
            continue
        line = clean_line(raw)
        if section is not None and line:
            section.append(line)
    if not premises or len(conclusion) != 1:
        return None
    return premises, conclusion[0]


# ----------------------------------------------------------------------------- normalization

SYMBOLS = [("∀", "all "), ("∃", "exists "), ("¬", "-"), ("∧", "&"), ("∨", "|"), ("⟷", "<->"),
           ("↔", "<->"), ("⟶", "->"), ("→", "->"), ("⇒", "->"), ("≠", "!="), ("<=>", "<->"),
           ("=>", "->"), ("~", "-")]


def normalize_formula(formula):
    """Repair the notation only: the meaning chosen by the model is not changed."""
    for old, new in SYMBOLS:
        formula = formula.replace(old, new)
    formula = re.sub(r"\bnot\s+", "-", formula)                      # 'not p(x)'  ->  '-p(x)'
    formula = re.sub(r"\b(?:forall|ForAll|FORALL)\s+", "all ", formula)
    formula = re.sub(r"\b(?:Exists|EXISTS)\s+", "exists ", formula)
    formula = re.sub(r"\b(all|exists)\s+([a-z]\w*)\s*[.:,]\s*", r"\1 \2 ", formula)   # 'all x. p(x)'
    return formula.strip()


def rename_constants(formulas):
    """A name starting with u..z that no quantifier binds is a variable for Prover9.
    A name of two letters or more (victor, walden, yoko) is meant as a constant: rename it
    everywhere, victor -> c_victor. A single letter (x, y, z) is left alone: it is a variable whose
    quantifier is missing, and guessing a constant would change the meaning."""
    renamed = set()
    for formula in formulas:
        bound = set(re.findall(r"\b(?:all|exists)\s+([a-z]\w*)", formula))
        for name in re.findall(r"\b([u-z]\w+)\b(?!\s*\()", formula):
            if name not in bound and name not in ("all", "exists") and not re.fullmatch(r"[u-z]\d*", name):
                renamed.add(name)                                # x1, y2: variables too
    if not renamed:
        return formulas
    pattern = re.compile(r"\b(" + "|".join(sorted(map(re.escape, renamed), key=len, reverse=True)) + r")\b(?!\s*\()")
    return [pattern.sub(r"c_\1", f) for f in formulas]


def normalize(premises, conclusion):
    formulas = rename_constants([normalize_formula(f) for f in premises + [conclusion]])
    return formulas[:-1], formulas[-1]


# ----------------------------------------------------------------------------- Prover9

def to_input(premises, conclusion, comment=""):
    text = "".join(f"% {line}\n" for line in comment.strip().splitlines())
    text += "formulas(assumptions).\n" + "".join(f"  {f}.\n" for f in premises) + "end_of_list.\n\n"
    return text + "formulas(goals).\n" + f"  {conclusion}.\nend_of_list.\n"


def syntax_error(formulas, binary):
    """The first formula that Prover9 cannot read: (index, message), or None."""
    for i, formula in enumerate(formulas):
        if any(ord(c) > 126 for c in formula):
            return i, "the formula contains a character that is not ASCII"
        code, output, _ = p9.run_text("formulas(assumptions).\n  " + formula + ".\nend_of_list.\n", binary, 5)
        if code == 1:
            return i, p9.error_message(output) or "Prover9 cannot read this formula"
    together = "formulas(assumptions).\n" + "".join(f"  {f}.\n" for f in formulas) + "end_of_list.\n"
    code, output, _ = p9.run_text(together, binary, 5)
    if code == 1:                       # each formula is fine alone: a symbol with two arities
        return -1, p9.error_message(output)
    return None


FORMAT_FEEDBACK = ("Your answer does not follow the required format. Answer again with the line PREMISES, "
                   "one formula per line, the line CONCLUSION, and one formula.")


def error_feedback(index, formulas, message):
    where = f"formula {index + 1}: {formulas[index]}" if index >= 0 else "the formulas together"
    return (f"Prover9 cannot read {where}\nError: {message}\n"
            "Write the whole translation again, in the same format, and correct the error.")


def translate_once(model, system, problem, args, binary, temperature, seed, trace):
    """One translation, with refinement rounds. Returns a dict: status, label, formulas, answers."""
    messages = [{"role": "system", "content": system}, {"role": "user", "content": problem}]
    answers = []
    for round_ in range(args.refine + 1):
        if args.show_prompt and round_ == 0:
            for m in messages:
                trace(f"--- {m['role']} ---\n{m['content'].rstrip()}")
        answer = model.chat(messages, temperature, seed)
        answers.append(answer)
        trace(f"--- answer{'' if round_ == 0 else f' (round {round_ + 1})'} ---\n{answer.rstrip()}")
        parsed = parse_answer(answer)
        if parsed is None:
            status, feedback, formulas = "FORMAT", FORMAT_FEEDBACK, None
        else:
            premises, conclusion = normalize(*parsed) if args.normalize else parsed
            formulas = premises + [conclusion]
            error = syntax_error(formulas, binary)
            if error is None:
                label = p9.label_text(to_input(premises, conclusion), binary, 10)[0]
                return {"status": "OK", "label": label, "premises": premises, "conclusion": conclusion,
                        "answers": answers}
            status, feedback = "ERROR", error_feedback(error[0], formulas, error[1])
        if round_ < args.refine:
            trace(f"--- sent back to the model ---\n{feedback}")
            messages = messages + [{"role": "assistant", "content": answer}, {"role": "user", "content": feedback}]
    result = {"status": status, "label": status, "answers": answers}
    if formulas:
        result["premises"], result["conclusion"] = formulas[:-1], formulas[-1]
    return result


def answer_directly(model, system, problem, temperature, seed, trace):
    """No Prover9: the model gives the label itself (the last True / False / Uncertain of its answer)."""
    answer = model.chat([{"role": "system", "content": system}, {"role": "user", "content": problem}],
                        temperature, seed)
    trace(f"--- answer ---\n{answer.rstrip()}")
    found = re.findall(r"\b(True|False|Uncertain)\b", answer)
    label = found[-1] if found else "FORMAT"
    return {"status": "OK" if found else "FORMAT", "label": label, "answers": [answer]}


def translate(model, system, problem, args, binary, trace):
    """A translation, or K translations and a vote."""
    if getattr(args, "direct", False):
        result = answer_directly(model, system, problem, args.temperature, args.seed, trace)
        result["votes"] = [result["label"]]
        return result
    if args.votes <= 1:
        result = translate_once(model, system, problem, args, binary, args.temperature, args.seed, trace)
        result["votes"] = [result["label"]]
        return result
    results = []
    for k in range(args.votes):
        trace(f"===== translation {k + 1} of {args.votes} (temperature {VOTE_TEMPERATURE}, seed {args.seed + k})")
        results.append(translate_once(model, system, problem, args, binary, VOTE_TEMPERATURE, args.seed + k, trace))
    votes = [r["label"] for r in results]
    valid = [v for v in votes if v in LABELS]
    winner = collections.Counter(valid or votes).most_common(1)[0][0]
    chosen = next(r for r in results if r["label"] == winner)
    return dict(chosen, votes=votes, label=winner)


# ----------------------------------------------------------------------------- commands

def cmd_check(args):
    binary = p9.find_prover9()
    print("Prover9:", binary)
    try:
        with urllib.request.urlopen(OLLAMA + "/api/tags", timeout=10) as response:
            names = [m["name"] for m in json.load(response)["models"]]
    except urllib.error.URLError:
        sys.exit("Ollama:  not reachable. Start the Ollama application, or run: ollama serve")
    print("Ollama:  running, models:", ", ".join(names) or "none")
    if args.model not in names:
        sys.exit(f"The model {args.model} is not downloaded. Run: ollama pull {args.model}")
    model = Model(args.model, CACHE)
    answer = model.chat([{"role": "user", "content": "Answer with one word: what is the capital of France?"}])
    print(f"Model:   {args.model} answers: {answer.strip()}")
    print("OK")


def cmd_ask(args):
    model = Model(args.model, CACHE)
    messages = [{"role": "system", "content": read_text(args.system)}] if args.system else []
    messages.append({"role": "user", "content": args.question})
    print(model.chat(messages, args.temperature, args.seed).strip())


def cmd_sentences(args):
    model = Model(args.model, CACHE)
    system = read_text(args.prompt)
    with open(args.file, encoding="utf-8") as f:
        lines = [line.strip() for line in f if line.strip() and not line.lstrip().startswith("#")]
    vocabulary = [l for l in lines if l.lower().startswith("vocabulary")]
    out = [f"% Formulas written by {args.model} with the prompt {args.prompt}\n"]
    for line in lines:
        match = re.match(r"(s\d+)\s*[:=]\s*(.+)", line)
        if not match:
            continue
        name, sentence = match.groups()
        question = "\n".join(vocabulary + [f"Sentence: {sentence}"])
        answer = model.chat([{"role": "system", "content": system}, {"role": "user", "content": question}],
                            args.temperature, args.seed)
        formula = next((clean_line(l) for l in answer.splitlines() if clean_line(l)), "")
        formula = re.sub(r"^(?:formula|answer)\s*:\s*", "", formula, flags=re.I)
        if args.normalize:
            formula = rename_constants([normalize_formula(formula)])[0]
        print(f"{name}: {sentence}\n    {formula}")
        out.append(f"% {name}. {sentence}\n{name} = {formula}\n")
    with open(args.out, "w", encoding="utf-8") as f:
        f.write("\n".join(out))
    print(f"\nwritten to {args.out}   ({model.calls} requests, {model.cached} from the cache, "
          f"{model.seconds:.1f} s of model time)")


def cmd_translate(args):
    binary = p9.find_prover9()
    model = Model(args.model, CACHE)
    problem = read_text(args.problem)
    print(f"--- problem ---\n{problem.rstrip()}")
    result = translate(model, read_text(args.prompt), problem, args, binary, print)
    print("--- result ---")
    if "premises" in result:
        name = os.path.splitext(os.path.basename(args.problem))[0]
        os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
        path = os.path.join(HERE, "out", name + ".in")
        with open(path, "w", encoding="utf-8") as f:
            f.write(to_input(result["premises"], result["conclusion"], problem))
        print(f"formulas written to out/{name}.in")
    if args.votes > 1:
        print("labels of the translations:", ", ".join(result["votes"]))
    print(f"status: {result['status']}    label: {result['label']}")
    print(f"({model.calls} requests, {model.cached} from the cache, {model.seconds:.1f} s of model time)")


def cmd_experiment(args):
    binary = p9.find_prover9()
    model = Model(args.model, CACHE)
    system = read_text(args.prompt)
    gold_path = args.gold or os.path.join(args.folder, "gold.csv")
    with open(gold_path, encoding="utf-8") as f:
        gold = {row["file"]: row["gold"] for row in csv.DictReader(f)}
    files = sorted(n for n in os.listdir(args.folder) if n.endswith(".txt"))
    rows = []
    print(f"model {args.model}, prompt {args.prompt}, normalize {'on' if args.normalize else 'off'}, "
          f"refine {args.refine}, votes {args.votes}\n")
    print(f"{'problem':10} {'status':7} {'label':10} {'gold':10}")
    for name in files:
        before = model.seconds
        result = translate(model, system, read_text(os.path.join(args.folder, name)), args, binary, lambda _: None)
        want = gold.get(name, "")
        ok = result["label"] == want
        print(f"{name[:-4]:10} {result['status']:7} {result['label']:10} {want:10} {'ok' if ok else ''}")
        rows.append({"problem": name, "status": result["status"], "label": result["label"], "gold": want,
                     "correct": int(ok), "votes": " ".join(result["votes"]),
                     "model_seconds": round(model.seconds - before, 2)})
    n = len(rows)
    count = collections.Counter(r["status"] for r in rows)
    print(f"\ncorrect labels: {sum(r['correct'] for r in rows)}/{n}     "
          f"OK {count['OK']}, ERROR {count['ERROR']}, FORMAT {count['FORMAT']}")
    print(f"requests: {model.calls} sent, {model.cached} from the cache; model time {model.seconds:.0f} s")
    if args.out:
        with open(args.out, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
        print("results written to", args.out)


def main(argv=None):
    parser = argparse.ArgumentParser(description="English to Prover9 with a language model.")
    sub = parser.add_subparsers(dest="command", required=True)
    commands = {"check": cmd_check, "ask": cmd_ask, "sentences": cmd_sentences,
                "translate": cmd_translate, "experiment": cmd_experiment}
    for name in commands:
        p = sub.add_parser(name)
        p.add_argument("--model", default=DEFAULT_MODEL)
        p.add_argument("--temperature", type=float, default=0.0)
        p.add_argument("--seed", type=int, default=1)
        if name == "ask":
            p.add_argument("question")
            p.add_argument("--system", help="a prompt file sent as system message")
        if name == "sentences":
            p.add_argument("file")
            p.add_argument("--out", default="model_ex1.txt")
        if name == "translate":
            p.add_argument("problem")
        if name == "experiment":
            p.add_argument("folder")
            p.add_argument("--gold")
            p.add_argument("--out")
        if name in ("sentences", "translate", "experiment"):
            p.add_argument("--prompt", required=True)
            p.add_argument("--normalize", action="store_true")
        if name in ("translate", "experiment"):
            p.add_argument("--refine", type=int, default=0)
            p.add_argument("--votes", type=int, default=1)
            p.add_argument("--show-prompt", action="store_true")
            p.add_argument("--direct", action="store_true",
                           help="no Prover9: the model answers True, False or Uncertain itself")
    args = parser.parse_args(argv)
    commands[args.command](args)


if __name__ == "__main__":
    main()
