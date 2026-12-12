# Who may access the data? Privacy rules, an LLM translator and Prover9

Question: when an LLM translates privacy rules and access requests into first-order logic, where does
the decision go wrong, and are the mistakes dangerous?

```
policy (English)  --hand / LLM-->  rules in FOL   \
                                                    Prover9 --> ALLOWED / DENIED / UNDETERMINED
scenario (English) --hand / LLM--> facts in FOL   /                 compared with the gold label
```

## Files

| File | Content |
|---|---|
| `policy.json` | 10 rules: English text, reference formula (drafted by the AI assistant), GDPR article that inspired it, the 17 predicates |
| `scenarios.json` | 20 scenarios: English text, reference facts (drafted by the AI assistant), gold label (8 allowed, 8 denied, 4 undetermined) |
| `prompts/` | the three prompts (rules, facts, direct answer) |
| `run.py` | the pipeline and the error analysis |
| `annotate.py`, `annotation/` | blind labelling of the scenarios by the group |
| `results/summary.md` | all tables; `results/<model>/results.json` has every formula |
| `cache/` | every answer of every model (delete to ask again) |
| `p9.py`, `nl2p9.py` | the course's Lecture 2 helpers, unchanged |

## Run

Prover9 comes with `pip install pyprover9==0.0.32`. Ollama is a portable copy on this laptop:

```powershell
# terminal 1: the model server
$env:OLLAMA_MODELS = "D:\tools\ollama\models"; D:\tools\ollama\ollama.exe serve

# terminal 2
cd "D:\neuro symbolic\project"
python run.py --check-gold                                           # no LLM: must give 20/20
python run.py --models qwen2.5:1.5b ministral-3:3b qwen2.5:7b
```

On another machine: install Ollama, then `ollama pull` the three models.

## The four conditions

| Condition | Rules | Facts | A mistake comes from |
|---|---|---|---|
| direct | (model reads the English) | | the model's own reasoning |
| facts | reference | LLM | translating the scenario |
| rules | LLM | reference | translating the policy |
| full | LLM | LLM | either |

## Choices to state in the report

- **Open world.** UNDETERMINED means Prover9 proves neither access nor its negation. A real system
  would probably refuse by default, but that is a choice added on top of the logic.
- **Unique names.** `a != b` is added for all names of a scenario. Without it Prover9 cannot deny
  anything that depends on two people being different.
- **Same vocabulary.** The LLM receives the list of predicates, so errors are not just synonym names.
- **Repairs.** The Lecture 2 notation repair, `not(p(a))`, and letter case. A rule Prover9 cannot read
  is sent back to the model at most twice. Anything still unreadable is dropped and counted.
- **No decision from the translator.** `mayaccess` facts written by the model are removed and counted.
- **Rule comparison.** Each LLM rule is compared with the reference one by proving both implications:
  equivalent, stronger, weaker, different, unreadable.
- Temperature 0, seed 1. The prompts were not tuned on the results.

## Limits

20 scenarios and 10 rules written for this project, one prompt, one run per model. The models differ in
family as well as size (only the two Qwen models differ in size alone). The policy is a teaching
simplification, not a legal encoding of the GDPR.

## To do before using the numbers

**What "reference" means.** The reference formulas in `policy.json`, the reference facts and the gold
labels in `scenarios.json` were **all written by an AI assistant (Claude), not by the group**. They
are the baseline the LLM translations are compared with. Until members have written or checked them
themselves, the report must not call them hand-written or manually annotated, and the comparison is
"small LLM vs a larger AI assistant", not "LLM vs human".

To make them human work: each member writes the ten formulas alone from the English text (without
opening `policy.json`), the group reconciles them with the reference, and each member fills a copy of
`annotation/sheet.csv` alone (guide in `annotation/guide.md`), then:

```powershell
python annotate.py compare annotation\sheet_A.csv annotation\sheet_B.csv
```

Discuss the disagreements, fix `scenarios.json` if needed, and rerun. Only then can the report say the
labels were checked by hand. Also review the ten formulas in `policy.json`.
