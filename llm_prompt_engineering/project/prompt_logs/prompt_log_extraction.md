# Prompt log, extraction
Documenting the changes made to the prompt for job ad extraction and how it changes the total score.

- Initial prompt:
```
Extract information from the following job ad.
###
Job ad to extraxt information from:
{text}
```
Score: 44

- Add format section. Specify to use None for unspecified string values (to avoid the string value "unspecified" and similar)
```
Extract information from the following job ad.
###
Format:
Use None if a string value is unspecified.
###
Job ad to extraxt information from:
{text}
```
Score: 45

- Specify to use None of type NoneType. The previous prompt resulted in the string "None" being used.
```
Extract information from the following job ad.
###
Format:
Use None if a string value is unspecified. Do not use the string "None", use the None special constant of type NoneType.
###
Job ad to extraxt information from:
{text}
```
Score: 45

- The previous prompt did not cause the model to use None. Instead it used strings like "unknown", "unspecified". Try referring to the format.
```
Extract information from the following job ad.
###
Format:
When the type "str | None" is used, use a string only when a value is specified. Use None otherwise.
###
Job ad to extraxt information from:
{text}
```
Score: 45

The model is not using None. Will try something else for now.

- Trying out adding a definition of must-have:
```
Extract information from the following job ad.
### 
Definitions:
Must-have: Skills mentioned in the job ad as requirements that must be fulfilled to be eligible for the role.
###
Format:
When the type "str | None" is used, use a string only when a value is specified. Use None otherwise.
###
Job ad to extraxt information from:
{text}
```
Score: 51

- Trying out adding a definition of nice-to-have:
```
Extract information from the following job ad.
### 
Definitions:
Must-have: Skills mentioned in the job ad as requirements that must be fulfilled to be eligible for the role.
Nice-to-have: Optional, bonus skills mentioned in the job ad that are not a must-have. Having these skills makes for a stronger candidate, but they are not required for the role.
###
Format:
When the type "str | None" is used, use a string only when a value is specified. Use None otherwise.
###
Job ad to extraxt information from:
{text}
```
Score: 49

- Trying out another description to avoid "unknown" etc.
```
Extract information from the following job ad.
### 
Definitions:
Must-have: Skills mentioned in the job ad as requirements that must be fulfilled to be eligible for the role.
Nice-to-have: Optional, bonus skills mentioned in the job ad that are not a must-have. Having these skills makes for a stronger candidate, but they are not required for the role.
###
Format:
Use None if a string value is unspecified. Do not use the string "None".
###
Job ad to extraxt information from:
{text}
```
Score: 49

- Trying out a new format description for unspecified values. 
```
Extract information from the following job ad.
### 
Definitions:
Must-have: Skills mentioned in the job ad as requirements that must be fulfilled to be eligible for the role.
Nice-to-have: Optional, bonus skills mentioned in the job ad that are not a must-have. Having these skills makes for a stronger candidate, but they are not required for the role.
###
Format:
Use None if a string value is unspecified. 
Do not use string values like "unknown", "unspecified", "none specified".
###
Job ad to extraxt information from:
{text}
```
Score: 50

- Adding an example
```
Extract information from the following job ad.
###
Example job ad:
Python Developer - XYZ Software

As a Python Developer at XYZ Software you will build software as a part of a cross-functional team. 
You will design, build and maintain readable and testable Python services.

For this role we are looking for someone with at least 4 years of experience as a Python developer.

Must have: Python, Git, SQL.
Nice to have: Data pipelines, Rust.

This is a remote job.

Response to example:
title='Python Developer' company='XYZ Software' level='mid' remote='remote' must_have=['Python', 'Git', 'SQL'] nice_to_have=['Data pipelines', 'Rust'] salary=None deadline=None
### 
Definitions:
Must-have: Skills mentioned in the job ad as requirements that must be fulfilled to be eligible for the role.
Nice-to-have: Optional, bonus skills mentioned in the job ad that are not a must-have. Having these skills makes for a stronger candidate, but they are not required for the role.
###
Format:
Use None if a string value is unspecified. 
Do not use string values like "unknown", "unspecified", "none specified".
###
Job ad to extract information from:
{text}
```
Score: 48
This significantly ameliorated the problem with None from earlier, though the model still uses the string "None" sometimes.

## Editing the prompt to decrease inventions
- Inventions before editing the prompt
Total inventions: 2-3

- Inventions after editing the prompt
Total inventions: 0

New prompt:
```
Extract information from the following job ad.
###
Example job ad:
Python Developer - XYZ Software

As a Python Developer at XYZ Software you will build software as a part of a cross-functional team. 
You will design, build and maintain readable and testable Python services.

For this role we are looking for someone with at least 4 years of experience as a Python developer.

Must have: Python, Git, SQL.
Nice to have: Data pipelines, Rust.

This is a remote job.

Response to example:
title='Python Developer' company='XYZ Software' level='mid' remote='remote' must_have=['Python', 'Git', 'SQL'] nice_to_have=['Data pipelines', 'Rust'] salary=None deadline=None
### 
Definitions:
Must-have: Skills mentioned in the job ad as requirements that must be fulfilled to be eligible for the role.
Nice-to-have: Optional, bonus skills mentioned in the job ad that are not a must-have. Having these skills makes for a stronger candidate, but they are not required for the role.
###
Format:
Use None if a string value is unspecified. 
Do not use string values like "unknown", "unspecified", "none specified".

Specify salaries as a number followed by a currency. 
Use the same spacing formatting for the number as it has in the job ad.

For must-have skills, use as few words as possible for each skill.

If the job ad does not specify any must-have or nice-to-have skills, do not add any.
Every extracted skill must be mentioned in the job ad.
###
Job ad to extract information from:
{text}

```

- More detailed format description:
```
Extract information from the following job ad.
###
Example job ad:
Python Developer - XYZ Software

As a Python Developer at XYZ Software you will build software as a part of a cross-functional team. 
You will design, build and maintain readable and testable Python services.

For this role we are looking for someone with at least 4 years of experience as a Python developer.

Must have: Python, Git, SQL.
Nice to have: Data pipelines, Rust.

This is a remote job.

Response to example:
title='Python Developer' company='XYZ Software' level='mid' remote='remote' must_have=['Python', 'Git', 'SQL'] nice_to_have=['Data pipelines', 'Rust'] salary=None deadline=None
### 
Definitions:
Must-have: Skills mentioned in the job ad as requirements that must be fulfilled to be eligible for the role.
Nice-to-have: Optional, bonus skills mentioned in the job ad that are not a must-have. Having these skills makes for a stronger candidate, but they are not required for the role.
###
Format:
Use None if a string value is unspecified. 
Do not use string values like "unknown", "unspecified", "none specified".

Specify salaries as a number followed by a currency. 
The salary number and the currency should have exactly the same formatting as in the job ad.
Example: "3 000 euro" is extracted as "3 000 euro", not as "3,000 EUR".

If a date does not specify a year, do not add a year to it.
Example: "January 15" is extracted as "January 15", not as "January 15 2025".

For must-have skills, use as few words as possible for each skill.

If the job ad does not specify any must-have or nice-to-have skills, do not add any.
Every extracted skill must be mentioned in the job ad.
###
Job ad to extract information from:
{text}
```