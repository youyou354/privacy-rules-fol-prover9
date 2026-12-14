"""smoke_answer.py -- one scenario through the local backend (adapter from the smoke training): does it load and answer, how fast?"""
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from finetune import local_llm, prompts   # noqa: E402

messages = prompts.messages("facts", "Bruno is a doctor who is treating Carla. He wants to open Carla's health record (rec02).")
for attempt in (1, 2):
    start = time.time()
    answer = local_llm.generate("smoke", messages, 0.0, 1, 200)
    print(f"answer {attempt} ({time.time() - start:.1f} s{', including loading the model' if attempt == 1 else ''}):")
    print(answer)
try:
    import torch
    print(f"peak GPU memory while answering: {torch.cuda.max_memory_allocated() / 2**30:.1f} GiB")
except Exception:
    pass
