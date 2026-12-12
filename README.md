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
  GitHub tab) and run the cells. It clones this repository over HTTPS, so the repository must be **public**
  while it runs (set it back to private afterwards), and ends by downloading `results_from_colab.zip`: unzip it
  into this folder, then `python run.py --summary`. Answers already in `cache/` are not asked again.
* **Hugging Face** (hosted, for 70B and above): a model name starting with `hf:` goes to Hugging Face
  Inference Providers instead of Ollama. Make a token (huggingface.co/settings/tokens, permission: make calls
  to Inference Providers), keep it in the environment, never in a file:

  ```powershell
  $env:HF_TOKEN = "hf_..."
  python run.py --models hf:Qwen/Qwen2.5-72B-Instruct hf:meta-llama/Llama-3.3-70B-Instruct
  ```

  The cache keeps the tokens used per request (`usage`), to see what a run cost. Hugging Face needs
  pre-paid credit (without it: error 402). On 2026-12-12 these had a live provider: Qwen2.5-72B,
  Qwen3 32B and 235B, Llama-3.3-70B, Llama-3.1-8B. Mistral 7B, Mistral Small and Qwen2.5-32B had none.

  **Recorded run (2026-12-12): Qwen3-32B and Qwen2.5-72B-Instruct**, both served by DeepInfra, about
  52 requests per model, about $0.01 in total. Qwen2.5-32B has no provider, so the 32B model is Qwen3-32B.
  Qwen3 writes a hidden "thinking" text before answering and the provider ignored the option that
  switches it off, so for this run Qwen's own switch `/no_think` was added at the end of the system
  message. That line is in the cached requests but not in `run.py`: rerunning Qwen3 with the current
  code asks Hugging Face again (and it will think). Qwen2.5-72B replays from the cache.
* Results from different hardware (CPU laptop, Colab GPU, a provider) are not exactly reproducible against
  each other, even at temperature 0. Say which machine ran which model.

## The four conditions

| Condition | Rules | Facts | A mistake comes from |
|---|---|---|---|
| direct | (model reads the English) | | the model's own reasoning |
| facts | reference | LLM | translating the scenario |
| rules | LLM | reference | translating the policy |
| full | LLM | LLM | either |

## Results (temperature 0, seed 1, one run per model)

| correct decisions (of 20) | qwen2.5:1.5b | ministral-3:3b | qwen2.5:3b | qwen2.5:7b | mistral:7b | llama3.1:8b | mistral-nemo:12b | qwen2.5:14b | Qwen3-32B | Qwen2.5-72B |
|---|---|---|---|---|---|---|---|---|---|---|
| direct | 13 | 12 | 12 | 15 | 14 | 14 | 15 | 17 | 17 | 18 |
| facts | 6 | 9 | 7 | 7 | 11 | 13 | 6 | 13 | 15 | 16 |
| rules | 4 | 6 | 6 | 8 | 4 | 8 | 7 | 13 | 11 | 15 |
| full | 4 | 4 | 5 | 5 | 6 | 7 | 4 | 8 | 10 | 15 |

Machines: qwen2.5:1.5b, ministral-3:3b, qwen2.5:7b on a laptop CPU; qwen2.5:3b and 14b, mistral:7b,
mistral-nemo:12b, llama3.1:8b on a Colab GPU; Qwen3-32B and Qwen2.5-72B on Hugging Face (DeepInfra).
All other tables (kind of mistake, rule comparison, facts, scenario by scenario) are in
`results/summary.md`.

- Larger models translate much better: the full pipeline goes from 4-8/20 (1.5B-14B) to 10/20 (Qwen3-32B)
  and 15/20 (Qwen2.5-72B).
- Direct answering is still the most accurate, but it is where the large models grant access wrongly
  (Qwen3-32B: S14, S16; Qwen2.5-72B: S14). Through Prover9 the two large models make no unsafe mistake
  (rules and full conditions): their errors are over-cautious or DENIED/UNDETERMINED mix-ups.
- S14 ("only if" is not "if") is answered ALLOWED instead of UNDETERMINED by all ten models in the
  direct condition.
- Prohibitions are hard at every size: R7, R8 and R9 ("only if", "no ... who") are never equivalent to
  the reference rule, for any of the ten models. S13 is never right in the full pipeline.
- A right decision is not a right translation: 10 of the 15 correct full-pipeline decisions of
  Qwen2.5-72B come with a flawed rule or fact (e.g. S03 is ALLOWED through its R5, while its R3 is wrong).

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
family as well as size (the qwen2.5 models from 1.5B to 72B differ in size alone; Qwen3-32B is a newer
Qwen generation). The two hosted models run at a precision we do not control, and their prompts leave
the machine (they contain only invented scenarios). The policy is a teaching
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
