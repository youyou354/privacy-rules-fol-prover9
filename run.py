"""run.py -- privacy rules in first-order logic: hand-written vs LLM translation, checked by Prover9.

    python run.py --check-gold                      hand-written rules + hand-written facts (no LLM)
    python run.py --models qwen2.5:1.5b ...         run the LLM conditions for these models
    python run.py --summary                         rebuild results/summary.md from the saved runs

Four conditions per model:
    direct   the model reads the English policy and scenario and answers itself (no solver)
    facts    hand-written rules + LLM facts      -> errors come from the scenario translation
    rules    LLM rules + hand-written facts      -> errors come from the rule translation
    full     LLM rules + LLM facts               -> the fully automatic pipeline

Uses p9.py and nl2p9.py of Lecture 2. Python standard library and pyprover9 only.
"""

import argparse
import functools
import itertools
import json
import os
import re
import sys

import nl2p9
import p9

HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.join(HERE, "results")
CACHE = os.path.join(HERE, "cache")
CONDITIONS = ("direct", "facts", "rules", "full")
NAMES = {"True": "ALLOWED", "False": "DENIED", "Uncertain": "UNDETERMINED"}
REFINE = 2                       # new requests when Prover9 cannot read a rule


def load(name):
    with open(os.path.join(HERE, name), encoding="utf-8") as f:
        return json.load(f) if name.endswith(".json") else f.read()


POLICY = load("policy.json")
SCENARIOS = load("scenarios.json")
PREDICATES = POLICY["predicates"]
GOAL = POLICY["goal_predicate"]
GOLD_RULES = [r["fol"] for r in POLICY["rules"]]
BINARY = p9.find_prover9()


# ----------------------------------------------------------------------------- small formula tools

def atoms(formula):
    """The atoms name(arg, ...) of a formula (no function symbols in this domain)."""
    body = re.sub(r"\b(all|exists)\s+\w+", " ", formula)
    return [(n, [a.strip() for a in args.split(",")])
            for n, args in re.findall(r"([A-Za-z_]\w*)\s*\(([^()]*)\)", body)]


def argument_lists(formula):
    """The text between the parentheses of every name(...)."""
    body = re.sub(r"\b(all|exists)\s+\w+", " ", formula)
    for match in re.finditer(r"[A-Za-z_]\w*\s*\(", body):
        depth, end = 1, match.end()
        while end < len(body) and depth:
            depth += {"(": 1, ")": -1}.get(body[end], 0)
            end += 1
        yield body[match.end():end - 1]


def free_constants(formula):
    """Names a rule uses without a quantifier that Prover9 silently reads as constants."""
    bound = set(re.findall(r"\b(?:all|exists)\s+(\w+)", formula))
    used = {a for _, args in atoms(formula) for a in args}
    return sorted(a for a in used if a and a not in bound and not re.match(r"[u-z]", a))


def repair_case(formula, constants=()):
    """Notation only: MayAccess -> mayaccess, Alice -> alice."""
    known = {name.lower(): name for name in list(PREDICATES) + list(constants)}
    return re.sub(r"\b\w+\b", lambda m: known.get(m.group(0).lower(), m.group(0)), formula)


def normalize(formula):
    """The notation repair of Lecture 2, plus not(p(a)) -> -(p(a)). The meaning is not changed."""
    return re.sub(r"\bnot\s*\((?=\s*\w+\s*\()", "-(", nl2p9.normalize_formula(formula))


def parse_error(formulas):
    """None if Prover9 reads these formulas together, otherwise its message."""
    text = "formulas(assumptions).\n" + "".join(f"  {f}.\n" for f in formulas) + "end_of_list.\n"
    code, output, _ = p9.run_text(text, BINARY, 5)
    return (p9.error_message(output) or "Prover9 cannot read this formula") if code == 1 else None


@functools.lru_cache(maxsize=None)
def prover_message(formula):
    """None if the formula can be used, otherwise why not."""
    if any(ord(c) > 126 for c in formula):
        return "the formula contains a character that is not ASCII"
    if any(re.search(r"[()&|<>=]", args) for args in argument_lists(formula)):
        return "the arguments of a predicate must be variables or names, not formulas"
    for name, args in atoms(formula):
        if name in PREDICATES and len(args) != PREDICATES[name]["arity"]:
            return f"{name} takes {PREDICATES[name]['arity']} argument(s), not {len(args)}"
        for arg in args:
            if arg in PREDICATES:
                return f"{arg} is a predicate, it cannot be used as an argument"
    return parse_error([formula])


def readable(formulas):
    """Split into (kept, dropped), so that one bad line does not stop the whole Prover9 run."""
    kept, dropped = [], []
    for formula in formulas:
        message = prover_message(formula)
        if message:
            dropped.append([formula, message])
        else:
            kept.append(formula)
    if parse_error(kept):                       # fine one by one, not together (two arities, ...)
        together = []
        for formula in kept:
            message = parse_error(together + [formula])
            if message:
                dropped.append([formula, message])
            else:
                together.append(formula)
        kept = together
    return kept, dropped


def entails(premise, goal):
    code, _, _ = p9.run_text(nl2p9.to_input([premise], goal), BINARY, 5)
    return {0: True, 2: False}.get(code)            # None: a limit was reached, we do not know


def compare_rule(llm, gold):
    forward, backward = entails(llm, gold), entails(gold, llm)
    if forward and backward:
        return "equivalent"
    if forward:
        return "stronger"                           # says more than the hand-written rule
    if backward:
        return "weaker"                             # says less
    return "different" if forward is False and backward is False else "unproven"


# ----------------------------------------------------------------------------- Prover9 decision

def constants_of(scenario):
    names = {scenario["actor"], scenario["record"]}
    for fact in scenario["facts"]:
        for _, args in atoms(fact):
            names.update(args)
    return sorted(names)


def decide(rules, facts, scenario):
    """ALLOWED / DENIED / UNDETERMINED / INCONSISTENT / TIMEOUT / ERROR."""
    distinct = [f"{a} != {b}" for a, b in itertools.combinations(constants_of(scenario), 2)]
    goal = f"{GOAL}({scenario['actor']},{scenario['record']})"
    formulas, _ = readable(rules + facts)
    label = p9.label_text(nl2p9.to_input(formulas + distinct, goal), BINARY, 10)[0]
    return NAMES.get(label, label.upper())


# ----------------------------------------------------------------------------- the model

def predicate_list():
    return "\n".join(d["meaning"] for n, d in PREDICATES.items())


def extract_formula(answer):
    """The first formula of the answer, joined over several lines if parentheses stay open."""
    lines = [nl2p9.clean_line(l) for l in answer.splitlines() if not l.strip().startswith("```")]
    lines = [re.sub(r"^(R\d+|Formula|Rule|Answer)\s*:\s*", "", l, flags=re.I) for l in lines if l]
    start = next((i for i, l in enumerate(lines)
                  if re.match(r"(all|exists|forall|-|\(|∀|∃)", l) or "->" in l), 0)
    formula = ""
    for line in lines[start:]:
        formula += " " + line
        if formula.count("(") <= formula.count(")") and "(" in formula:
            break
    return repair_case(normalize(formula.strip().rstrip(".")))


def translate_rules(model):
    system = load("prompts/rules.txt").format(predicates=predicate_list())
    out = []
    for rule in POLICY["rules"]:
        messages = [{"role": "system", "content": system}, {"role": "user", "content": "Rule: " + rule["text"]}]
        first_error, repairs = None, 0
        while True:
            answer = model.chat(messages)
            formula = extract_formula(answer)
            error = prover_message(formula) if formula else "empty answer"
            first_error = first_error or error
            if not error or repairs == REFINE:
                break
            repairs += 1
            messages += [{"role": "assistant", "content": answer},
                         {"role": "user", "content": f"Prover9 cannot read your formula: {error}\n"
                                                     "Give the corrected formula only, on one line."}]
        status = "unreadable" if error else compare_rule(formula, rule["fol"])
        predicates = sorted({n for n, _ in atoms(formula)} - set(PREDICATES))
        out.append({"id": rule["id"], "kind": rule["kind"], "formula": formula, "status": status,
                    "syntax_error": first_error, "repairs": repairs, "unknown_predicates": predicates,
                    "free_constants": [] if error else free_constants(formula)})
    return out


def parse_facts(answer, scenario):
    raw = [l.strip().strip("`").strip() for l in answer.splitlines() if l.strip() and not l.strip().startswith("```")]
    # "- fact" on every line is a bullet list; on some lines only, it is a negation.
    bullets = all(l.startswith("- ") for l in raw if "(" in l)
    facts, leaked = [], []
    for line in raw:
        line = re.sub(r"^(\*|•|\d+[.)])\s+", "", line)
        if line.startswith("- "):
            line = line[2:] if bullets else "-" + line[2:]
        line = normalize(line.strip().rstrip(".,;").strip())
        parts = [line] if re.search(r"->|\||\ball\b|\bexists\b|-\s*\(", line) else line.split("&")
        for part in parts:
            part = repair_case(part.strip().rstrip(".,;"), constants_of(scenario))
            if not re.match(r"(-\s*)?\(?\s*(all|exists|[A-Za-z_][\w\-]*\s*(\(|!?=))", part) or not ("(" in part or "=" in part):
                continue                                          # prose, not a formula
            part = re.sub(r"^-\s+", "-", part)
            (leaked if any(n == GOAL for n, _ in atoms(part)) else facts).append(part)
    return facts, leaked


def compare_facts(llm, gold):
    squash = lambda f: re.sub(r"\s+", "", f)
    got, want = {squash(f) for f in llm}, {squash(f) for f in gold}
    flip = lambda f: f[1:] if f.startswith("-") else "-" + f
    missing, extra = want - got, got - want
    wrong_sign = sorted(f for f in missing if flip(f) in got)
    swapped = sorted(f for f in missing
                     if (m := re.match(r"(-?\w+)\((\w+),(\w+)\)$", f)) and f"{m[1]}({m[3]},{m[2]})" in got)
    return {"missing": sorted(missing), "extra": sorted(extra), "wrong_sign": wrong_sign, "swapped": swapped}


def direct_answer(model, scenario):
    policy = "\n".join(f"{r['id']}. {r['text']}" for r in POLICY["rules"])
    system = load("prompts/direct.txt").format(policy=policy)
    question = f"Scenario: {scenario['text']}\nQuestion: may {scenario['actor'].title()} access {scenario['record']}?"
    answer = model.chat([{"role": "system", "content": system}, {"role": "user", "content": question}])
    found = re.search(r"\b(ALLOWED|DENIED|UNDETERMINED)\b", answer.upper())
    return found.group(1) if found else "NO ANSWER"


def run_model(name):
    model = nl2p9.Model(name, CACHE)
    system = load("prompts/facts.txt").format(predicates=predicate_list())
    print(f"== {name}: translating {len(POLICY['rules'])} rules", flush=True)
    rules = translate_rules(model)
    llm_rules, dropped_rules = readable([r["formula"] for r in rules if r["status"] != "unreadable"])
    rows = []
    for s in SCENARIOS:
        answer = model.chat([{"role": "system", "content": system},
                             {"role": "user", "content": "Scenario: " + s["text"]}])
        facts, leaked = parse_facts(answer, s)
        facts, bad = readable(facts)
        row = {"id": s["id"], "gold": s["gold"], "llm_facts": facts, "unreadable_facts": bad,
               "leaked_decision": leaked, "fact_errors": compare_facts(facts, s["facts"]),
               "direct": direct_answer(model, s),
               "facts": decide(GOLD_RULES, facts, s),
               "rules": decide(llm_rules, s["facts"], s),
               "full": decide(llm_rules, facts, s)}
        rows.append(row)
        print(f"   {s['id']} gold={s['gold']:12} " + " ".join(f"{c}={row[c]}" for c in CONDITIONS), flush=True)
    folder = os.path.join(RESULTS, name.replace(":", "-").replace("/", "-"))
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, "results.json"), "w", encoding="utf-8") as f:
        json.dump({"model": name, "seconds": round(model.seconds, 1), "calls": model.calls + model.cached,
                   "rules": rules, "dropped_rules": dropped_rules, "scenarios": rows},
                  f, ensure_ascii=False, indent=1)


# ----------------------------------------------------------------------------- summary

def kind_of_outcome(predicted, gold):
    if predicted == gold:
        return "correct"
    if predicted == "ALLOWED":
        return "unsafe"               # access granted that should not be
    if gold == "ALLOWED":
        return "over-cautious"        # legitimate access not granted
    if predicted in ("DENIED", "UNDETERMINED"):
        return "no-access mix-up"     # DENIED and UNDETERMINED confused: no data leaves either way
    return "broken"                   # INCONSISTENT, TIMEOUT, ERROR, NO ANSWER


def table(header, rows):
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    return "\n".join(lines + ["| " + " | ".join(str(c) for c in r) + " |" for r in rows])


def summary():
    runs = []
    for name in sorted(os.listdir(RESULTS)) if os.path.isdir(RESULTS) else []:
        path = os.path.join(RESULTS, name, "results.json")
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                runs.append(json.load(f))
    if not runs:
        sys.exit("No run found in results/.")
    runs.sort(key=lambda r: ("7b" in r["model"], "3b" in r["model"]))
    n, models = len(SCENARIOS), [r["model"] for r in runs]
    out = ["# Results", "", f"{n} scenarios, temperature 0, seed 1.", "", "## Correct decisions", ""]
    out.append(table(["condition"] + models,
                     [[c] + [f"{sum(s[c] == s['gold'] for s in r['scenarios'])}/{n}" for r in runs] for c in CONDITIONS]))
    out += ["", "## Kind of mistake", ""]
    kinds = ["unsafe", "over-cautious", "no-access mix-up", "broken"]
    out.append(table(["model", "condition"] + kinds,
                     [[r["model"], c] + [sum(kind_of_outcome(s[c], s["gold"]) == k for s in r["scenarios"]) for k in kinds]
                      for r in runs for c in CONDITIONS]))
    out += ["", "## Rule translations compared with the hand-written rules (checked by Prover9)", ""]
    out.append(table(["rule", "construct"] + models,
                     [[g["id"], g["construct"]] + [next(x["status"] for x in r["rules"] if x["id"] == g["id"]) for r in runs]
                      for g in POLICY["rules"]]))
    out += ["", table(["rule translation measure (of 10 rules)"] + models, [
        ["readable by Prover9"] + [sum(x["status"] != "unreadable" for x in r["rules"]) for r in runs],
        ["logically equivalent to the hand-written rule"] + [sum(x["status"] == "equivalent" for x in r["rules"]) for r in runs],
        ["readable only after Prover9's error message was sent back"] +
        [sum(x["repairs"] > 0 and x["status"] != "unreadable" for x in r["rules"]) for r in runs],
        ["unquantified variable that Prover9 reads as a constant"] + [sum(bool(x["free_constants"]) for x in r["rules"]) for r in runs],
        ["predicate invented outside the given list"] + [sum(bool(x["unknown_predicates"]) for x in r["rules"]) for r in runs],
    ])]
    out += ["", "## Scenario facts", ""]
    count = lambda r, key: sum(len(s["fact_errors"][key]) for s in r["scenarios"])
    out.append(table(["measure"] + models, [
        ["scenarios with exactly the hand-written facts"] +
        [sum(not s["fact_errors"]["missing"] and not s["fact_errors"]["extra"] for s in r["scenarios"]) for r in runs],
        ["facts missing"] + [count(r, "missing") for r in runs],
        ["facts added"] + [count(r, "extra") for r in runs],
        ["of the missing: opposite sign given"] + [count(r, "wrong_sign") for r in runs],
        ["of the missing: arguments swapped"] + [count(r, "swapped") for r in runs],
        ["unreadable lines"] + [sum(len(s["unreadable_facts"]) for s in r["scenarios"]) for r in runs],
        ["access decision written as a fact (removed)"] + [sum(len(s["leaked_decision"]) for s in r["scenarios"]) for r in runs],
    ]))
    out += ["", "## Right decision although the translation is flawed", "",
            "A scenario counts as flawed if its facts differ from the hand-written ones, or if one of the rules "
            "listed for it in `scenarios.json` is not equivalent to the hand-written rule.", ""]
    rows = []
    for r in runs:
        status = {x["id"]: x["status"] for x in r["rules"]}
        right = [(s, g) for s, g in zip(r["scenarios"], SCENARIOS) if s["full"] == s["gold"]]
        flawed = [s["id"] for s, g in right if s["fact_errors"]["missing"] or s["fact_errors"]["extra"]
                  or any(status[i] != "equivalent" for i in g["rules"])]
        rows.append([r["model"], len(right), len(flawed), ", ".join(flawed)])
    out.append(table(["model", "correct (full)", "of which flawed", "which"], rows))
    out += ["", "## Where the full pipeline fails", ""]
    rows = []
    for r in runs:
        blame = {"facts only": 0, "rules only": 0, "both": 0, "combination only": 0}
        for s in r["scenarios"]:
            if s["full"] != s["gold"]:
                f, g = s["facts"] != s["gold"], s["rules"] != s["gold"]
                blame["both" if f and g else "facts only" if f else "rules only" if g else "combination only"] += 1
        rows.append([r["model"]] + list(blame.values()))
    out.append(table(["model", "facts only", "rules only", "both", "combination only"], rows))
    out += ["", "## Scenario by scenario (full pipeline / direct answer)", ""]
    out.append(table(["id", "tests", "gold"] + models,
                     [[s["id"], s["tests"], s["gold"]] +
                      [f"{r['scenarios'][i]['full']} / {r['scenarios'][i]['direct']}" for r in runs]
                      for i, s in enumerate(SCENARIOS)]))
    out += ["", "## Model time", ""]
    out.append(table(["model", "calls", "seconds"], [[r["model"], r["calls"], r["seconds"]] for r in runs]))
    out += ["", "## The LLM rules, for the error analysis", ""]
    for g in POLICY["rules"]:
        out += [f"**{g['id']}** {g['text']}", "", "```", f"hand-written  {g['fol']}"]
        out += [f"{r['model']:14} [{x['status']}] {x['formula']}" for r in runs for x in r["rules"] if x["id"] == g["id"]]
        out += ["```", ""]
    path = os.path.join(RESULTS, "summary.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(out))
    print("written:", path)


def check_gold():
    wrong = 0
    for s in SCENARIOS:
        got = decide(GOLD_RULES, s["facts"], s)
        wrong += got != s["gold"]
        print(f"{s['id']}  gold={s['gold']:12} prover={got:12} {'' if got == s['gold'] else '<-- differs'}")
    print(f"\nhand-written rules + facts agree with the gold label on {len(SCENARIOS) - wrong}/{len(SCENARIOS)}")
    return wrong


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check-gold", action="store_true")
    parser.add_argument("--models", nargs="+")
    parser.add_argument("--summary", action="store_true")
    args = parser.parse_args()
    if args.check_gold:
        sys.exit(check_gold())
    for name in args.models or []:
        run_model(name)
    if args.models or args.summary:
        summary()
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
