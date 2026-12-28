# Prompt log
Documenting the changes made to the prompt and how it changes the total score.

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
