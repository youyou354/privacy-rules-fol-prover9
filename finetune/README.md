# Fine-tuning a small model to translate privacy rules and scenarios

Question: does a small model, tuned on a few hundred generated examples, translate the English into
Prover9 logic better than the same model untuned, and how close does it get to the big models?

## What is trained

| Task | Input (user message) | Answer to learn |
|---|---|---|
| facts | `Scenario: <English>` | facts in Prover9 syntax, one per line |
| rules | `Rule: <English>` | one first-order formula |

The system message is `prompts/facts.txt` or `prompts/rules.txt` with the predicate list, exactly as `run.py`
sends it (`finetune/prompts.py`). Training data: `data/train.jsonl` (800 facts + 400 rules), `data/dev.jsonl`
(96 + 48, **worded differently**: the last wording of every kind of sentence is kept for dev). Made by
`gen_data.py`; the answers are correct by construction, no model wrote them. `data/preview.md` shows samples,
`data/stats.json` the counts.

**What keeps the test clean.** The 20 scenarios and the 10 rules of the test are not in the data; 49 generated
rules that Prover9 proves equivalent to a test rule were dropped; the first names of the test scenarios and all
names starting with u-z are not used; only 2 of the 53 test sentences also appear word for word in the training
scenarios (listed in `data/stats.json`).

**What does not.** The wordings were written by an AI assistant that had read the test scenarios, and the rule
families (permission, only-if, prohibition, exception, class, self) are the families of the 10 test rules. So the
test measures "new rules and scenarios of the same kinds", not new kinds. The report must say this. To test unseen
kinds, hold a family out (not done by default).

## The models

`Qwen/Qwen2.5-1.5B-Instruct` and `Qwen/Qwen2.5-3B-Instruct`, loaded in 4 bits, LoRA rank 16 on all linear layers,
2 epochs, learning rate 2e-4, one example per step and 16 added up per update, loss on the answer only.
For each size, **two** models are tested on the 20 scenarios with the same code and the same settings:
`-base` (no adapter) and `-ft` (with the adapter). Compare `-ft` with `-base`, not with the Ollama results:
the Ollama models are other quantisations of the same weights, so their numbers differ a little.

## On the GPU laptop (NVIDIA GPU, 6 GB is enough)

**Needs:** an NVIDIA driver that answers `nvidia-smi` (recent: CUDA 12.6 or newer); git logged in to GitHub with
write access to the repository; the conda environment `selfrag` (PyTorch with CUDA, transformers, bitsandbytes:
only `peft` and `pyprover9` are added to it, the lists before and after are saved in `finetune\logs`); about 8 GB of
free disk plus the models (3 GB for the 1.5B, 6 GB for the 3B), downloaded from Hugging Face without an account.
Plug the laptop in, high performance power plan, other GPU programs closed (also the IR2 demo server).
Without `-UseActivePython` the script builds its own environment instead (`finetune\.venv`, 3 GB of downloads).

All the commands, in the Anaconda PowerShell Prompt:

```powershell
conda activate selfrag
cd $HOME\Documents                      # any folder OUTSIDE the IR2 repositories
git clone -b finetune https://github.com/youyou354/privacy-rules-fol-prover9.git fol
cd fol
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass -Force

# 1. smoke test, 10 minutes: does it work, how fast is it?
.\finetune\RUN_ME.ps1 -UseActivePython -Smoke
git checkout -B gpu-results
git add finetune/logs
git commit -m "Smoke test logs"
git push -u origin gpu-results

# 2. the real runs: train, test base and tuned model on the 20 scenarios, push the results (branch gpu-results)
.\finetune\RUN_ME.ps1 -UseActivePython -Models 1.5b -Push
.\finetune\RUN_ME.ps1 -UseActivePython -Push          # then the 3B model as well (the 1.5B is skipped: done)
```

If the push fails the results are also in `finetune_results_*.zip` (send it). The adapters (60 to 120 MB) are not
pushed: they stay in `finetune\adapters` on the laptop (GitHub refuses files over 100 MB).

Time (estimates, not measured on that GPU; 0.54M tokens per epoch, 2 epochs): 1.5B 15 to 40 min, 3B 30 to 90 min,
plus 5 to 10 min per tested model and the first downloads. The smoke test prints the real speed.
If something fails: out of memory -> only the 1.5B, or `--max-len 768` in the train command; bitsandbytes error ->
send `finetune\logs\install_log.txt` and the log of the failed step.

## Back on the main computer

```powershell
git fetch origin
git merge origin/gpu-results          # only new files: no conflict
python run.py --summary               # the four new columns appear in results/summary.md
```

The columns are `local:qwen2.5-1.5b-base`, `-ft`, `local:qwen2.5-3b-base`, `-ft`. The answers are in `cache\`, so
`python run.py --models local:qwen2.5-1.5b-ft` replays them without a GPU (`NL2P9_CACHE_ONLY=1` makes sure
nothing is asked again). Compare `-ft` with `-base` (same code, same settings), not with the Ollama results.

## Files

| File | What |
|---|---|
| `gen_data.py` | makes `data/*.jsonl` (seeded, repeatable) |
| `prompts.py` | the prompts as `run.py` sends them |
| `train.py` | QLoRA training; saves the adapter at the end of every epoch |
| `local_llm.py`, `models.json` | the `local:` models of `run.py` (base model plus optional adapter) |
| `RUN_ME.ps1` | everything on the GPU laptop |
| `smoke_answer.py` | used by `-Smoke` |
