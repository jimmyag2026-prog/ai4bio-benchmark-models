# Contributing

Corrections and additions are welcome through pull requests. Every change must be backed by a public source.

## What you can change

| Change | Where |
|---|---|
| Fix a field on a model or benchmark | `data/models/model-<slug>.json`, `data/benchmarks/bench-<NN>-<slug>.json` |
| Add a model or benchmark | a new file in the same folder, copying the field set of an existing record |
| Add or fix a model × benchmark pairing | `data/pairings.json`, and the matching `benchmarks_reported` / `models_reported` entries |
| Organization or funding data | `data/orgs.json` |
| How a model can be obtained | `data/access.json` |

Do not edit `tables/*.csv` by hand. They are generated.

## Steps

1. Fork the repository and create a branch.
2. Edit the JSON under `data/`.
3. Regenerate the tables and run the checks:
   ```
   python3 scripts/build_tables.py
   python3 scripts/validate.py
   ```
4. Commit both `data/` and `tables/`, then open a pull request. The same checks run automatically on the pull request.

## Rules for content

- **Source every claim.** Add the URL to the record's `sources`, and to `evidence_url` for a pairing. Primary sources (paper, official repository, official leaderboard, company announcement) are preferred over news coverage.
- **New pairings must have an `evidence_url`** and one of the `relation` values listed in the README.
- **Keep both languages where the field has `zh` and `en`.** If you can only write one, leave the other as `null` and say so in the pull request.
- **Record corrections.** When you change an existing value, add an entry to the record's `corrections` list with the old value, the new value and the reason.
- **Mark what you could not confirm** in `unverified_fields` rather than guessing.
- **No personal data.** Do not add personal email addresses, phone numbers or private details of individuals.
- **IDs are permanent.** Do not rename an existing `id`; other records and external users reference it.
- New model IDs are `model-<lowercase-slug>`. New benchmark IDs are `bench-<NN>-<slug>` using the next free number.

## Licensing of contributions

By submitting a pull request you confirm that:

1. You have the right to submit the contribution.
2. Your contribution is licensed to the public under CC BY-NC 4.0, the same license as the dataset.
3. You grant Spark Science a perpetual, worldwide, irrevocable, royalty-free right to use, modify and sublicense your contribution under other terms, including commercial licenses.

If you cannot agree to these terms, please open an issue describing the correction instead of a pull request.

## Review

A maintainer reviews each pull request against its sources. Changes without a verifiable source will not be merged.
