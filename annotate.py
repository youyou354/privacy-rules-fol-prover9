"""annotate.py -- blind annotation of the scenarios by the group members.

    python annotate.py sheet                          write annotation/guide.md and annotation/sheet.csv
    python annotate.py compare a.csv b.csv ...        agreement between members and with scenarios.json
"""

import csv
import itertools
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FOLDER = os.path.join(HERE, "annotation")


def load(name):
    with open(os.path.join(HERE, name), encoding="utf-8") as f:
        return json.load(f)


def sheet():
    os.makedirs(FOLDER, exist_ok=True)
    rules = "\n".join(f"- **{r['id']}** {r['text']}" for r in load("policy.json")["rules"])
    guide = f"""# Annotation guide

Copy `sheet.csv`, add your name to the file name, and fill it **alone**, without opening
`scenarios.json` or the results.

For each scenario choose one label:

- **ALLOWED**: the policy and what the scenario states imply that the access is permitted.
- **DENIED**: they imply that the access is forbidden.
- **UNDETERMINED**: they imply neither.

Use only the rules below and what the scenario says, not what you think the law says.
Write the rules you used, and anything that seemed ambiguous.

## Policy

{rules}
"""
    with open(os.path.join(FOLDER, "guide.md"), "w", encoding="utf-8") as f:
        f.write(guide)
    with open(os.path.join(FOLDER, "sheet.csv"), "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f, delimiter=";")
        writer.writerow(["id", "scenario", "question", "label", "rules used", "doubts"])
        for s in load("scenarios.json"):
            writer.writerow([s["id"], s["text"], f"May {s['actor'].title()} access {s['record']}?", "", "", ""])
    print("written: annotation/guide.md and annotation/sheet.csv")


def read(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        first = f.readline()
        f.seek(0)
        rows = csv.DictReader(f, delimiter=";" if ";" in first else ",")
        return {r["id"]: r["label"].strip().upper() for r in rows}


def compare(paths):
    scenarios = load("scenarios.json")
    labels = {os.path.basename(p): read(p) for p in paths}
    labels["draft gold"] = {s["id"]: s["gold"] for s in scenarios}
    for a, b in itertools.combinations(labels, 2):
        filled = [i for i in labels[a] if labels[a][i] and labels[b].get(i)]
        same = sum(labels[a][i] == labels[b][i] for i in filled)
        print(f"{a} / {b}: {same}/{len(filled)} the same")
    print("\nScenarios to discuss:")
    for s in scenarios:
        given = {name: l.get(s["id"], "") for name, l in labels.items()}
        if len({v for v in given.values() if v}) > 1:
            print(" ", s["id"], s["text"], "\n      ", given)


if __name__ == "__main__":
    if sys.argv[1:] == ["sheet"]:
        sheet()
    elif len(sys.argv) > 2 and sys.argv[1] == "compare":
        compare(sys.argv[2:])
    else:
        print(__doc__)
