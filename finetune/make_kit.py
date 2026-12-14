"""make_kit.py -- zip what the GPU laptop needs (no cache, no results, no environment, no adapters).

    python finetune/make_kit.py        ->  ../finetune_kit.zip  (next to the project folder)
"""
import os
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(os.path.dirname(ROOT), "finetune_kit.zip")
TOP = ["run.py", "p9.py", "nl2p9.py", "policy.json", "scenarios.json"]
SKIP_DIRS = {"__pycache__", ".venv", "adapters", "logs"}

with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
    for name in TOP:
        z.write(os.path.join(ROOT, name), "project/" + name)
    for folder in ("prompts", "finetune"):
        for base, dirs, files in os.walk(os.path.join(ROOT, folder)):
            dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
            for f in files:
                if f.endswith((".pyc", ".zip")):
                    continue
                full = os.path.join(base, f)
                z.write(full, "project/" + os.path.relpath(full, ROOT).replace(os.sep, "/"))
print(OUT, f"{os.path.getsize(OUT) / 1e6:.2f} MB")
with zipfile.ZipFile(OUT) as z:
    for n in z.namelist():
        print("  ", n)
