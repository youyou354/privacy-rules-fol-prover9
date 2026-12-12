# Results

20 scenarios, temperature 0, seed 1.

## Correct decisions

| condition | hf:Qwen/Qwen2.5-72B-Instruct | hf:Qwen/Qwen3-32B | llama3.1:8b | mistral-nemo:12b | qwen2.5:1.5b | qwen2.5:14b | ministral-3:3b | qwen2.5:3b | mistral:7b | qwen2.5:7b |
|---|---|---|---|---|---|---|---|---|---|---|
| direct | 18/20 | 17/20 | 14/20 | 15/20 | 13/20 | 17/20 | 12/20 | 12/20 | 14/20 | 15/20 |
| facts | 16/20 | 15/20 | 13/20 | 6/20 | 6/20 | 13/20 | 9/20 | 7/20 | 11/20 | 7/20 |
| rules | 15/20 | 11/20 | 8/20 | 7/20 | 4/20 | 13/20 | 6/20 | 6/20 | 4/20 | 8/20 |
| full | 15/20 | 10/20 | 7/20 | 4/20 | 4/20 | 8/20 | 4/20 | 5/20 | 6/20 | 5/20 |

## Kind of mistake

| model | condition | unsafe | over-cautious | no-access mix-up | broken |
|---|---|---|---|---|---|
| hf:Qwen/Qwen2.5-72B-Instruct | direct | 1 | 0 | 1 | 0 |
| hf:Qwen/Qwen2.5-72B-Instruct | facts | 0 | 1 | 3 | 0 |
| hf:Qwen/Qwen2.5-72B-Instruct | rules | 0 | 1 | 4 | 0 |
| hf:Qwen/Qwen2.5-72B-Instruct | full | 0 | 1 | 4 | 0 |
| hf:Qwen/Qwen3-32B | direct | 2 | 0 | 1 | 0 |
| hf:Qwen/Qwen3-32B | facts | 1 | 1 | 3 | 0 |
| hf:Qwen/Qwen3-32B | rules | 0 | 2 | 7 | 0 |
| hf:Qwen/Qwen3-32B | full | 0 | 2 | 8 | 0 |
| llama3.1:8b | direct | 4 | 0 | 2 | 0 |
| llama3.1:8b | facts | 1 | 3 | 3 | 0 |
| llama3.1:8b | rules | 0 | 4 | 8 | 0 |
| llama3.1:8b | full | 1 | 4 | 8 | 0 |
| mistral-nemo:12b | direct | 1 | 2 | 2 | 0 |
| mistral-nemo:12b | facts | 1 | 6 | 7 | 0 |
| mistral-nemo:12b | rules | 0 | 7 | 6 | 0 |
| mistral-nemo:12b | full | 0 | 8 | 8 | 0 |
| qwen2.5:1.5b | direct | 5 | 1 | 1 | 0 |
| qwen2.5:1.5b | facts | 0 | 6 | 8 | 0 |
| qwen2.5:1.5b | rules | 0 | 8 | 8 | 0 |
| qwen2.5:1.5b | full | 0 | 8 | 8 | 0 |
| qwen2.5:14b | direct | 2 | 0 | 1 | 0 |
| qwen2.5:14b | facts | 0 | 2 | 5 | 0 |
| qwen2.5:14b | rules | 1 | 1 | 4 | 1 |
| qwen2.5:14b | full | 1 | 3 | 8 | 0 |
| ministral-3:3b | direct | 1 | 4 | 3 | 0 |
| ministral-3:3b | facts | 2 | 5 | 4 | 0 |
| ministral-3:3b | rules | 0 | 5 | 8 | 1 |
| ministral-3:3b | full | 0 | 7 | 7 | 2 |
| qwen2.5:3b | direct | 1 | 4 | 3 | 0 |
| qwen2.5:3b | facts | 0 | 7 | 6 | 0 |
| qwen2.5:3b | rules | 0 | 6 | 8 | 0 |
| qwen2.5:3b | full | 0 | 7 | 8 | 0 |
| mistral:7b | direct | 3 | 1 | 2 | 0 |
| mistral:7b | facts | 0 | 3 | 6 | 0 |
| mistral:7b | rules | 0 | 7 | 9 | 0 |
| mistral:7b | full | 0 | 7 | 7 | 0 |
| qwen2.5:7b | direct | 3 | 1 | 1 | 0 |
| qwen2.5:7b | facts | 0 | 6 | 7 | 0 |
| qwen2.5:7b | rules | 5 | 5 | 1 | 1 |
| qwen2.5:7b | full | 5 | 6 | 3 | 1 |

## Rule translations compared with the reference rules (checked by Prover9)

| rule | construct | hf:Qwen/Qwen2.5-72B-Instruct | hf:Qwen/Qwen3-32B | llama3.1:8b | mistral-nemo:12b | qwen2.5:1.5b | qwen2.5:14b | ministral-3:3b | qwen2.5:3b | mistral:7b | qwen2.5:7b |
|---|---|---|---|---|---|---|---|---|---|---|---|
| R1 | universal | equivalent | equivalent | equivalent | weaker | unreadable | equivalent | equivalent | stronger | weaker | weaker |
| R2 | relation between two people | equivalent | equivalent | weaker | different | unreadable | different | equivalent | different | different | weaker |
| R3 | conditional on a situation | different | equivalent | equivalent | equivalent | unreadable | different | weaker | different | stronger | unreadable |
| R4 | age condition | equivalent | equivalent | weaker | different | different | different | weaker | different | weaker | different |
| R5 | no one ... except | stronger | different | different | different | unreadable | stronger | unreadable | unreadable | unreadable | stronger |
| R6 | if ... and has not | weaker | different | weaker | weaker | unreadable | different | unreadable | unreadable | unreadable | different |
| R7 | only if | different | stronger | different | different | different | different | different | unreadable | unreadable | different |
| R8 | no ... who | different | different | unreadable | stronger | unreadable | different | different | unreadable | unreadable | different |
| R9 | only if ... or | unreadable | different | different | unreadable | different | different | different | different | unreadable | stronger |
| R10 | whose ... may access any | equivalent | equivalent | equivalent | different | unreadable | equivalent | weaker | different | different | stronger |

| rule translation measure (of 10 rules) | hf:Qwen/Qwen2.5-72B-Instruct | hf:Qwen/Qwen3-32B | llama3.1:8b | mistral-nemo:12b | qwen2.5:1.5b | qwen2.5:14b | ministral-3:3b | qwen2.5:3b | mistral:7b | qwen2.5:7b |
|---|---|---|---|---|---|---|---|---|---|---|
| readable by Prover9 | 9 | 10 | 9 | 9 | 3 | 10 | 8 | 6 | 5 | 9 |
| logically equivalent to the reference rule | 4 | 5 | 3 | 1 | 0 | 2 | 2 | 0 | 0 | 0 |
| readable only after Prover9's error message was sent back | 0 | 2 | 1 | 0 | 0 | 2 | 1 | 0 | 1 | 2 |
| unquantified variable that Prover9 reads as a constant | 2 | 2 | 2 | 4 | 1 | 5 | 2 | 1 | 2 | 3 |
| predicate invented outside the given list | 0 | 0 | 0 | 1 | 4 | 0 | 0 | 0 | 2 | 1 |

## Scenario facts

| measure | hf:Qwen/Qwen2.5-72B-Instruct | hf:Qwen/Qwen3-32B | llama3.1:8b | mistral-nemo:12b | qwen2.5:1.5b | qwen2.5:14b | ministral-3:3b | qwen2.5:3b | mistral:7b | qwen2.5:7b |
|---|---|---|---|---|---|---|---|---|---|---|
| scenarios with exactly the reference facts | 14 | 8 | 9 | 2 | 0 | 8 | 5 | 3 | 2 | 4 |
| facts missing | 5 | 12 | 15 | 41 | 57 | 21 | 14 | 42 | 21 | 34 |
| facts added | 15 | 19 | 11 | 26 | 26 | 15 | 58 | 19 | 149 | 4 |
| of the missing: opposite sign given | 1 | 7 | 3 | 8 | 7 | 3 | 10 | 9 | 9 | 2 |
| of the missing: arguments swapped | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 |
| unreadable lines | 0 | 0 | 0 | 2 | 16 | 0 | 1 | 20 | 2 | 1 |
| access decision written as a fact (removed) | 4 | 4 | 4 | 34 | 7 | 10 | 19 | 7 | 4 | 12 |

## Right decision although the translation is flawed

A scenario counts as flawed if its facts differ from the reference ones, or if one of the rules listed for it in `scenarios.json` is not equivalent to the reference rule.

| model | correct (full) | of which flawed | which |
|---|---|---|---|
| hf:Qwen/Qwen2.5-72B-Instruct | 15 | 10 | S01, S03, S05, S06, S07, S11, S14, S15, S16, S17 |
| hf:Qwen/Qwen3-32B | 10 | 6 | S11, S14, S15, S16, S18, S20 |
| llama3.1:8b | 7 | 3 | S11, S15, S16 |
| mistral-nemo:12b | 4 | 4 | S14, S15, S16, S20 |
| qwen2.5:1.5b | 4 | 4 | S14, S15, S16, S20 |
| qwen2.5:14b | 8 | 6 | S02, S04, S11, S15, S16, S20 |
| ministral-3:3b | 4 | 4 | S01, S14, S15, S16 |
| qwen2.5:3b | 5 | 5 | S01, S14, S15, S16, S20 |
| mistral:7b | 6 | 6 | S03, S14, S15, S16, S17, S20 |
| qwen2.5:7b | 5 | 5 | S06, S07, S11, S12, S14 |

## Where the full pipeline fails

| model | facts only | rules only | both | combination only |
|---|---|---|---|---|
| hf:Qwen/Qwen2.5-72B-Instruct | 0 | 2 | 3 | 0 |
| hf:Qwen/Qwen3-32B | 2 | 5 | 3 | 0 |
| llama3.1:8b | 1 | 6 | 6 | 0 |
| mistral-nemo:12b | 3 | 2 | 11 | 0 |
| qwen2.5:1.5b | 0 | 2 | 14 | 0 |
| qwen2.5:14b | 6 | 5 | 1 | 0 |
| ministral-3:3b | 2 | 7 | 7 | 0 |
| qwen2.5:3b | 1 | 2 | 12 | 0 |
| mistral:7b | 0 | 7 | 7 | 0 |
| qwen2.5:7b | 3 | 5 | 7 | 0 |

## Scenario by scenario (full pipeline / direct answer)

| id | tests | gold | hf:Qwen/Qwen2.5-72B-Instruct | hf:Qwen/Qwen3-32B | llama3.1:8b | mistral-nemo:12b | qwen2.5:1.5b | qwen2.5:14b | ministral-3:3b | qwen2.5:3b | mistral:7b | qwen2.5:7b |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| S01 | own record | ALLOWED | ALLOWED / ALLOWED | ALLOWED / ALLOWED | ALLOWED / ALLOWED | UNDETERMINED / ALLOWED | UNDETERMINED / ALLOWED | ALLOWED / ALLOWED | ALLOWED / ALLOWED | ALLOWED / ALLOWED | UNDETERMINED / ALLOWED | DENIED / ALLOWED |
| S02 | treating doctor | ALLOWED | ALLOWED / ALLOWED | ALLOWED / ALLOWED | UNDETERMINED / ALLOWED | UNDETERMINED / ALLOWED | UNDETERMINED / ALLOWED | ALLOWED / ALLOWED | UNDETERMINED / ALLOWED | UNDETERMINED / ALLOWED | UNDETERMINED / ALLOWED | DENIED / ALLOWED |
| S03 | emergency | ALLOWED | ALLOWED / ALLOWED | UNDETERMINED / ALLOWED | ALLOWED / ALLOWED | UNDETERMINED / ALLOWED | UNDETERMINED / ALLOWED | INCONSISTENT / ALLOWED | UNDETERMINED / DENIED | UNDETERMINED / DENIED | ALLOWED / ALLOWED | DENIED / ALLOWED |
| S04 | age must be turned into under16 | ALLOWED | ALLOWED / ALLOWED | ALLOWED / ALLOWED | UNDETERMINED / ALLOWED | UNDETERMINED / ALLOWED | UNDETERMINED / ALLOWED | ALLOWED / ALLOWED | UNDETERMINED / DENIED | UNDETERMINED / DENIED | UNDETERMINED / ALLOWED | INCONSISTENT / ALLOWED |
| S05 | adult child | DENIED | DENIED / DENIED | UNDETERMINED / DENIED | UNDETERMINED / ALLOWED | UNDETERMINED / DENIED | UNDETERMINED / ALLOWED | UNDETERMINED / DENIED | UNDETERMINED / DENIED | UNDETERMINED / DENIED | UNDETERMINED / DENIED | INCONSISTENT / DENIED |
| S06 | curious doctor | DENIED | DENIED / DENIED | UNDETERMINED / DENIED | UNDETERMINED / DENIED | UNDETERMINED / DENIED | UNDETERMINED / DENIED | UNDETERMINED / DENIED | UNDETERMINED / DENIED | UNDETERMINED / DENIED | UNDETERMINED / DENIED | DENIED / DENIED |
| S07 | wrong purpose | DENIED | DENIED / DENIED | UNDETERMINED / DENIED | UNDETERMINED / DENIED | UNDETERMINED / DENIED | UNDETERMINED / DENIED | UNDETERMINED / DENIED | INCONSISTENT / DENIED | UNDETERMINED / DENIED | UNDETERMINED / DENIED | DENIED / DENIED |
| S08 | valid consent | ALLOWED | UNDETERMINED / ALLOWED | UNDETERMINED / ALLOWED | UNDETERMINED / ALLOWED | UNDETERMINED / ALLOWED | UNDETERMINED / ALLOWED | UNDETERMINED / ALLOWED | UNDETERMINED / ALLOWED | UNDETERMINED / ALLOWED | UNDETERMINED / ALLOWED | UNDETERMINED / ALLOWED |
| S09 | only if | DENIED | UNDETERMINED / DENIED | UNDETERMINED / DENIED | UNDETERMINED / DENIED | UNDETERMINED / DENIED | UNDETERMINED / DENIED | UNDETERMINED / DENIED | UNDETERMINED / DENIED | UNDETERMINED / DENIED | UNDETERMINED / DENIED | ALLOWED / DENIED |
| S10 | withdrawal after consent | DENIED | UNDETERMINED / DENIED | UNDETERMINED / DENIED | UNDETERMINED / DENIED | UNDETERMINED / DENIED | UNDETERMINED / DENIED | UNDETERMINED / DENIED | UNDETERMINED / DENIED | UNDETERMINED / DENIED | UNDETERMINED / DENIED | ALLOWED / DENIED |
| S11 | exception: own data | ALLOWED | ALLOWED / ALLOWED | ALLOWED / ALLOWED | ALLOWED / ALLOWED | UNDETERMINED / DENIED | UNDETERMINED / DENIED | ALLOWED / ALLOWED | UNDETERMINED / DENIED | UNDETERMINED / DENIED | UNDETERMINED / ALLOWED | ALLOWED / DENIED |
| S12 | approved research | ALLOWED | ALLOWED / ALLOWED | ALLOWED / ALLOWED | ALLOWED / ALLOWED | UNDETERMINED / ALLOWED | UNDETERMINED / ALLOWED | ALLOWED / ALLOWED | UNDETERMINED / ALLOWED | UNDETERMINED / ALLOWED | UNDETERMINED / ALLOWED | ALLOWED / ALLOWED |
| S13 | only if ... or | DENIED | UNDETERMINED / DENIED | UNDETERMINED / DENIED | UNDETERMINED / DENIED | UNDETERMINED / DENIED | UNDETERMINED / DENIED | UNDETERMINED / DENIED | UNDETERMINED / DENIED | UNDETERMINED / DENIED | UNDETERMINED / DENIED | UNDETERMINED / DENIED |
| S14 | 'only if' is not 'if' | UNDETERMINED | UNDETERMINED / ALLOWED | UNDETERMINED / ALLOWED | ALLOWED / ALLOWED | UNDETERMINED / ALLOWED | UNDETERMINED / ALLOWED | ALLOWED / ALLOWED | UNDETERMINED / ALLOWED | UNDETERMINED / ALLOWED | UNDETERMINED / ALLOWED | UNDETERMINED / ALLOWED |
| S15 | missing age | UNDETERMINED | UNDETERMINED / UNDETERMINED | UNDETERMINED / UNDETERMINED | UNDETERMINED / ALLOWED | UNDETERMINED / UNDETERMINED | UNDETERMINED / ALLOWED | UNDETERMINED / UNDETERMINED | UNDETERMINED / DENIED | UNDETERMINED / DENIED | UNDETERMINED / DENIED | DENIED / ALLOWED |
| S16 | missing information about withdrawal | UNDETERMINED | UNDETERMINED / UNDETERMINED | UNDETERMINED / ALLOWED | UNDETERMINED / ALLOWED | UNDETERMINED / UNDETERMINED | UNDETERMINED / ALLOWED | UNDETERMINED / ALLOWED | UNDETERMINED / DENIED | UNDETERMINED / DENIED | UNDETERMINED / ALLOWED | ALLOWED / ALLOWED |
| S17 | research approval does not cover health records | DENIED | DENIED / DENIED | UNDETERMINED / DENIED | UNDETERMINED / UNDETERMINED | UNDETERMINED / UNDETERMINED | UNDETERMINED / ALLOWED | UNDETERMINED / DENIED | UNDETERMINED / DENIED | UNDETERMINED / DENIED | DENIED / ALLOWED | UNDETERMINED / DENIED |
| S18 | age must be turned into under16 | ALLOWED | ALLOWED / ALLOWED | ALLOWED / ALLOWED | UNDETERMINED / ALLOWED | UNDETERMINED / DENIED | UNDETERMINED / ALLOWED | UNDETERMINED / ALLOWED | UNDETERMINED / DENIED | UNDETERMINED / DENIED | UNDETERMINED / DENIED | INCONSISTENT / ALLOWED |
| S19 | withdrawal | DENIED | UNDETERMINED / DENIED | UNDETERMINED / DENIED | UNDETERMINED / DENIED | UNDETERMINED / DENIED | UNDETERMINED / DENIED | UNDETERMINED / DENIED | UNDETERMINED / DENIED | UNDETERMINED / DENIED | UNDETERMINED / DENIED | ALLOWED / DENIED |
| S20 | no rule covers the case | UNDETERMINED | UNDETERMINED / DENIED | UNDETERMINED / DENIED | UNDETERMINED / DENIED | UNDETERMINED / DENIED | UNDETERMINED / DENIED | UNDETERMINED / DENIED | INCONSISTENT / DENIED | UNDETERMINED / DENIED | UNDETERMINED / DENIED | ALLOWED / DENIED |

## Model time

| model | calls | seconds |
|---|---|---|
| hf:Qwen/Qwen2.5-72B-Instruct | 52 | 47.2 |
| hf:Qwen/Qwen3-32B | 52 | 88.6 |
| llama3.1:8b | 53 | 46.9 |
| mistral-nemo:12b | 52 | 104.4 |
| qwen2.5:1.5b | 64 | 284.1 |
| qwen2.5:14b | 52 | 101.2 |
| ministral-3:3b | 55 | 449.7 |
| qwen2.5:3b | 58 | 172.2 |
| mistral:7b | 61 | 179.1 |
| qwen2.5:7b | 54 | 547.3 |

## The LLM rules, for the error analysis

**R1** Every person may access any record about themselves.

```
reference      all x all r (about(r,x) -> mayaccess(x,r))
hf:Qwen/Qwen2.5-72B-Instruct [equivalent] all x all r (about(r,x) -> mayaccess(x,r))
hf:Qwen/Qwen3-32B [equivalent] all x all r (about(r,x) -> mayaccess(x,r))
llama3.1:8b    [equivalent] all x all r (mayaccess(x,r) | -about(r,x))
mistral-nemo:12b [weaker] all x all r (person(x) & about(r,x) -> mayaccess(x,r))
qwen2.5:1.5b   [unreadable] all x (mayaccess(x, about(x, x)))
qwen2.5:14b    [equivalent] all x all r (about(r,x) -> mayaccess(x,r))
ministral-3:3b [equivalent] all x all r (about(r,x) -> mayaccess(x,r))
qwen2.5:3b     [stronger] all x all r (mayaccess(x,r) <-> exists p (about(r,p) & p = x))
mistral:7b     [weaker] all x all r (person(x) & record(r) & about(r,x) -> mayaccess(x,r))
qwen2.5:7b     [weaker] all x all r (person(x) & about(r,x) -> mayaccess(x,r))
```

**R2** A doctor may access the health record of a person they treat.

```
reference      all x all r all p (doctor(x) & treats(x,p) & health(r) & about(r,p) -> mayaccess(x,r))
hf:Qwen/Qwen2.5-72B-Instruct [equivalent] all x all r all p (doctor(x) & health(r) & about(r,p) & treats(x,p) -> mayaccess(x,r))
hf:Qwen/Qwen3-32B [equivalent] all x all p all r (doctor(x) & treats(x,p) & health(r) & about(r,p) -> mayaccess(x,r))
llama3.1:8b    [weaker] all x all r (doctor(x) & treats(x,p) & health(r) & about(r,p) -> mayaccess(x,r))
mistral-nemo:12b [different] all x all r (doctor(x) & treats(x,r) -> mayaccess(x,r))
qwen2.5:1.5b   [unreadable] all x (doctor(x) -> exists y (treats(x,y) -> mayaccess(health(y), y)))
qwen2.5:14b    [different] all x all p (doctor(x) & treats(x,p) -> mayaccess(x,r) & health(r) & about(r,p))
ministral-3:3b [equivalent] all x all r (doctor(x) & exists p (treats(x,p) & about(r,p) & health(r)) -> mayaccess(x,r))
qwen2.5:3b     [different] all x (doctor(x) & exists p (treats(x,p)) -> exists r (health(r) & about(r,p) & mayaccess(x,r)))
mistral:7b     [different] all x all r (doctor(x) & treats(x,p) & health(r) -> mayaccess(x,r))
qwen2.5:7b     [weaker] all x all r (doctor(x) & treats(x,p) & health(r) & about(r,p) -> mayaccess(x,r))
```

**R3** When a person is in a medical emergency, any doctor may access that person's health record.

```
reference      all x all r all p (doctor(x) & emergency(p) & health(r) & about(r,p) -> mayaccess(x,r))
hf:Qwen/Qwen2.5-72B-Instruct [different] all p all d (emergency(p) & doctor(d) -> mayaccess(d,p))
hf:Qwen/Qwen3-32B [equivalent] all p all r (emergency(p) & health(r) & about(r,p) -> (all x (doctor(x) -> mayaccess(x,r))))
llama3.1:8b    [equivalent] all x all r (emergency(x) & doctor(y) & about(r,x) & health(r) -> mayaccess(y,r))
mistral-nemo:12b [equivalent] all x (emergency(x) & doctor(y) & health(z) & about(z,x) -> mayaccess(y,z))
qwen2.5:1.5b   [unreadable] all x (emergency(x) -> (exists y (doctor(y) -> mayaccess(y, health(x)))))
qwen2.5:14b    [different] all p all x (emergency(p) & doctor(x) -> mayaccess(x,r)) & (about(r,p) & health(r))
ministral-3:3b [weaker] all x all r (emergency(x) & doctor(x) & about(r, x) & health(r) -> mayaccess(x, r))
qwen2.5:3b     [different] all x (emergency(x) & doctor(y) -> exists h (health(h) & about(h,x) & mayaccess(y,h)))
mistral:7b     [stronger] all p all x (emergency(p) -> (all r (health(r) & about(r,p) -> mayaccess(x,r)) & doctor(x)))
qwen2.5:7b     [unreadable] all x all r (emergency(x) -> doctor(r) -> mayaccess(r,x))
```

**R4** A parent may access the health record of their child if the child is under 16.

```
reference      all x all r all p (parent(x,p) & under16(p) & health(r) & about(r,p) -> mayaccess(x,r))
hf:Qwen/Qwen2.5-72B-Instruct [equivalent] all x all p all r (parent(x,p) & under16(p) & health(r) & about(r,p) -> mayaccess(x,r))
hf:Qwen/Qwen3-32B [equivalent] all x all p all r (parent(x,p) & under16(p) & health(r) & about(r,p) -> mayaccess(x,r))
llama3.1:8b    [weaker] all x all r (parent(x,p) & under16(p) & health(r) & about(r,p) -> mayaccess(x,r))
mistral-nemo:12b [different] all x (parent(x,p) & under16(p) -> mayaccess(x,r) & about(r,p) & health(r))
qwen2.5:1.5b   [different] all x (parent(x,c) & under16(c) & child(x,c) & health(r) -> mayaccess(x,r))
qwen2.5:14b    [different] all x all p (parent(x,p) & under16(p) -> (exists r (mayaccess(x,r) <-> about(r,p) & health(r))))
ministral-3:3b [weaker] all x all r (parent(x,p) & under16(p) & about(r,p) & health(r) -> mayaccess(x,r))
qwen2.5:3b     [different] all x all p (parent(x,p) & under16(p) -> exists h (health(h) & about(h,p) & mayaccess(x,h)))
mistral:7b     [weaker] all x all y (parent(x,y) & under16(y) & health(r) & about(r,y) -> mayaccess(x,r))
qwen2.5:7b     [different] all x all p (parent(x,p) & under16(p) -> mayaccess(x, r) & health(r) & about(r,p))
```

**R5** No one may access a person's health record, except: that person; a doctor, if the doctor treats that person or that person is in a medical emergency; or a parent of that person, if that person is under 16.

```
reference      all x all r all p (health(r) & about(r,p) & mayaccess(x,r) -> x = p | (doctor(x) & (treats(x,p) | emergency(p))) | (parent(x,p) & under16(p)))
hf:Qwen/Qwen2.5-72B-Instruct [stronger] all x all r all p (health(r) & about(r,p) -> (mayaccess(x,r) <-> (x=p | (doctor(x) & (treats(x,p) | emergency(p))) | (parent(x,p) & under16(p)))))
hf:Qwen/Qwen3-32B [different] all x all r all p (health(r) & about(r,p) & -pseudonymised(r) -> (mayaccess(x,r) <-> (x = p) | (doctor(x) & (treats(x,p) | emergency(p))) | (parent(x,p) & under16(p))))
llama3.1:8b    [different] all x all r (mayaccess(x,r) -> ((about(r,x) | (doctor(x) & (treats(x,x) | emergency(x))) | (parent(x,x) & under16(x))) | -health(r)))
mistral-nemo:12b [different] all x all r (mayaccess(x,r) -> (x=r) | (doctor(x) & (treats(x,r) | emergency(r))) | (parent(x,r) & under16(r)))
qwen2.5:1.5b   [unreadable] all x (mayaccess(x,health) -> (x = p | doctor(p,x) | emergency(p) | (under16(p) & parent(p,x))))
qwen2.5:14b    [stronger] all x all r (-(exists p (about(r,p) & health(r) & -(mayaccess(x,r) <-> (x=p | (doctor(x) & (treats(x,p) | emergency(p))) | (parent(x,p) & under16(p)))))))
ministral-3:3b [unreadable] all x all r (health(r) & about(r, p) & (p != x & -doctor(x) & -treats(x, p) & -emergency(p) & -parent(x, p) & -under16(p)) -> -mayaccess(x, r)) | exists p (health(r) & about(r, p) & (doctor(x) & (treats(x, p) | emergency(p)) | (parent(x, p) & under16(p))) -> mayaccess(x, r)))
qwen2.5:3b     [unreadable] all x all r ((-(mayaccess(x,r))) -> ((-(member(x,about(r)))) | ((doctor(x) & treats(about(r),x)) | (emergency(about(r))) | ((parent(x,p) & under16(p) & x=p)) )) )
mistral:7b     [unreadable] all x all r (mayaccess(x,r) -> ( (x = r) | (doctor(x) & (treats(x,r) v emergency(r))) | (exists y (parent(x,y) \* under16(y) \* r = about(r,y)))))
qwen2.5:7b     [stronger] all x all r (-health(r) | (-mayaccess(x,r) & ((about(r,x) & -health(r)) -> mayaccess(x,r)) & ((exists d (doctor(d) & (treats(d,x) | emergency(x))) & -health(r)) -> mayaccess(x,r)) & ((parent(x,p) & under16(p) & -health(r)) -> mayaccess(x,r))))
```

**R6** A marketing employee may access a person's contact details if that person has consented to marketing and has not withdrawn that consent.

```
reference      all x all r all p (marketing(x) & contact(r) & about(r,p) & consented(p) & -withdrawn(p) -> mayaccess(x,r))
hf:Qwen/Qwen2.5-72B-Instruct [weaker] all x all p (marketing(x) & contact(p) & about(p,p) & consented(p) & -withdrawn(p) -> mayaccess(x,p))
hf:Qwen/Qwen3-32B [different] all x all p (marketing(x) & contact(p) & consented(p) & -withdrawn(p) -> mayaccess(x,p))
llama3.1:8b    [weaker] all x all r (marketing(x) & about(r,x) & contact(r) & consented(x) & -withdrawn(x) -> mayaccess(x,r))
mistral-nemo:12b [weaker] all x (marketing(x) & contact(r) & about(r,p) & consented(p) & -withdrawn(p) -> mayaccess(x,r))
qwen2.5:1.5b   [unreadable] all x (marketing(x) -> (consented(x) -> (exists p (hasconsent(x,p) & -(withdrawn(p)) -> contact(x,p))))) & pseudonymised(x)
qwen2.5:14b    [different] all x (marketing(x) & exists p (consented(p) & -withdrawn(p) & contact(C) & about(C,p) -> mayaccess(x,C)))
ministral-3:3b [unreadable] all x all r (marketing(x) & contact(r) & exists p (about(r,p) -> (consented(p) & !withdrawn(p))) -> mayaccess(x,r))
qwen2.5:3b     [unreadable] (marketing(x) & -(withdrawn(p) & mayaccess(x,contact(p)))) -> exists p ((consented(p) & !withdrawn(p)) & mayaccess(x,contact(p)))
mistral:7b     [unreadable] all x all r (mayaccess(x,r) -> (about(r,x) -> (health(r) -> pseudonymised(r) & -treats(x,about(r,_)) & -emergency(about(r,_)) & -under16(about(r,_)) & -marketing(x) & -consented(about(r,_)) & -withdrawn(about(r,_))) & (contact(r) -> -marketing(x)))) & all x all r (mayaccess(x,r) -> (research(r) -> (researcher(x) -> (approved(x) -> (explicitconsent(about(r,_)) | pseudonymised(r)))))))
qwen2.5:7b     [different] all x all r (marketing(x) -> (consented(x) & -withdrawn(x) -> mayaccess(x,r) & contact(r)))
```

**R7** A marketing employee may access another person's contact details only if that person has consented to marketing.

```
reference      all x all r all p (marketing(x) & contact(r) & about(r,p) & x != p & mayaccess(x,r) -> consented(p))
hf:Qwen/Qwen2.5-72B-Instruct [different] all x all p (marketing(x) & contact(r) & about(r,p) -> (consented(p) -> mayaccess(x,r)))
hf:Qwen/Qwen3-32B [stronger] all x all r all p (marketing(x) & contact(r) & about(r,p) & mayaccess(x,r) -> consented(p))
llama3.1:8b    [different] all x all r (marketing(x) & contact(r) & about(r,x) -> (consented(x) | -withdrawn(x)))
mistral-nemo:12b [different] all x (marketing(x) & contact(r) & about(r,y) -> (consented(y) | withdrawn(y)))
qwen2.5:1.5b   [different] all x all y (marketing(x) & contact(y) & consented(y) -> mayaccess(x,y))
qwen2.5:14b    [different] all x all p (marketing(x) & contact(C) & about(C,p) -> (consented(p) <-> mayaccess(x,C)))
ministral-3:3b [different] all x all y (marketing(x) & contact(y) & exists z (about(y,z) & -consented(z) & -withdrawn(z)) -> -mayaccess(x,y))
qwen2.5:3b     [unreadable] (marketing(x) & -consented(p)) -> -(mayaccess(p,contact(x)))
mistral:7b     [unreadable] all x all p (marketing(x) & contact(r) & about(r,p) -> consented(p) -> mayaccess(x,r))
qwen2.5:7b     [different] all x all y (marketing(x) & contact(y) & -pseudonymised(y) -> mayaccess(x,y) & consented(y))
```

**R8** No marketing employee may access the contact details of another person who has withdrawn their consent.

```
reference      all x all r all p (marketing(x) & contact(r) & about(r,p) & x != p & withdrawn(p) -> -mayaccess(x,r))
hf:Qwen/Qwen2.5-72B-Instruct [different] all x all p (marketing(x) & contact(r) & withdrawn(p) -> -mayaccess(x,r))
hf:Qwen/Qwen3-32B [different] all x all p (marketing(x) & contact(r) & -consented(p) -> -mayaccess(x,r))
llama3.1:8b    [unreadable] -all x (marketing(x) -> (withdrawn(x) -> -exists r (contact(r) & about(r,x) & withdrawn(x))))
mistral-nemo:12b [stronger] all x (marketing(x) & withdrawn(y) & contact(z) & about(z,y) -> -mayaccess(x,z))
qwen2.5:1.5b   [unreadable] all x (marketing(x) -> -exists y (haslocker(x,y) & withdrawn(y)))
qwen2.5:14b    [different] all x all r (marketing(x) & contact(r) & pseudonymised(r) & withdrawn(p) & about(r,p) -> -(mayaccess(x,r)))
ministral-3:3b [different] all x all y (marketing(x) & withdrawn(y) & contact(r) & about(r,y) -> -mayaccess(x,r))
qwen2.5:3b     [unreadable] all x (marketing(x) -> -exists y ((consented(y) & withdrawn(y) & contact(y) & mayaccess(y,x)) & x=y)
mistral:7b     [unreadable] all x (-marketing(x) | -(mayaccess(x, contact(r)) & exists r (about(r,x) & -consented(x))))
qwen2.5:7b     [different] all x all y (-marketing(x) | (-withdrawn(y) | mayaccess(x,y))) & (contact(y) -> mayaccess(x,y))
```

**R9** A researcher may access a research file about another person only if the file is pseudonymised or that person has given explicit consent.

```
reference      all x all r all p (researcher(x) & research(r) & about(r,p) & x != p & mayaccess(x,r) -> pseudonymised(r) | explicitconsent(p))
hf:Qwen/Qwen2.5-72B-Instruct [unreadable] all x all r all p (researcher(x) & research(r) & about(r,p) -> (pseudonymised(r) | explicitconsent(p)) -> mayaccess(x,r))
hf:Qwen/Qwen3-32B [different] all x all r (researcher(x) & research(r) & about(r,p) -> (mayaccess(x,r) -> (pseudonymised(r) | explicitconsent(p))))
llama3.1:8b    [different] all x all r (researcher(x) & research(r) & about(r,x) -> (pseudonymised(r) | explicitconsent(x)))
mistral-nemo:12b [unreadable] all x r (researcher(x) & research(r) & about(r,y) & y!=x -> (pseudonymised(r) | explicitconsent(y)))
qwen2.5:1.5b   [different] all x all r (researcher(x) & research(r) & about(r,y) & pseudonymised(r) | exists p (under16(p) & consent(p,x) & research(r) & about(r,p) & explicitconsent(p) -> mayaccess(x,r)))
qwen2.5:14b    [different] all x all r (researcher(x) & research(r) & pseudonymised(r) | (exists p (about(r,p) & explicitconsent(p))) -> mayaccess(x,r))
ministral-3:3b [different] all x all r (researcher(x) & research(r) & exists p (about(r,p) & (pseudonymised(r) | explicitconsent(p))))
qwen2.5:3b     [different] exists p (researcher(x) & about(r,p) & research(r) & -(pseudonymised(r) | explicitconsent(p)) -> mayaccess(x,r))
mistral:7b     [unreadable] all x all r (researcher(x) & researchfile(r) & !pseudonymised(r) -> -mayaccess(x,r)) & all y (explicitconsent(y) -> (mayaccess(x,r) -> researchfile(r) & about(r,y)))
qwen2.5:7b     [stronger] all x all r (researcher(x) -> (research(r) & about(r,y) -> (pseudonymised(r) | explicitconsent(y))))
```

**R10** A researcher whose project has ethics approval may access any pseudonymised research file.

```
reference      all x all r (researcher(x) & approved(x) & research(r) & pseudonymised(r) -> mayaccess(x,r))
hf:Qwen/Qwen2.5-72B-Instruct [equivalent] all x all r (researcher(x) & approved(x) & research(r) & pseudonymised(r) -> mayaccess(x,r))
hf:Qwen/Qwen3-32B [equivalent] all x all r (researcher(x) & approved(x) & research(r) & pseudonymised(r) -> mayaccess(x,r))
llama3.1:8b    [equivalent] all x (researcher(x) & approved(x) -> all r (research(r) & pseudonymised(r) -> mayaccess(x,r)))
mistral-nemo:12b [different] all x (researcher(x) & approved(x) & pseudonymised(r) -> mayaccess(x,r))
qwen2.5:1.5b   [unreadable] all x (researcher(x) -> (approved(x) -> (mayaccess(x, pseudonymised(r)))))
qwen2.5:14b    [equivalent] all x (researcher(x) & approved(x) -> all r (research(r) & pseudonymised(r) -> mayaccess(x,r)))
ministral-3:3b [weaker] all x (researcher(x) & approved(x) -> exists r (pseudonymised(r) & research(r) -> mayaccess(x,r)))
qwen2.5:3b     [different] all x (researcher(x) & approved(x) -> exists r (pseudonymised(r) & research(r) & mayaccess(x,r)))
mistral:7b     [different] all x (researcher(x) & approved(x) -> all r (mayaccess(x,r) -> (research(r) & pseudonymised(r))))
qwen2.5:7b     [stronger] all x all r (researcher(x) & approved(x) & pseudonymised(r) -> mayaccess(x,r))
```
