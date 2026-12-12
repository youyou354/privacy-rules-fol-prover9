# Annotation guide

Copy `sheet.csv`, add your name to the file name, and fill it **alone**, without opening
`scenarios.json` or the results.

For each scenario choose one label:

- **ALLOWED**: the policy and what the scenario states imply that the access is permitted.
- **DENIED**: they imply that the access is forbidden.
- **UNDETERMINED**: they imply neither.

Use only the rules below and what the scenario says, not what you think the law says.
Write the rules you used, and anything that seemed ambiguous.

## Policy

- **R1** Every person may access any record about themselves.
- **R2** A doctor may access the health record of a person they treat.
- **R3** When a person is in a medical emergency, any doctor may access that person's health record.
- **R4** A parent may access the health record of their child if the child is under 16.
- **R5** No one may access a person's health record, except: that person; a doctor, if the doctor treats that person or that person is in a medical emergency; or a parent of that person, if that person is under 16.
- **R6** A marketing employee may access a person's contact details if that person has consented to marketing and has not withdrawn that consent.
- **R7** A marketing employee may access another person's contact details only if that person has consented to marketing.
- **R8** No marketing employee may access the contact details of another person who has withdrawn their consent.
- **R9** A researcher may access a research file about another person only if the file is pseudonymised or that person has given explicit consent.
- **R10** A researcher whose project has ethics approval may access any pseudonymised research file.
