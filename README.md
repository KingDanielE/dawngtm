# DawnGTM

Python utilities for enriching CSV records, researching publicly listed organization email formats, and adding Hebrew name transliterations.

## Requirements

Python 3.10 or newer. The scripts use the Python standard library.

## Scripts

| Script | Purpose |
| --- | --- |
| `codex-workspace/find_public_email_examples.py` | Research public organization email examples and produce a local CSV. |
| `codex-workspace/apply_web_email_formats.py` | Apply organization email format rules to local input records. |
| `codex-workspace/create_final_enriched_csv.py` | Combine enrichment results and generate summary counts. |
| `codex-workspace/add_hebrew_name_columns.py` | Add Hebrew name columns using transliteration rules and name mappings. |

## Local inputs

Input contact lists, email research results, and generated CSVs are intentionally excluded from this public repository. The scripts expect local CSVs in `codex-workspace`; each script declares its input and output filenames near the top of the file. Review those filenames and the expected column names before running a script with your own data.

Run a script from the repository root, for example:

```sh
python codex-workspace/add_hebrew_name_columns.py
```

The public email research script makes network requests when run. The other scripts process local files. Treat inferred email addresses and transliterations as estimates requiring review.

## Keeping data private

CSV files, spreadsheets, local environment files, and credentials are ignored by Git. Keep personal contact data and provider credentials outside commits.
