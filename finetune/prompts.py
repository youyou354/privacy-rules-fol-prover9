"""prompts.py -- the prompts exactly as run.py sends them (same files, same predicate list).

Training and testing must use the very same system and user messages, otherwise the tuned model is
tested on a prompt it was not trained on. tests/ check that this module and run.py agree.
"""

import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def read(relative):
    with open(os.path.join(ROOT, relative), encoding="utf-8") as f:
        return json.load(f) if relative.endswith(".json") else f.read()


POLICY = read("policy.json")
PREDICATES = POLICY["predicates"]
PROMPT_FILES = {"facts": "prompts/facts.txt", "rules": "prompts/rules.txt"}
USER_PREFIX = {"facts": "Scenario: ", "rules": "Rule: "}


def predicate_list():
    return "\n".join(d["meaning"] for d in PREDICATES.values())


def system(task):
    return read(PROMPT_FILES[task]).format(predicates=predicate_list())


def user(task, text):
    return USER_PREFIX[task] + text


def messages(task, text):
    return [{"role": "system", "content": system(task)}, {"role": "user", "content": user(task, text)}]
