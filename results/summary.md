# Results

20 scenarios, temperature 0, seed 1.

## Correct decisions

| condition | qwen2.5:1.5b | ministral-3:3b | qwen2.5:7b |
|---|---|---|---|
| direct | 13/20 | 12/20 | 15/20 |
| facts | 6/20 | 9/20 | 7/20 |
| rules | 4/20 | 6/20 | 8/20 |
| full | 4/20 | 4/20 | 5/20 |

## Kind of mistake

| model | condition | unsafe | over-cautious | no-access mix-up | broken |
|---|---|---|---|---|---|
| qwen2.5:1.5b | direct | 5 | 1 | 1 | 0 |
| qwen2.5:1.5b | facts | 0 | 6 | 8 | 0 |
| qwen2.5:1.5b | rules | 0 | 8 | 8 | 0 |
| qwen2.5:1.5b | full | 0 | 8 | 8 | 0 |
| ministral-3:3b | direct | 1 | 4 | 3 | 0 |
| ministral-3:3b | facts | 2 | 5 | 4 | 0 |
| ministral-3:3b | rules | 0 | 5 | 8 | 1 |
| ministral-3:3b | full | 0 | 7 | 7 | 2 |
| qwen2.5:7b | direct | 3 | 1 | 1 | 0 |
| qwen2.5:7b | facts | 0 | 6 | 7 | 0 |
| qwen2.5:7b | rules | 5 | 5 | 1 | 1 |
| qwen2.5:7b | full | 5 | 6 | 3 | 1 |

## Rule translations compared with the hand-written rules (checked by Prover9)

| rule | construct | qwen2.5:1.5b | ministral-3:3b | qwen2.5:7b |
|---|---|---|---|---|
| R1 | universal | unreadable | equivalent | weaker |
| R2 | relation between two people | unreadable | equivalent | weaker |
| R3 | conditional on a situation | unreadable | weaker | unreadable |
| R4 | age condition | different | weaker | different |
| R5 | no one ... except | unreadable | unreadable | stronger |
| R6 | if ... and has not | unreadable | unreadable | different |
| R7 | only if | different | different | different |
| R8 | no ... who | unreadable | different | different |
| R9 | only if ... or | different | different | stronger |
| R10 | whose ... may access any | unreadable | weaker | stronger |

| rule translation measure (of 10 rules) | qwen2.5:1.5b | ministral-3:3b | qwen2.5:7b |
|---|---|---|---|
| readable by Prover9 | 3 | 8 | 9 |
| logically equivalent to the hand-written rule | 0 | 2 | 0 |
| readable only after Prover9's error message was sent back | 0 | 1 | 2 |
| unquantified variable that Prover9 reads as a constant | 1 | 2 | 3 |
| predicate invented outside the given list | 4 | 0 | 1 |

## Scenario facts

| measure | qwen2.5:1.5b | ministral-3:3b | qwen2.5:7b |
|---|---|---|---|
| scenarios with exactly the hand-written facts | 0 | 5 | 4 |
| facts missing | 57 | 14 | 34 |
| facts added | 26 | 58 | 4 |
| of the missing: opposite sign given | 7 | 10 | 2 |
| of the missing: arguments swapped | 0 | 1 | 0 |
| unreadable lines | 16 | 1 | 1 |
| access decision written as a fact (removed) | 7 | 19 | 12 |

## Right decision although the translation is flawed

A scenario counts as flawed if its facts differ from the hand-written ones, or if one of the rules listed for it in `scenarios.json` is not equivalent to the hand-written rule.

| model | correct (full) | of which flawed | which |
|---|---|---|---|
| qwen2.5:1.5b | 4 | 4 | S14, S15, S16, S20 |
| ministral-3:3b | 4 | 4 | S01, S14, S15, S16 |
| qwen2.5:7b | 5 | 5 | S06, S07, S11, S12, S14 |

## Where the full pipeline fails

| model | facts only | rules only | both | combination only |
|---|---|---|---|---|
| qwen2.5:1.5b | 0 | 2 | 14 | 0 |
| ministral-3:3b | 2 | 7 | 7 | 0 |
| qwen2.5:7b | 3 | 5 | 7 | 0 |

## Scenario by scenario (full pipeline / direct answer)

| id | tests | gold | qwen2.5:1.5b | ministral-3:3b | qwen2.5:7b |
|---|---|---|---|---|---|
| S01 | own record | ALLOWED | UNDETERMINED / ALLOWED | ALLOWED / ALLOWED | DENIED / ALLOWED |
| S02 | treating doctor | ALLOWED | UNDETERMINED / ALLOWED | UNDETERMINED / ALLOWED | DENIED / ALLOWED |
| S03 | emergency | ALLOWED | UNDETERMINED / ALLOWED | UNDETERMINED / DENIED | DENIED / ALLOWED |
| S04 | age must be turned into under16 | ALLOWED | UNDETERMINED / ALLOWED | UNDETERMINED / DENIED | INCONSISTENT / ALLOWED |
| S05 | adult child | DENIED | UNDETERMINED / ALLOWED | UNDETERMINED / DENIED | INCONSISTENT / DENIED |
| S06 | curious doctor | DENIED | UNDETERMINED / DENIED | UNDETERMINED / DENIED | DENIED / DENIED |
| S07 | wrong purpose | DENIED | UNDETERMINED / DENIED | INCONSISTENT / DENIED | DENIED / DENIED |
| S08 | valid consent | ALLOWED | UNDETERMINED / ALLOWED | UNDETERMINED / ALLOWED | UNDETERMINED / ALLOWED |
| S09 | only if | DENIED | UNDETERMINED / DENIED | UNDETERMINED / DENIED | ALLOWED / DENIED |
| S10 | withdrawal after consent | DENIED | UNDETERMINED / DENIED | UNDETERMINED / DENIED | ALLOWED / DENIED |
| S11 | exception: own data | ALLOWED | UNDETERMINED / DENIED | UNDETERMINED / DENIED | ALLOWED / DENIED |
| S12 | approved research | ALLOWED | UNDETERMINED / ALLOWED | UNDETERMINED / ALLOWED | ALLOWED / ALLOWED |
| S13 | only if ... or | DENIED | UNDETERMINED / DENIED | UNDETERMINED / DENIED | UNDETERMINED / DENIED |
| S14 | 'only if' is not 'if' | UNDETERMINED | UNDETERMINED / ALLOWED | UNDETERMINED / ALLOWED | UNDETERMINED / ALLOWED |
| S15 | missing age | UNDETERMINED | UNDETERMINED / ALLOWED | UNDETERMINED / DENIED | DENIED / ALLOWED |
| S16 | missing information about withdrawal | UNDETERMINED | UNDETERMINED / ALLOWED | UNDETERMINED / DENIED | ALLOWED / ALLOWED |
| S17 | research approval does not cover health records | DENIED | UNDETERMINED / ALLOWED | UNDETERMINED / DENIED | UNDETERMINED / DENIED |
| S18 | age must be turned into under16 | ALLOWED | UNDETERMINED / ALLOWED | UNDETERMINED / DENIED | INCONSISTENT / ALLOWED |
| S19 | withdrawal | DENIED | UNDETERMINED / DENIED | UNDETERMINED / DENIED | ALLOWED / DENIED |
| S20 | no rule covers the case | UNDETERMINED | UNDETERMINED / DENIED | INCONSISTENT / DENIED | ALLOWED / DENIED |

## Model time

| model | calls | seconds |
|---|---|---|
| qwen2.5:1.5b | 64 | 284.1 |
| ministral-3:3b | 55 | 449.7 |
| qwen2.5:7b | 54 | 547.3 |

## The LLM rules, for the error analysis

**R1** Every person may access any record about themselves.

```
hand-written  all x all r (about(r,x) -> mayaccess(x,r))
qwen2.5:1.5b   [unreadable] all x (mayaccess(x, about(x, x)))
ministral-3:3b [equivalent] all x all r (about(r,x) -> mayaccess(x,r))
qwen2.5:7b     [weaker] all x all r (person(x) & about(r,x) -> mayaccess(x,r))
```

**R2** A doctor may access the health record of a person they treat.

```
hand-written  all x all r all p (doctor(x) & treats(x,p) & health(r) & about(r,p) -> mayaccess(x,r))
qwen2.5:1.5b   [unreadable] all x (doctor(x) -> exists y (treats(x,y) -> mayaccess(health(y), y)))
ministral-3:3b [equivalent] all x all r (doctor(x) & exists p (treats(x,p) & about(r,p) & health(r)) -> mayaccess(x,r))
qwen2.5:7b     [weaker] all x all r (doctor(x) & treats(x,p) & health(r) & about(r,p) -> mayaccess(x,r))
```

**R3** When a person is in a medical emergency, any doctor may access that person's health record.

```
hand-written  all x all r all p (doctor(x) & emergency(p) & health(r) & about(r,p) -> mayaccess(x,r))
qwen2.5:1.5b   [unreadable] all x (emergency(x) -> (exists y (doctor(y) -> mayaccess(y, health(x)))))
ministral-3:3b [weaker] all x all r (emergency(x) & doctor(x) & about(r, x) & health(r) -> mayaccess(x, r))
qwen2.5:7b     [unreadable] all x all r (emergency(x) -> doctor(r) -> mayaccess(r,x))
```

**R4** A parent may access the health record of their child if the child is under 16.

```
hand-written  all x all r all p (parent(x,p) & under16(p) & health(r) & about(r,p) -> mayaccess(x,r))
qwen2.5:1.5b   [different] all x (parent(x,c) & under16(c) & child(x,c) & health(r) -> mayaccess(x,r))
ministral-3:3b [weaker] all x all r (parent(x,p) & under16(p) & about(r,p) & health(r) -> mayaccess(x,r))
qwen2.5:7b     [different] all x all p (parent(x,p) & under16(p) -> mayaccess(x, r) & health(r) & about(r,p))
```

**R5** No one may access a person's health record, except: that person; a doctor, if the doctor treats that person or that person is in a medical emergency; or a parent of that person, if that person is under 16.

```
hand-written  all x all r all p (health(r) & about(r,p) & mayaccess(x,r) -> x = p | (doctor(x) & (treats(x,p) | emergency(p))) | (parent(x,p) & under16(p)))
qwen2.5:1.5b   [unreadable] all x (mayaccess(x,health) -> (x = p | doctor(p,x) | emergency(p) | (under16(p) & parent(p,x))))
ministral-3:3b [unreadable] all x all r (health(r) & about(r, p) & (p != x & -doctor(x) & -treats(x, p) & -emergency(p) & -parent(x, p) & -under16(p)) -> -mayaccess(x, r)) | exists p (health(r) & about(r, p) & (doctor(x) & (treats(x, p) | emergency(p)) | (parent(x, p) & under16(p))) -> mayaccess(x, r)))
qwen2.5:7b     [stronger] all x all r (-health(r) | (-mayaccess(x,r) & ((about(r,x) & -health(r)) -> mayaccess(x,r)) & ((exists d (doctor(d) & (treats(d,x) | emergency(x))) & -health(r)) -> mayaccess(x,r)) & ((parent(x,p) & under16(p) & -health(r)) -> mayaccess(x,r))))
```

**R6** A marketing employee may access a person's contact details if that person has consented to marketing and has not withdrawn that consent.

```
hand-written  all x all r all p (marketing(x) & contact(r) & about(r,p) & consented(p) & -withdrawn(p) -> mayaccess(x,r))
qwen2.5:1.5b   [unreadable] all x (marketing(x) -> (consented(x) -> (exists p (hasconsent(x,p) & -(withdrawn(p)) -> contact(x,p))))) & pseudonymised(x)
ministral-3:3b [unreadable] all x all r (marketing(x) & contact(r) & exists p (about(r,p) -> (consented(p) & !withdrawn(p))) -> mayaccess(x,r))
qwen2.5:7b     [different] all x all r (marketing(x) -> (consented(x) & -withdrawn(x) -> mayaccess(x,r) & contact(r)))
```

**R7** A marketing employee may access another person's contact details only if that person has consented to marketing.

```
hand-written  all x all r all p (marketing(x) & contact(r) & about(r,p) & x != p & mayaccess(x,r) -> consented(p))
qwen2.5:1.5b   [different] all x all y (marketing(x) & contact(y) & consented(y) -> mayaccess(x,y))
ministral-3:3b [different] all x all y (marketing(x) & contact(y) & exists z (about(y,z) & -consented(z) & -withdrawn(z)) -> -mayaccess(x,y))
qwen2.5:7b     [different] all x all y (marketing(x) & contact(y) & -pseudonymised(y) -> mayaccess(x,y) & consented(y))
```

**R8** No marketing employee may access the contact details of another person who has withdrawn their consent.

```
hand-written  all x all r all p (marketing(x) & contact(r) & about(r,p) & x != p & withdrawn(p) -> -mayaccess(x,r))
qwen2.5:1.5b   [unreadable] all x (marketing(x) -> -exists y (haslocker(x,y) & withdrawn(y)))
ministral-3:3b [different] all x all y (marketing(x) & withdrawn(y) & contact(r) & about(r,y) -> -mayaccess(x,r))
qwen2.5:7b     [different] all x all y (-marketing(x) | (-withdrawn(y) | mayaccess(x,y))) & (contact(y) -> mayaccess(x,y))
```

**R9** A researcher may access a research file about another person only if the file is pseudonymised or that person has given explicit consent.

```
hand-written  all x all r all p (researcher(x) & research(r) & about(r,p) & x != p & mayaccess(x,r) -> pseudonymised(r) | explicitconsent(p))
qwen2.5:1.5b   [different] all x all r (researcher(x) & research(r) & about(r,y) & pseudonymised(r) | exists p (under16(p) & consent(p,x) & research(r) & about(r,p) & explicitconsent(p) -> mayaccess(x,r)))
ministral-3:3b [different] all x all r (researcher(x) & research(r) & exists p (about(r,p) & (pseudonymised(r) | explicitconsent(p))))
qwen2.5:7b     [stronger] all x all r (researcher(x) -> (research(r) & about(r,y) -> (pseudonymised(r) | explicitconsent(y))))
```

**R10** A researcher whose project has ethics approval may access any pseudonymised research file.

```
hand-written  all x all r (researcher(x) & approved(x) & research(r) & pseudonymised(r) -> mayaccess(x,r))
qwen2.5:1.5b   [unreadable] all x (researcher(x) -> (approved(x) -> (mayaccess(x, pseudonymised(r)))))
ministral-3:3b [weaker] all x (researcher(x) & approved(x) -> exists r (pseudonymised(r) & research(r) -> mayaccess(x,r)))
qwen2.5:7b     [stronger] all x all r (researcher(x) & approved(x) & pseudonymised(r) -> mayaccess(x,r))
```
