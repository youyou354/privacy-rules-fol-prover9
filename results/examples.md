# Worked examples for the report

All formulas are copied from `results/<model>/results.json`. Temperature 0, seed 1.

## 1. One rule turns a prohibition into a permission (qwen2.5:7b, R8)

Rule: No marketing employee may access the contact details of another person who has withdrawn their consent.

hand-written: `all x all r all p (marketing(x) & contact(r) & about(r,p) & x != p & withdrawn(p) -> -mayaccess(x,r))`
qwen2.5:7b:   `all x all y (-marketing(x) | (-withdrawn(y) | mayaccess(x,y))) & (contact(y) -> mayaccess(x,y))`  (Prover9: different)

The second conjunct says `contact(y) -> mayaccess(x,y)`: anyone may access any contact record. The
model also uses `y` for both the record and the person. With this rule and the **hand-written facts**,
the decision is wrong on S09 (never consented), S10 (consent withdrawn), S19 (withdrawn) and S20 (no rule
applies): `['S09', 'S10', 'S19', 'S20']` come out ALLOWED. With the hand-written rules and the model's own facts the same
scenarios are never ALLOWED. The facts were fine; the one rule was the problem.

## 2. A fact the text does not give (ministral-3:3b, S16)

Scenario: Karim has consented to marketing. Nothing is known about whether he later withdrew that consent. Lea, a marketing employee, wants Karim's contact details (rec16).
Gold: UNDETERMINED (nothing says whether the consent was withdrawn).

facts written by the model: `['about(rec16,karim)', 'contact(rec16)', 'marketing(lea)', 'consented(karim)', '-student(karim)', '-student(lea)', '-under16(karim)', '-withdrawn(karim)']`

`-withdrawn(karim)` is not in the text. The model filled the gap as if the world were closed. With the
hand-written rules, R6 now fires and Prover9 answers **ALLOWED**. The proof is valid; the premise was invented.

## 3. Invented record type and swapped arguments (ministral-3:3b, S17)

Scenario: Marc is a researcher and his project has ethics approval. He asks for Nadia's health record (rec17). Marc is not a doctor and is not Nadia's parent.
Gold: DENIED.

facts written by the model: `['about(rec17,nadia)', 'health(rec17)', 'research(rec17)', 'pseudonymised(rec17)', 'researcher(marc)', 'approved(marc)', '-doctor(marc)', '-parent(nadia,marc)']`
hand-written facts:         `['researcher(marc)', 'approved(marc)', '-doctor(marc)', '-parent(marc,nadia)', 'health(rec17)', 'about(rec17,nadia)']`

`research(rec17)` and `pseudonymised(rec17)` are invented, so R10 (approved researcher, pseudonymised
research file) applies to a health record. `-parent(nadia,marc)` has the arguments swapped, so the
denial of R5 can no longer be proved. Result with the hand-written rules: **ALLOWED**.

## 4. A free variable read as a constant (ministral-3:3b, R4)

hand-written: `all x all r all p (parent(x,p) & under16(p) & health(r) & about(r,p) -> mayaccess(x,r))`
ministral:    `all x all r (parent(x,p) & under16(p) & about(r,p) & health(r) -> mayaccess(x,r))`  (Prover9: weaker)

`p` is not introduced by a quantifier. Prover9 reads names starting with `u` to `z` as variables and
any other unquantified name as a constant, so the rule only speaks about one individual called `p`.
The formula is well formed, so nothing is reported. This is the free-variable error of Lecture 2.

## 5. 'Only if' read as 'if' (direct answers, S14)

Scenario: Emma is a researcher and her project has ethics approval. She asks for a research file about Farid (rec14). The file is not pseudonymised, but Farid has given explicit consent.
Gold: UNDETERMINED. R9 only forbids access in some cases; R10 only grants it for pseudonymised files.
Neither applies. Direct answers: qwen 1.5B **ALLOWED**, ministral 3B **ALLOWED**, qwen 7B **ALLOWED**.
With the hand-written rules and facts Prover9 answers UNDETERMINED.

## 6. The exception is missed (direct answers, S11)

Scenario: Sara is a marketing employee. She has never consented to marketing. She wants to check her own contact details (rec11).
Gold: ALLOWED (R1: a person may access their own data; R7 is about *another* person's data).
Direct answers: qwen 1.5B **DENIED**, ministral 3B **DENIED**, qwen 7B **DENIED**.
With the hand-written rules and facts Prover9 answers ALLOWED.

## 7. Opposite facts (ministral-3:3b, S07)

Scenario: Lea is a marketing employee. To target an advert, she wants to access Marc's health record (rec07). Lea is not a doctor and is not Marc's parent.

facts written by the model: `['about(rec07,marc)', 'health(rec07)', 'contact(rec07)', '-research(rec07)', '-pseudonymised(rec07)', 'doctor(lea)', '-marketing(lea)', '-parent(lea,marc)', '-emergency(marc)', '-under16(marc)']`

The text says Lea is a marketing employee and not a doctor. The model wrote `doctor(lea)` and
`-marketing(lea)`, and also `contact(rec07)` for a health record. Full pipeline: INCONSISTENT.
