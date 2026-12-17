# AI for Bio: benchmarks × models dataset

A structured dataset of AI-for-biology models, the benchmarks they are evaluated on, who builds them, and how to get them. Snapshot date: **2026-12-13**.

AI for Bio 模型与评测基准的结构化数据集：模型、benchmark、模型与 benchmark 的配对关系、开发机构与融资、模型获取方式。数据截至 **2026-12-13**，大部分字段为中英双语。

| What | Count |
|---|---:|
| Models | 194 |
| Benchmarks | 67 (60 active, 7 with no substantive update since 2025) |
| Benchmark protocols (track / version / split level) | 113 |
| Model × benchmark pairings | 313 (253 established, 60 disputed or comparison-only) |
| Organizations | 243 |
| Funding rounds | 237 |
| Access links (weights, code, hosted, API) | 1,049 |

The same data is browsable at <https://sparkscience.xyz/bio/benchmark/>. The `site_path` column is a path on that site.

**License:** CC BY-NC 4.0 for non-commercial use. Commercial use requires a separate written license; see [COMMERCIAL.md](COMMERCIAL.md).

非商业使用遵循 CC BY-NC 4.0；任何商业使用须事先取得书面授权，见 [COMMERCIAL.md](COMMERCIAL.md)。欢迎通过 PR 修正和补充，规则见 [CONTRIBUTING.md](CONTRIBUTING.md)。

## Use it directly

Pin a release tag so the data you reference does not change under you:

```python
import pandas as pd
base = "https://raw.githubusercontent.com/jimmyag2026-prog/ai4bio-benchmark-models/v2026.12.13/tables/"
models = pd.read_csv(base + "models.csv")
pairings = pd.read_csv(base + "pairings.csv")
```

Replace the tag with `main` to follow the latest merged data. A single record is at `…/<tag>/data/models/model-alphafold3.json`. Releases are listed in [CHANGELOG.md](CHANGELOG.md); cite the dataset using [CITATION.cff](CITATION.cff).

## Layout

```
data/                     source of truth (JSON, bilingual zh/en)
  models/model-*.json       one record per model (194)
  benchmarks/bench-*.json   one record per benchmark (67)
  pairings.json             model × benchmark relations with evidence URLs
  classification.json       benchmark → protocols, judge type, task type, five-dimension review
  orgs.json                 organizations, funding rounds, model → org mapping
  access.json               how each model can be obtained (weights / code / API / hosted)
  stale_models.json         models with no substantive update in 2026
tables/                   flat CSVs generated from data/ (for spreadsheets and pandas)
scripts/build_tables.py   regenerates tables/ from data/
scripts/validate.py       checks IDs, cross-references and that tables/ is current (also runs on every PR)
```

## Tables

| File | One row per | Key columns |
|---|---|---|
| `models.csv` | model | `model_id`, name, domain, org, status, release dates, licenses, access type, training-data sources |
| `benchmarks.csv` | benchmark | `benchmark_id`, name, domain, work/task class, publisher, status, ranking metric |
| `protocols.csv` | benchmark protocol | `benchmark_id`, `protocol_id`, judge type, isolation, five-dimension grades |
| `protocol_users.csv` | model reported on a protocol | `benchmark_id`, `protocol_id`, `model_name`, grade, source |
| `pairings.csv` | model × benchmark | `model_id`, `benchmark_id`, `relation`, `source_type`, `confidence`, `evidence_url` |
| `orgs.csv` | organization | `org_id`, name, kind, HQ, founded, total raised, valuation, investors |
| `funding_rounds.csv` | funding round | `org_id`, round, date, amount, lead investors, source |
| `model_orgs.csv` | model × organization | `model_id`, `org_id` |
| `model_access_links.csv` | access link | `model_id`, `access_type`, `gating`, link kind, URL |

Join keys: `model_id` (`model-…`), `benchmark_id` (`bench-NN-…`), `org_id`.

The CSVs carry the main fields only. Long-form fields (what the model does, training data detail, wet-lab validation, caveats, sources, corrections) are in the JSON records.

## Key vocabularies

**Pairing `relation`**

| Value | Meaning |
|---|---|
| `official-participation` | The model has an entry on the benchmark's official board or round |
| `self-reported-official-protocol` | Developers report results under the official protocol |
| `self-reported-modified-protocol` | Developers report results under a modified protocol |
| `third-party-evaluation` | A third party evaluated the model on the benchmark |
| `retrospective-dataset-use` | The benchmark's data was reused after the fact |
| `disputed-or-unconfirmed` | Not counted as established |
| `cited-as-comparison-only` | Not counted as established |

**Protocol `judge`** (who decides the answer; set per protocol in `protocols.csv`)

| Value | Meaning |
|---|---|
| `fixed-reference` | Existing reference answers |
| `computed-oracle` | Scored by a computed function |
| `blind-round` | Blind round: answers released after submission |
| `prospective-wetlab` | New experiments on submitted designs |

**Benchmark `work`** (what the model does): `understand`, `predict`, `propose`, `analyze`, `decide`. `task` gives the finer task code (T1–T15); the definitions are in `data/classification.json`.

**Benchmark `legacy_type`** (older single-letter scheme, kept for reference; `judge` and `work` replace it)

| Code | Meaning |
|---|---|
| A | Periodic blind challenge with new targets and new ground truth each round |
| B | Static dataset suite |
| C | Infrastructure: checker, splitting tool or evaluation protocol |
| D | Computed oracle: ground truth comes from a scoring function or refolding |
| E | Task environment for agents and LLMs |

**Model `status`**: `active`, `maintained`, `superseded`, `product-only`, `archived`.

**Model `access_type`**: `open-weights`, `gated-weights`, `code-only`, `api-only`, `web-server-only`, `partner-only`, `mixed`, `not-available`.

## Text conventions

Long-form text fields link to other records inline as `[[m:model-id|Label]]` (model) and `[[b:bench-id|Label]]` (benchmark).

## Caveats

- Each release is a point-in-time snapshot. Licenses, funding figures and leaderboard positions change.
- Each record lists its own `unverified_fields`, `corrections` and `sources`. Check them before relying on a specific value.
- Funding totals and valuations come from public reports; `verification` and `total_raised_basis` say how each figure was derived.
- License fields for the listed models summarize their terms as read on the snapshot date. They are not legal advice; read the original terms before use.
- English names are missing for some protocols (87 of 113 have one).
- 25 pairings do not have an `evidence_url` yet.

## Contributing and updates

Corrections and additions go through pull requests: edit the JSON under `data/`, run `python3 scripts/build_tables.py` and `python3 scripts/validate.py`, and open a PR. Details and the licensing terms for contributions are in [CONTRIBUTING.md](CONTRIBUTING.md). To report a problem without editing files, open an issue.

Merged changes land on `main`. Tagged releases (`vYYYY.MM.DD`) are cut from `main` and are the stable references. The scripts need only the Python standard library.
