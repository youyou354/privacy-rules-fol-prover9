"""gen_data.py -- synthetic training data for the fine-tuning experiment.

    python finetune/gen_data.py                 writes finetune/data/{train,dev}.jsonl, stats.json, preview.md

Two tasks, the same two that run.py gives to the models:

    facts   "Scenario: <English>"  ->  facts in Prover9 syntax, one per line
    rules   "Rule: <English>"      ->  one first-order formula

Every answer is produced by the generator together with its English text, so it is correct by
construction (no model wrote any label). What is NOT in the data:

    * the 20 scenarios of scenarios.json and the 10 rules of policy.json (the test set);
    * any generated rule that Prover9 proves equivalent to one of the 10 test rules;
    * the first names of the 20 test scenarios.

Each kind of sentence has several wordings. The last wording of each is used only for the dev set,
so the dev loss measures how the model handles a wording it was never trained on.

The wordings were written by an AI assistant after reading the test scenarios, so the training data is
not independent of the test set in style. The report must say so.
"""

import argparse
import json
import os
import random
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

import nl2p9          # noqa: E402  (only to ask Prover9 whether a formula can be read)
import p9             # noqa: E402
from finetune import prompts   # noqa: E402

POLICY = prompts.POLICY
ARITY = {name: d["arity"] for name, d in POLICY["predicates"].items()}
TEST_SCENARIOS = prompts.read("scenarios.json")
TEST_RULES = POLICY["rules"]

# First names: none of the test scenarios' names, none starting with u-z (Prover9 reads such a
# constant as a variable).
FEMALE = ("Alma Beatrice Chloe Diane Elise Fanny Gaelle Helena Iris Julia Katia Laura Manon Nora Olga Pauline "
          "Rita Sofia Tessa Amel Berta Claire Dora Eva Flora Gisele Hana Isabelle Jade Lina Mia Naima Odile "
          "Priya Rosa Selma").split()
MALE = ("Adrien Bastien Cedric Damien Etienne Felix Gabriel Henri Ivan Joseph Kevin Louis Mehdi Noah Oscar "
        "Pierre Quentin Raphael Samuel Theo Aziz Boris Colin Dylan Elias Fabien Gaspard Hakim Igor Jonas "
        "Kamel Lucas Malik Nicolas Olivier Rayan Simon Tarek").split()
MONTHS = "January February March April May June July September October November December".split()

PRON = {"m": {"s": "he", "S": "He", "o": "him", "p": "his"}, "f": {"s": "she", "S": "She", "o": "her", "p": "her"}}

# ----------------------------------------------------------------------------- facts: wordings
# {X} the actor, {P} the person the record is about, {r} the record id. The LAST wording of a list is
# kept for the dev set.  Every key is (predicate, value): True, False (written "-pred") or None (unknown).

SLOT_ARGS = {"doctor": "X", "treats": "XP", "parent": "XP", "marketing": "X", "researcher": "X", "approved": "X",
             "emergency": "P", "under16": "P", "consented": "P", "withdrawn": "P", "explicitconsent": "P",
             "pseudonymised": "r"}

SLOT_TEXT = {
    ("doctor", True): ["{X} is a doctor.", "{X} works as a doctor.", "{X} is a doctor at the local hospital.",
                       "{X} is a physician."],
    ("doctor", False): ["{X} is not a doctor.", "{X} does not work as a doctor.", "{X} is not a physician."],
    ("treats", True): ["{X} is treating {P}.", "{X} is currently treating {P}.", "{P} is a patient of {X}."],
    ("treats", False): ["{X} is not treating {P}.", "{X} does not treat {P}.", "{P} is not a patient of {X}."],
    ("treats", None): ["It is not clear whether {X} is treating {P}."],
    ("parent", True): ["{X} is the {xkin} of {P}.", "{X} is {P}'s {xkin}.", "{X} is a parent of {P}.",
                       "{P} is the {pkid} of {X}."],
    ("parent", False): ["{X} is not {P}'s parent.", "{X} is not a parent of {P}.", "{X} is not the {xkin} of {P}.",
                        "{P} is not a child of {X}."],
    ("parent", None): ["It is not known whether {X} is {P}'s parent."],
    ("emergency", True): ["{P} has collapsed and is in a medical emergency.", "{P} is in a medical emergency.",
                          "{P} is having a medical emergency."],
    ("emergency", False): ["{P} is not in a medical emergency.", "{P}'s condition is stable: there is no medical emergency.",
                           "There is no medical emergency for {P}."],
    ("emergency", None): ["It is not known whether {P} is in a medical emergency."],
    ("under16", True): ["{P} is {n} years old.", "{P} is only {n} years old.", "{P} is under 16 years old.",
                        "{P} is {an}-year-old child."],
    ("under16", False): ["{P} is {n} years old.", "{P} is over 16.", "{P} is {n} years of age.", "{P} is {an}-year-old adult."],
    ("under16", None): ["{P}'s age is not known.", "Nothing is said about how old {P} is.", "We do not know {P}'s age."],
    ("marketing", True): ["{X} is a marketing employee.", "{X} works in the marketing team.",
                          "{X} is a member of the marketing staff.", "{X} is employed in marketing."],
    ("marketing", False): ["{X} is not a marketing employee.", "{X} does not work in marketing.",
                           "{X} is not part of the marketing team."],
    ("researcher", True): ["{X} is a researcher.", "{X} works as a researcher.", "{X} does research for a university."],
    ("researcher", False): ["{X} is not a researcher.", "{X} does not do research.", "{X} is not part of any research team."],
    ("approved", True): ["{X}'s project has ethics approval.", "The research project of {X} has received ethics approval.",
                         "{X} holds ethics approval for {xp} project."],
    ("approved", False): ["{X}'s project has no ethics approval.", "{X}'s project has not been approved by the ethics committee.",
                          "The ethics committee has not approved {X}'s project."],
    ("approved", None): ["It is not known whether {X}'s project has ethics approval."],
    ("consented", True): ["{P} has consented to marketing.", "{P} agreed to receive marketing.", "{P} gave consent to marketing.",
                          "{P} opted in to marketing."],
    ("consented", False): ["{P} has never consented to marketing.", "{P} has not consented to marketing.",
                           "{P} never agreed to marketing.", "{P} did not opt in to marketing."],
    ("consented", None): ["It is not known whether {P} has consented to marketing."],
    ("withdrawn", True): ["{P} has withdrawn {pp} consent to marketing.", "{P} withdrew {pp} consent to marketing in {month}.",
                          "{P} has opted out of marketing."],
    ("withdrawn", False): ["{P} has not withdrawn {pp} consent.", "{P} never withdrew {pp} consent to marketing.",
                           "{P} has not opted out of marketing."],
    ("withdrawn", None): ["Nothing is known about whether {P} later withdrew {pp} consent.",
                          "It is not known whether {P} has withdrawn {pp} consent."],
    ("explicitconsent", True): ["{P} has given explicit consent to research use.",
                                "{P} has given explicit consent to the use of {pp} data in research.",
                                "{P} explicitly agreed to research use."],
    ("explicitconsent", False): ["{P} has not given explicit consent to research use.", "{P} has not given explicit consent.",
                                 "{P} did not explicitly consent to research use."],
    ("explicitconsent", None): ["Nothing is known about whether {P} has given explicit consent."],
    ("pseudonymised", True): ["The file is pseudonymised.", "The file has been pseudonymised.", "The data in the file are pseudonymised."],
    ("pseudonymised", False): ["The file is not pseudonymised.", "The file has not been pseudonymised.",
                               "The data in the file are not pseudonymised."],
}

# Two slots said in one sentence (the facts stay in the order of the slots).
COMPOSITE = {
    (("doctor", True), ("treats", True)): ["{X} is a doctor who is treating {P}.", "{X}, a doctor, is currently treating {P}."],
    (("doctor", False), ("parent", False)): ["{X} is not a doctor and is not {P}'s parent."],
    (("consented", True), ("withdrawn", False)): ["{P} has consented to marketing and has not withdrawn that consent."],
    (("consented", True), ("withdrawn", True)): ["{P} consented to marketing last year, but {ps} withdrew {pp} consent in {month}."],
    (("researcher", True), ("approved", True)): ["{X} is a researcher and {xp} project has ethics approval."],
    (("pseudonymised", False), ("explicitconsent", True)): ["The file is not pseudonymised, but {P} has given explicit consent."],
    (("pseudonymised", False), ("explicitconsent", False)): ["The file is not pseudonymised, and {P} has not given explicit consent to research use."],
}

REQUEST = {   # (record type) -> wordings; self = the record is about the actor
    "health": ["{X} asks to read {P}'s health record ({r}).", "{X} wants to open {P}'s health record ({r}).",
               "{X} requests the health record ({r}) of {P}.", "{X} would like to look at the health record ({r}) about {P}.",
               "{X} tries to view {P}'s health record ({r})."],
    "contact": ["{X} wants {P}'s contact details ({r}).", "{X} asks for {P}'s contact details ({r}).",
                "{X} wants to open the contact details ({r}) of {P}.", "{X} requests the contact details ({r}) of {P}."],
    "research": ["{X} asks for a research file about {P} ({r}).", "{X} requests a research file ({r}) about {P}.",
                 "{X} wants to open the research file ({r}) that concerns {P}.",
                 "{X} would like access to a research file ({r}) about {P}."],
}
REQUEST_SELF = {
    "health": ["{X} asks to see {xp} own health record ({r}).", "{X} wants to check {xp} own health record ({r}).",
               "{X} requests access to {xp} own health record ({r})."],
    "contact": ["{X} wants to check {xp} own contact details ({r}).", "{X} asks for {xp} own contact details ({r}).",
                "{X} requests {xp} own contact details ({r})."],
    "research": ["{X} asks for the research file about {xo} ({r}).", "{X} wants to open the research file ({r}) about {xo}self.",
                 "{X} requests the research file ({r}) that concerns {xo}self."],
}
REQUEST_AGE = ["{X} asks to read the health record ({r}) of {P}, who is {n} years old."]   # health, age stated inside

NOISE = ["{X} works at the Lyon office.", "The request arrived on Monday morning.", "{P} lives in Paris.",
         "{X} has worked here for six years.", "The request was sent by e-mail."]

# (p_true, p_false, p_unknown) of every slot, by record type and kind of actor
PROFILES = {
    "health": [
        (3, {"doctor": (.9, .1, 0), "treats": (.5, .3, .2), "emergency": (.3, .45, .25), "parent": (.05, .4, .55),
             "under16": (.1, .3, .6)}),
        (3, {"parent": (.85, .15, 0), "under16": (.45, .4, .15), "doctor": (.1, .5, .4), "treats": (0, .15, .85),
             "emergency": (.1, .2, .7)}),
        (2, {"doctor": (0, .6, .4), "marketing": (.35, .1, .55), "researcher": (.3, .1, .6), "parent": (0, .5, .5),
             "treats": (0, .2, .8), "emergency": (.15, .25, .6), "under16": (.1, .2, .7)}),
    ],
    "contact": [
        (4, {"marketing": (.85, .15, 0), "consented": (.55, .25, .2), "withdrawn": (.3, .35, .35)}),
        (1, {"marketing": (0, .5, .5), "doctor": (.3, .2, .5), "researcher": (.2, .2, .6), "consented": (.4, .3, .3),
             "withdrawn": (.2, .3, .5)}),
    ],
    "research": [
        (4, {"researcher": (.9, .1, 0), "approved": (.5, .3, .2), "pseudonymised": (.5, .5, 0), "explicitconsent": (.4, .4, .2)}),
        (1, {"researcher": (0, .5, .5), "doctor": (.2, .3, .5), "pseudonymised": (.5, .5, 0), "explicitconsent": (.3, .4, .3)}),
    ],
}
SELF_SKIP = {"treats", "parent"}      # relations between two different people
ORDER = ["doctor", "marketing", "researcher", "approved", "treats", "parent", "emergency", "under16", "consented",
         "withdrawn", "explicitconsent", "pseudonymised"]


def article(n):
    """'an 18' / 'a 13': the article that goes with the age."""
    return ("an " if str(n)[0] == "8" or n in (11, 18) else "a ") + str(n)


def wording(rng, options, dev):
    """The held-out wording (last of the list) for dev, any other wording for train."""
    if len(options) == 1:
        return options[0]
    return options[-1] if dev else rng.choice(options[:-1])


def make_people(rng, self_access):
    names = rng.sample(FEMALE + MALE, 2)
    people = [{"name": n, "g": "f" if n in FEMALE else "m"} for n in names]
    return (people[0], people[0]) if self_access else (people[0], people[1])


def fields(X, P, record, rng):
    d = {"X": X["name"], "P": P["name"], "r": record, "month": rng.choice(MONTHS)}
    for tag, person in (("x", X), ("p", P)):
        pr = PRON[person["g"]]
        d[tag + "s"], d[tag + "S"], d[tag + "o"], d[tag + "p"] = pr["s"], pr["S"], pr["o"], pr["p"]
    d["xkin"] = "father" if X["g"] == "m" else "mother"
    d["pkid"] = "son" if P["g"] == "m" else "daughter"
    return d


def render(template, d):
    d = dict(d)
    if d.get("n") is not None:
        d["an"] = article(d["n"])
    return template.format(**d)


def literal(pred, value, X, P, record):
    args = {"X": [X["name"].lower()], "P": [P["name"].lower()], "XP": [X["name"].lower(), P["name"].lower()],
            "r": [record]}[SLOT_ARGS[pred]]
    return f"{'-' if value is False else ''}{pred}({','.join(args)})"


def make_scenario(rng, dev):
    kind = rng.choices(["health", "contact", "research"], [5, 3, 3])[0]
    self_access = rng.random() < 0.12
    X, P = make_people(rng, self_access)
    record = f"rec{rng.randint(1, 99):02d}"
    d = fields(X, P, record, rng)
    profile = rng.choices([p for _, p in PROFILES[kind]], [w for w, _ in PROFILES[kind]])[0]

    values = {}
    for pred, (pt, pf, pn) in profile.items():
        if self_access and pred in SELF_SKIP:
            continue
        values[pred] = rng.choices([True, False, None], [pt, pf, pn])[0]
    age = None
    if "under16" in values and values["under16"] is not None:
        age = rng.randint(3, 15) if values["under16"] else rng.choice([16, 16, 17, 18, 19, 22, 28, 35, 40, 52, 67, 80])
    d["n"] = age
    d["an"] = None

    slots = [(p, values[p]) for p in ORDER if p in values]
    rng.shuffle(slots)
    # merge pairs said in one sentence
    units = []                       # (text, [(pred, value)], subject)
    used = set()
    for i, a in enumerate(slots):
        if i in used:
            continue
        merged = False
        for j, b in enumerate(slots):
            if j != i and j not in used and (a, b) in COMPOSITE and rng.random() < 0.6:
                text = wording(rng, COMPOSITE[(a, b)], dev).format(**d)
                units.append((text, [a, b], "P" if SLOT_ARGS[a[0]] == "P" else "X"))
                used.update((i, j))
                merged = True
                break
        if not merged:
            used.add(i)
            pred, value = a
            if value is None:
                if (pred, None) in SLOT_TEXT and rng.random() < 0.55:
                    units.append((wording(rng, SLOT_TEXT[(pred, None)], dev).format(**d), [], "P"))   # unknown: no fact
                continue
            template = wording(rng, SLOT_TEXT[(pred, value)], dev)
            if pred == "under16" and value is False and "adult" in template and d["n"] < 18:
                d["n"] = rng.choice([18, 19, 22, 28, 35, 52])      # 16 and 17 are not adults
            units.append((render(template, d), [a], "P" if SLOT_ARGS[pred] == "P" else "X"))

    # the request sentence introduces the record: type(r), about(r,P)
    request_facts = [(kind, True), ("about", True)]
    if self_access:
        req = wording(rng, REQUEST_SELF[kind], dev).format(**d)
    elif kind == "health" and age is not None and rng.random() < 0.25:
        req = render(REQUEST_AGE[0], d)
        units = [u for u in units if u[1] != [("under16", values["under16"])]]
        request_facts.append(("under16", values["under16"]))
    else:
        req = wording(rng, REQUEST[kind], dev).format(**d)
    where = rng.choices(["last", "first", "middle"], [7, 2, 1])[0]
    order = list(range(len(units)))
    rng.shuffle(order)
    sentences = [(units[i][0], units[i][1], units[i][2]) for i in order]
    entry = (req, request_facts, "X")
    if where == "last" or not sentences:
        sentences.append(entry)
    elif where == "first":
        sentences.insert(0, entry)
    else:
        sentences.insert(len(sentences) // 2, entry)
    if rng.random() < 0.25:
        sentences.insert(rng.randrange(len(sentences) + 1), (rng.choice(NOISE).format(**d), [], None))

    # a pronoun instead of a name at the start of a sentence, only when nobody else could be meant
    texts, facts = [], []
    prev_subject, prev_text = None, ""
    for text, flist, subject in sentences:
        if subject and subject == prev_subject and rng.random() < 0.5:
            person, other = (X, P) if subject == "X" else (P, X)
            starts = text.startswith(person["name"] + " ")
            ambiguous = (other is not person and other["g"] == person["g"] and other["name"] in prev_text)
            if starts and not ambiguous and not self_access:
                text = PRON[person["g"]]["S"] + text[len(person["name"]):]
        texts.append(text)
        for pred, value in flist:
            if pred in ("health", "contact", "research"):
                facts.append(f"{pred}({record})")
            elif pred == "about":
                facts.append(f"about({record},{P['name'].lower()})")
            else:
                facts.append(literal(pred, value, X, P, record))
        prev_subject, prev_text = subject, text
    return " ".join(texts), "\n".join(facts)


# ----------------------------------------------------------------------------- rules

COND = {   # key: (kind, English, atom).  kind p: "that person <English>", f / rel: a full clause
    "emergency": ("p", "is in a medical emergency", "emergency(p)"),
    "under16": ("p", "is under 16 years old", "under16(p)"),
    "adult": ("p", "is 16 years old or older", "-under16(p)"),
    "consented": ("p", "has consented to marketing", "consented(p)"),
    "not_consented": ("p", "has not consented to marketing", "-consented(p)"),
    "withdrawn": ("p", "has withdrawn their consent to marketing", "withdrawn(p)"),
    "not_withdrawn": ("p", "has not withdrawn their consent to marketing", "-withdrawn(p)"),
    "explicit": ("p", "has given explicit consent to research use", "explicitconsent(p)"),
    "no_explicit": ("p", "has not given explicit consent to research use", "-explicitconsent(p)"),
    "pseudo": ("f", "the file is pseudonymised", "pseudonymised(r)"),
    "not_pseudo": ("f", "the file is not pseudonymised", "-pseudonymised(r)"),
    "treats": ("rel", "the doctor treats that person", "treats(x,p)"),
}
CONTRADICTION = [{"under16", "adult"}, {"consented", "not_consented"}, {"withdrawn", "not_withdrawn"},
                 {"explicit", "no_explicit"}, {"pseudo", "not_pseudo"}, {"not_consented", "withdrawn"}]

ACTOR = {
    "doctor": {"np": "a doctor", "pl": "doctors", "atoms": ["doctor(x)"]},
    "parent": {"np": "a parent", "pl": "parents", "atoms": ["parent(x,p)"]},
    "marketing": {"np": "a marketing employee", "pl": "marketing employees", "atoms": ["marketing(x)"]},
    "researcher": {"np": "a researcher", "pl": "researchers", "atoms": ["researcher(x)"]},
    "researcher_approved": {"np": "a researcher whose project has ethics approval",
                            "pl": "researchers whose projects have ethics approval", "atoms": ["researcher(x)", "approved(x)"]},
}
TYPE = {
    "health": {"noun": "health record", "plural": "health records", "atom": "health(r)",
               "actors": {"doctor": ["treats", "emergency", "under16", "adult"], "parent": ["emergency", "under16", "adult"]}},
    "contact": {"noun": "contact details", "plural": "contact details", "atom": "contact(r)",
                "actors": {"marketing": ["consented", "not_consented", "withdrawn", "not_withdrawn"]}},
    "research": {"noun": "research file", "plural": "research files", "atom": "research(r)",
                 "actors": {"researcher": ["explicit", "no_explicit", "pseudo", "not_pseudo"],
                            "researcher_approved": ["explicit", "no_explicit", "pseudo", "not_pseudo"]}},
}


def cap(text):
    return text[0].upper() + text[1:]


def compatible(keys):
    return not any(pair <= set(keys) for pair in CONTRADICTION)


def subject_of(actor):
    return "the child" if actor == "parent" else "that person"


def cond_text(key, actor):
    kind, english, _ = COND[key]
    if kind == "p":
        return f"{subject_of(actor)} {english}"
    return english.replace("that person", subject_of(actor)) if kind == "rel" else english


def join_and(items, word="and"):
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + f" {word} " + items[-1]


def record_np(kind, actor, other=False):
    who = "their child" if actor == "parent" else ("another person" if other else "a person")
    return f"a research file about {who}" if kind == "research" else f"the {TYPE[kind]['noun']} of {who}"


def formula(premises, conclusion):
    text = " & ".join(premises) + " -> " + conclusion
    used = [v for v in "xrp" if re.search(rf"\b{v}\b", text)]
    return "".join(f"all {v} " for v in used) + f"({text})"


def pick_keys(rng, options, low, high):
    for _ in range(60):
        keys = rng.sample(options, min(rng.randint(low, high), len(options)))
        if compatible(keys):
            return sorted(keys, key=options.index)
    return [options[0]]


def base_atoms(kind, actor, with_about=True):
    atoms = list(ACTOR[actor]["atoms"])
    return atoms, [TYPE[kind]["atom"]] + (["about(r,p)"] if with_about else [])


def rule_permission(rng, dev):
    kind = rng.choice(list(TYPE))
    actor = rng.choice(list(TYPE[kind]["actors"]))
    keys = pick_keys(rng, TYPE[kind]["actors"][actor], 1, 2)
    who = ACTOR[actor]
    conds = join_and([cond_text(k, actor) for k in keys])
    rec = record_np(kind, actor)
    options = [f"{cap(who['np'])} may access {rec} if {conds}.", f"{cap(who['pl'])} may access {rec} if {conds}.",
               f"{cap(who['np'])} may access {rec}, as long as {conds}.",
               f"{cap(who['np'])} is allowed to access {rec} when {conds}.",
               f"{cap(who['np'])} may access {rec} whenever {conds}.",
               f"{cap(who['np'])} has the right to access {rec} if {conds}."]
    rel = [COND[k][2] for k in keys if COND[k][0] == "rel"]
    rest = [COND[k][2] for k in keys if COND[k][0] != "rel"]
    actor_atoms, record_atoms = base_atoms(kind, actor)
    return wording(random.Random(rng.random()), options, dev), \
        formula(actor_atoms + rel + record_atoms + rest, "mayaccess(x,r)"), "permission"


def rule_only_if(rng, dev):
    kind = rng.choice(list(TYPE))
    actor = rng.choice(list(TYPE[kind]["actors"]))
    keys = pick_keys(rng, TYPE[kind]["actors"][actor], 1, 2)
    who = ACTOR[actor]
    alternatives = join_and([cond_text(k, actor) for k in keys], "or")
    rec = record_np(kind, actor, other=True)
    options = [f"{cap(who['np'])} may access {rec} only if {alternatives}.",
               f"{cap(who['np'])} may not access {rec} unless {alternatives}.",
               f"Access to {rec} by {who['np']} is allowed only if {alternatives}.",
               f"{cap(who['pl'])} may access {rec} only if {alternatives}.",
               f"{cap(who['np'])} is allowed to access {rec} only if {alternatives}.",
               f"{cap(who['np'])} must not access {rec} unless {alternatives}."]
    actor_atoms, record_atoms = base_atoms(kind, actor)
    premises = actor_atoms + record_atoms + ([] if actor == "parent" else ["x != p"]) + ["mayaccess(x,r)"]
    conclusion = " | ".join(COND[k][2] for k in keys)
    return wording(random.Random(rng.random()), options, dev), formula(premises, conclusion), "only_if"


PROHIBITION = {"contact": ["withdrawn", "not_consented"], "research": ["no_explicit"], "health": ["adult"]}


def rule_prohibition(rng, dev):
    kind = rng.choice(list(PROHIBITION))
    actor = rng.choice(["parent"] if kind == "health" else list(TYPE[kind]["actors"]))
    key = rng.choice(PROHIBITION[kind])
    extra = "not_pseudo" if kind == "research" and rng.random() < 0.4 else None
    who = ACTOR[actor]
    rec = record_np(kind, actor, other=True)
    if actor == "parent":
        tail = f" if {cond_text(key, actor)}"
        options = [f"No parent may access {rec}{tail}.", f"A parent must not access {rec}{tail}.",
                   f"{cap(who['np'])} is not allowed to access {rec}{tail}.", f"A parent may not access {rec}{tail}.",
                   f"Parents may not access {rec}{tail}.", f"Parents must not access {rec}{tail}.",
                   f"It is forbidden for a parent to access {rec}{tail}."]
    else:
        tail = f" who {COND[key][1]}" + (f", if {COND[extra][1]}" if extra else "")
        options = [f"No {who['np'].split(' ', 1)[1]} may access {rec}{tail}.", f"{cap(who['np'])} must not access {rec}{tail}.",
                   f"{cap(who['np'])} is not allowed to access {rec}{tail}.", f"{cap(who['np'])} may not access {rec}{tail}.",
                   f"{cap(who['pl'])} may not access {rec}{tail}.", f"{cap(who['pl'])} must not access {rec}{tail}.",
                   f"It is forbidden for {who['np']} to access {rec}{tail}."]
    actor_atoms, record_atoms = base_atoms(kind, actor)
    premises = actor_atoms + record_atoms + ([] if actor == "parent" else ["x != p"]) + [COND[key][2]] + \
        ([COND[extra][2]] if extra else [])
    return wording(random.Random(rng.random()), options, dev), formula(premises, "-mayaccess(x,r)"), "prohibition"


def clause(rng, kind):
    """One exception clause (English, formula) for a record type."""
    actor = rng.choice(list(TYPE[kind]["actors"]))
    who = ACTOR[actor]
    keys = pick_keys(rng, TYPE[kind]["actors"][actor], 1, 2)
    word = "or" if rng.random() < 0.5 else "and"
    keys = keys if compatible(keys) else keys[:1]
    english = f"{who['np']}{' of that person' if actor == 'parent' else ''}, if " + \
        join_and([cond_text(k, actor).replace("the child", "that person") for k in keys], word)
    atoms = list(who["atoms"])
    parts = [COND[k][2] for k in keys]
    if len(parts) > 1:
        glue = " | " if word == "or" else " & "
        atoms.append("(" + glue.join(parts) + ")")
    else:
        atoms += parts
    return english, "(" + " & ".join(atoms) + ")" if len(atoms) > 1 else atoms[0]


def rule_exception(rng, dev):
    kind = rng.choice(list(TYPE))
    items = [("that person", "x = p")] if rng.random() < 0.85 else []
    for _ in range(rng.randint(1, 2)):
        item = clause(rng, kind)
        if item not in items:
            items.append(item)
    noun = TYPE[kind]["noun"]
    thing = "a person's " + noun if kind != "research" else "a research file about a person"
    listing = "; ".join(e for e, _ in items[:-1]) + ("; or " if len(items) > 1 else "") + items[-1][0]
    options = [f"No one may access {thing}, except: {listing}.", f"Nobody may access {thing} except: {listing}.",
               f"No one may access {thing}, except: {listing}.",
               f"Only the following may access {thing}: {listing}."]
    premises = [TYPE[kind]["atom"], "about(r,p)", "mayaccess(x,r)"]
    return wording(random.Random(rng.random()), options, dev), \
        formula(premises, " | ".join(f for _, f in items)), "exception"


def rule_class(rng, dev):
    actor = rng.choice(["researcher", "researcher_approved"])
    key = rng.choice(["pseudo", "pseudo", "not_pseudo"])
    who = ACTOR[actor]
    adjective = "pseudonymised " if key == "pseudo" else ""
    suffix = " that is not pseudonymised" if key == "not_pseudo" else ""
    options = [f"{cap(who['np'])} may access any {adjective}research file{suffix}.",
               f"{cap(who['pl'])} may access every {adjective}research file{suffix}.",
               f"{cap(who['np'])} is allowed to access any {adjective}research file{suffix}.",
               f"{cap(who['pl'])} are allowed to access every {adjective}research file{suffix}.",
               f"{cap(who['np'])} may open any {adjective}research file{suffix}.",
               f"{cap(who['np'])} is allowed to access all {adjective}research files{suffix}."]
    premises = ACTOR[actor]["atoms"] + ["research(r)", COND[key][2]]
    return wording(random.Random(rng.random()), options, dev), formula(premises, "mayaccess(x,r)"), "class"


def rule_self(rng, dev):
    kind = rng.choice(list(TYPE))
    noun, plural = TYPE[kind]["noun"], TYPE[kind]["plural"]
    options = [f"Every person may access any {noun} about themselves.", f"A person may always access the {plural} that concern them.",
               f"Everyone may access the {plural} about themselves.", f"Each person is allowed to access any {noun} about themselves.",
               f"Anyone may access any {noun} that is about them.", f"People may access the {plural} that are about themselves.",
               f"People are allowed to access every {noun} about themselves."]
    return wording(random.Random(rng.random()), options, dev), \
        formula([TYPE[kind]["atom"], "about(r,x)"], "mayaccess(x,r)"), "self"


RULE_FAMILIES = [(rule_permission, 36), (rule_only_if, 26), (rule_prohibition, 12), (rule_exception, 16),
                 (rule_class, 5), (rule_self, 5)]


# ----------------------------------------------------------------------------- checks

def predicates_of(formula_text):
    return set(re.findall(r"([A-Za-z_]\w*)\s*\(", re.sub(r"\b(all|exists)\s+\w+", " ", formula_text)))


def readable(formula_text, binary):
    return nl2p9.syntax_error([formula_text], binary) is None


def implies(a, b, binary):
    text = f"formulas(assumptions).\n  {a}.\nend_of_list.\nformulas(goals).\n  {b}.\nend_of_list.\n"
    return p9.run_text(text, binary, 5)[0] == 0


def equivalent_to_a_test_rule(formula_text, binary):
    mine = predicates_of(formula_text)
    for rule in TEST_RULES:
        if predicates_of(rule["fol"]) == mine and implies(formula_text, rule["fol"], binary) \
                and implies(rule["fol"], formula_text, binary):
            return rule["id"]
    return None


def check_facts(answer):
    for line in answer.splitlines():
        m = re.fullmatch(r"-?([a-z0-9]+)\(([^()]*)\)", line)
        if not m or m.group(1) not in ARITY or m.group(1) == "mayaccess" \
                or len(m.group(2).split(",")) != ARITY[m.group(1)]:
            raise SystemExit(f"generator bug, bad fact line: {line!r}")


def generate_rules(rng, count, dev, binary, seen):
    out, dropped, tries = [], {"unreadable": 0, "same as a test rule": 0, "duplicate": 0, "family cap": 0}, 0
    cap_exception = int(count * 0.22)          # the "no one ... except" family has many more combinations than the others
    families = [f for f, _ in RULE_FAMILIES]
    weights = [w for _, w in RULE_FAMILIES]
    # every combination in every wording: loop on random draws until `count` different rules are found
    while len(out) < count and tries < count * 80:
        tries += 1
        english, fol, family = rng.choices(families, weights)[0](rng, dev)
        if english in seen:
            dropped["duplicate"] += 1
            continue
        if family == "exception" and sum(r["family"] == "exception" for r in out) >= cap_exception:
            dropped["family cap"] += 1
            continue
        if not readable(fol, binary):
            dropped["unreadable"] += 1
            continue
        same = equivalent_to_a_test_rule(fol, binary)
        if same:
            dropped["same as a test rule"] += 1
            seen.add(english)
            continue
        seen.add(english)
        out.append({"task": "rules", "text": english, "answer": fol, "family": family})
    return out, dropped


def generate_facts(rng, count, dev, seen):
    out, tries = [], 0
    while len(out) < count and tries < count * 20:
        tries += 1
        text, facts = make_scenario(rng, dev)
        if text in seen:
            continue
        seen.add(text)
        check_facts(facts)
        out.append({"task": "facts", "text": text, "answer": facts})
    return out


def sentences_of(text):
    return {s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--facts", type=int, default=800, help="facts examples for training")
    parser.add_argument("--rules", type=int, default=400, help="rule examples for training (at most as many as exist)")
    parser.add_argument("--dev", type=float, default=0.12, help="dev size as a share of train")
    parser.add_argument("--seed", type=int, default=7)
    parser.add_argument("--out", default=os.path.join(HERE, "data"))
    args = parser.parse_args()
    binary = p9.find_prover9()
    rng = random.Random(args.seed)

    seen = {s["text"] for s in TEST_SCENARIOS} | {r["text"] for r in TEST_RULES}
    train_facts = generate_facts(rng, args.facts, False, seen)
    dev_facts = generate_facts(rng, max(10, int(args.facts * args.dev)), True, seen)
    train_rules, dropped_train = generate_rules(rng, args.rules, False, binary, seen)
    dev_rules, dropped_dev = generate_rules(rng, max(10, int(args.rules * args.dev)), True, binary, seen)

    os.makedirs(args.out, exist_ok=True)
    for name, rows in (("train", train_facts + train_rules), ("dev", dev_facts + dev_rules)):
        rng.shuffle(rows)
        with open(os.path.join(args.out, name + ".jsonl"), "w", encoding="utf-8") as f:
            for row in rows:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")

    test_sentences = set().union(*(sentences_of(s["text"]) for s in TEST_SCENARIOS))
    train_sentences = set().union(*(sentences_of(r["text"]) for r in train_facts))
    shared = sorted(test_sentences & train_sentences)
    stats = {"train": {"facts": len(train_facts), "rules": len(train_rules)},
             "dev": {"facts": len(dev_facts), "rules": len(dev_rules)},
             "rule_families_train": {fam: sum(r["family"] == fam for r in train_rules) for fam in sorted({r["family"] for r in train_rules})},
             "rules_dropped_train": dropped_train, "rules_dropped_dev": dropped_dev,
             "test_sentences_also_in_train": f"{len(shared)} of {len(test_sentences)}", "shared_sentences": shared,
             "seed": args.seed}
    with open(os.path.join(args.out, "stats.json"), "w", encoding="utf-8") as f:
        json.dump(stats, f, indent=1, ensure_ascii=False)
    with open(os.path.join(args.out, "preview.md"), "w", encoding="utf-8") as f:
        f.write("# Samples of the generated data\n\nTrain, first 12 of each task; then 6 of the dev set (held-out wordings).\n\n")
        for title, rows in (("Facts, train", train_facts[:12]), ("Rules, train", train_rules[:12]),
                            ("Facts, dev", dev_facts[:6]), ("Rules, dev", dev_rules[:6])):
            f.write(f"## {title}\n\n")
            for row in rows:
                f.write(f"**{row['text']}**\n\n```\n{row['answer']}\n```\n\n")
    print(json.dumps({k: v for k, v in stats.items() if k != "shared_sentences"}, indent=1))


if __name__ == "__main__":
    main()
