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
| `p9.py`, `nl2p9.py` | the course's Lecture 2 helpers; `p9.py` is unchanged, `nl2p9.py` has one addition: models named `hf:...` are sent to Hugging Face (see below) |
| `colab/` | `run_on_colab.ipynb`: runs bigger models on a Colab GPU, gets the project from GitHub and sends the new results back to a branch |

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

## Bigger models

* **Colab GPU** (T4, 16 GB: up to about 14B): open `colab/run_on_colab.ipynb` in Colab (File, Open notebook,
  GitHub tab) and run the cells. It clones this repository with a read-write **deploy key** of this one
  repository (Colab secret `GH_DEPLOY_KEY`, the private key in base64; revoke it in the repository's Settings,
  Deploy keys, when the runs are done) and pushes the new answers and `results.json` files to a branch
  `colab-results-DATE`, never to `main`. Then here: `git fetch`, `git merge origin/colab-results-DATE`,
  `python run.py --summary`. Answers already in `cache/` are not asked again.
* **Hugging Face** (hosted, for 70B and above): a model name starting with `hf:` goes to Hugging Face
  Inference Providers instead of Ollama. Make a token (huggingface.co/settings/tokens, permission: make calls
  to Inference Providers), keep it in the environment, never in a file:

  ```powershell
  $env:HF_TOKEN = "hf_..."
  python run.py --models hf:Qwen/Qwen2.5-72B-Instruct hf:meta-llama/Llama-3.3-70B-Instruct
  ```

  The cache keeps the tokens used per request (`usage`), to see what a run cost. On 2026-12-12 the group
  account got error 402 ("purchase pre-paid credits, or subscribe to PRO"): hosted runs need credit first,
  so the Hugging Face cell of the notebook is off by default (`RUN_HF = False`). On 2026-12-12 these had a live provider: Qwen2.5-72B,
  Qwen3 32B and 235B, Llama-3.3-70B, Llama-3.1-8B. Mistral 7B, Mistral Small and Qwen2.5-32B had none.
  Qwen3 models usually think before answering, which the 600-token limit would probably cut: not used.
* Results from different hardware (CPU laptop, Colab GPU, a provider) are not exactly reproducible against
  each other, even at temperature 0. Say which machine ran which model.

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
