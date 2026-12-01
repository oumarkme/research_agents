---
name: office-files
description: 'Use when creating or editing a Word (.docx), Excel (.xlsx), or PowerPoint (.pptx) file: official document skills if available, else Python. Not for slide deck content and design (slides).'
---

# Office files

| File | Official skill, if listed | Otherwise |
|---|---|---|
| `.docx` | `docx` | `python-docx` |
| `.xlsx` | `xlsx` | `openpyxl`; `pandas` for bulk data |
| `.pptx` | `pptx` | `python-pptx` |

## Choose the route

* A skill is available when this session's skill list shows that name, under any plugin prefix. Load it and follow it.
* Do not search the file system for skills, or install or copy them. The repository README says how to add them.
* Otherwise write the file with the Python library.
* If a library or tool that either route needs is missing, say so before installing.
* Say in one line which route you took.
* Slide decks: `slides` decides the template, build tool, slide order, citations, and checks.

## Every file

* Save to a new name unless the user asks to overwrite.
* Open the result again and check its content. When layout matters, render it (LibreOffice) and view it; say if it was not viewed.
* In spreadsheets, write gene names, sample IDs, and other identifiers as text, and read them back as strings.
* When reading CSV or TSV, read identifier columns as text (`pandas`: `dtype=str`). Otherwise IDs that look like numbers, such as `00123` or `2310009E13`, are converted.
* Checks for tables and joins: `omics-data-wrangling`.
