[![CI](https://img.shields.io/github/actions/workflow/status/scranton/contactkit/ci.yml?branch=main)](https://github.com/scranton/contactkit/actions)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

# ContactKit

One-time, deterministic pipeline to consolidate **Mac vCard 3.0**, **Gmail CSV**, and **LinkedIn CSV** into a clean Parquet dataset.  
You’re here: ingest ✅ and normalize ✅ are running locally in DataSpell.

## Environment

- MacBook Pro (Apple Silicon, arm64), macOS Sonoma+
- Shell: zsh 5.9
- Homebrew installed at `/opt/homebrew`
- DataSpell (latest) with GitHub Copilot Pro
- Python in a project-local venv (`.venv`) created via `uv`

### Core CLI (via Homebrew)
```
brew install uv duckdb jq ripgrep git direnv
```

### Python setup
```
uv venv && source .venv/bin/activate
uv pip install -r requirements.in
uv pip freeze > requirements.lock
```

> If you use **direnv**, create `.envrc` at project root:
> ```sh
> source .venv/bin/activate
> export PYTHONPATH="$PWD/src:$PYTHONPATH"
> ```
> then run `direnv allow`.

## Project Structure

```
contactkit/
├─ src/contactkit/
│  ├─ __init__.py
│  ├─ constants.py
│  └─ normalize.py
├─ scripts/
│  ├─ 01_ingest.py
│  └─ 02_normalize.py
├─ data/                 # local-only (never commit)
│  ├─ raw/               # mac.vcf, gmail.csv, linkedin.csv
│  └─ interim/           # 01_ingested.parquet, 02_normalized.parquet
├─ notebooks/
├─ docs/
│  └─ _generated/
├─ .venv/
├─ requirements.in
├─ requirements.lock
├─ .gitignore
└─ README.md
```

## Running the pipeline

1) **Place raw exports (local only)**
```
data/raw/mac.vcf
data/raw/gmail.csv
data/raw/linkedin.csv
```

2) **Ingest**
```
python scripts/01_ingest.py
# → data/interim/01_ingested.parquet
```

3) **Normalize**
```
python scripts/02_normalize.py
# → data/interim/02_normalized.parquet
```

## Quick sanity checks

```python
import polars as pl
df1 = pl.read_parquet("data/interim/01_ingested.parquet")
df2 = pl.read_parquet("data/interim/02_normalized.parquet")
print(df1["source_name"].value_counts())
print(df2.select([
    pl.len().alias("rows"),
    pl.col("name_given").null_count().alias("null_given"),
    pl.col("email_domain").null_count().alias("null_email_domain"),
    pl.col("phone_e164").null_count().alias("null_phone_e164"),
]))
```

## Data privacy

- Public repo contains **only** code/docs/synthetic examples.
- All **real data** stays under `data/` locally and is **git-ignored**.

## Next steps

- Add `schemas.py` (Pydantic) to validate normalized rows.
- Implement `03_dedupe.py` (deterministic keys + lineage).
- Add QA tripwires & a small report in `qa/`.
