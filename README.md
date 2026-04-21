# Teatrite kulutuste tegelikud kasusaajad

_Beneficial ownership analysis of Estonian public-sector theater expenditure, 2021–2025_

## What this project does

Estonian public-sector theaters make payments to private companies every day — for services, freelance contracts, productions, and logistics. This project joins three public data sources to identify which of those payments go to companies whose beneficial owners are themselves theater-sector workers, and in some cases employees of the paying institution.

The goal is a defensible picture of where public theater money ends up. The work is ongoing; this repository contains the pipeline, not the findings.

## Data sources

| Source | Provider | Contents |
|---|---|---|
| State payments register (Saldo-andmik 3.5.0) | Estonian Ministry of Finance | Public-sector expenditure, filtered here to payments from theaters (tegevusala 08234) to private limited companies |
| Business registry beneficial-ownership data | Estonian Business Register | Ultimate beneficial owners of every Estonian company |
| Theater-sector employment records | statistika.teater.ee | Scraped list of workers, their theaters, and their roles |

Raw data is not included in this repository. The pipeline is reproducible from the public sources.

## Pipeline

1. Filter payments register to theater-to-private-company transactions, 2021–2025.
2. Join to beneficial-ownership registry on company registration code.
3. Match beneficial-owner names against the scraped theater-worker list.
4. Classify each payment as *own employee*, *sector employee*, or *unmatched* based on whether the beneficial owner works at the paying theater, a different theater, or isn't in the sector at all.
5. Export a random sample for manual verification.

See `kasusaajad_notebook.ipynb` for the full pipeline.

## Scope

- 8.7M rows in the raw payments register
- 46,955 matching transactions (2021–2025)
- 17 paying theaters, ~4,000 receiving companies
- 798,341 beneficial-owner records covering 298,007 companies
- 7,747 theater workers across 422 theaters
- 98% match rate from payments register to business registry

## Methodological notes

During development I identified and corrected ten methodological issues with the pipeline — including a merge that double-counted transactions when companies had multiple beneficial owners, a classification rule that treated empty name fields as matches against any payer, and a time filter that initially kept only currently-active beneficiaries rather than everyone active during the analysis period.

## Known limitations

The scraped theater-worker list has no per-year filter: it contains everyone currently in the source, not everyone active in 2021–2025. This biases matching toward false positives rather than false negatives, so reported totals should be read as upper bounds. Adding per-year filtering is the next planned improvement.

## How to run

Place the two raw data files in a `./data/` folder at the project root:

- `data/saldo.csv` — download from the [Ministry of Finance Saldo-andmik portal](https://www.rahandusministeerium.ee/), filtered to tegevusala 08234 if available, or filtered in the notebook
- `data/kasusaajad.json` — download the beneficial-ownership export from the [Estonian Business Register open data](https://avaandmed.ariregister.rik.ee/)

Then:

```bash
pip install -r requirements.txt
python scraper.py             # populates data/tootajad_kraabitud.csv
jupyter notebook kasusaajad_notebook.ipynb
```

The scraper makes ~80 requests to statistika.teater.ee with a 1-second delay between pages.

## Context

Built as the second of two data projects during an apprenticeship at the Estonian Ministry of Culture, January–May 2026.
