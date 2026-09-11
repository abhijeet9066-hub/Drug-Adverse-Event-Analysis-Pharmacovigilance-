# FDA Adverse Event Signal Screening — Pharmacovigilance Analytics

A reproducible pharmacovigilance portfolio project using the **FDA openFDA Drug Adverse Event API** to build a dated snapshot and calculate descriptive disproportionality screening metrics.

> **Safety / interpretation warning:** An adverse-event report does not prove that a drug caused an event. Spontaneous-report counts cannot be used to estimate incidence, and disproportionality metrics are screening tools—not diagnoses, causal estimates, or regulatory conclusions.

## Why This Project Was Rebuilt

The previous repository was a generic ML skeleton. It claimed FAERS/openFDA signal detection and ROC-AUC, but it contained no adverse-event dataset and its model script could fabricate a demo target from an arbitrary numeric column.

This rebuild removes that artificial classification workflow and replaces it with a transparent pharmacovigilance pipeline based on real FDA public adverse-event data.

## Data Source

Official endpoint:

```text
https://api.fda.gov/drug/event.json
```

Official documentation:

```text
https://open.fda.gov/apis/drug/event/
```

The extraction script uses a **fixed historical reporting window**:

```text
2024-01-01 through 2024-12-31
```

The extraction date, API metadata, query window, watchlist and query configuration are written to:

```text
data/snapshot/extraction_metadata.json
```

Because FDA adverse-event data are dynamic and can be revised, the committed outputs represent the snapshot available at the time this project was run.

## Watchlist

The default portfolio watchlist is configurable in:

```text
config/config.json
```

Default generic-name terms:

- SEMAGLUTIDE
- METFORMIN HYDROCHLORIDE
- ATORVASTATIN CALCIUM
- APIXABAN
- AMOXICILLIN

These drugs are included only to demonstrate a reusable analytical workflow. Inclusion in the watchlist is **not** a safety claim.

## What the API Extraction Does

The extractor performs a small number of aggregate FDA API calls rather than downloading patient-level reports:

1. obtains the total number of adverse-event reports in the fixed window;
2. obtains the most common reaction terms in that window;
3. obtains the report total for each watchlist drug term;
4. obtains the top reported reaction terms within each drug subset;
5. resolves background reaction totals when needed;
6. saves a dated aggregate snapshot for downstream analysis.

No API key is required for this small portfolio workload, although `OPENFDA_API_KEY` is supported if set as an environment variable.

## Disproportionality Screening

For each drug–reaction pair, the project constructs a 2×2 table:

| | Reaction present | Reaction absent |
|---|---:|---:|
| Drug present | a | b |
| Drug absent | c | d |

and calculates:

### Reporting Odds Ratio (ROR)

```text
ROR = (a × d) / (b × c)
```

### 95% confidence interval for ROR

```text
SE(log ROR) = sqrt(1/a + 1/b + 1/c + 1/d)
```

### Proportional Reporting Ratio (PRR)

```text
PRR = [a / (a+b)] / [c / (c+d)]
```

### Portfolio screening flag

The project uses a deliberately transparent educational heuristic:

```text
pair reports >= 5
AND PRR >= 2
AND lower 95% ROR confidence limit > 1
```

This flag means **“review this pair more closely in the portfolio analysis.”** It does not mean the pair is a validated safety signal.

## Pipeline

```text
openFDA Drug Adverse Event API
        ↓
src/01_extract_openfda.py
        ↓
data/snapshot/
        ↓
src/02_signal_screening.py
        ↓
data/processed/faers_signal_screening.csv
        ↓
src/03_build_sqlite.py
        ↓
data/processed/pharmacovigilance.sqlite
        ↓
src/04_export_powerbi.py
        ↓
data/powerbi/
```

## Repository Structure

```text
.
├── .github/workflows/ci.yml
├── config/config.json
├── data/
│   ├── source_manifest.csv
│   ├── snapshot/
│   ├── processed/
│   └── powerbi/
├── docs/
│   ├── data_provenance.md
│   ├── methodology.md
│   ├── data_dictionary.md
│   └── limitations.md
├── powerbi/
│   ├── dashboard_blueprint.md
│   └── measures.dax
├── sql/
│   └── analysis_queries.sql
├── src/
│   ├── 01_extract_openfda.py
│   ├── 02_signal_screening.py
│   ├── 03_build_sqlite.py
│   ├── 04_export_powerbi.py
│   └── validate_repo.py
├── requirements.txt
└── README.md
```

## Run

```bash
python src/01_extract_openfda.py
python src/02_signal_screening.py
python src/03_build_sqlite.py
python src/04_export_powerbi.py
python src/validate_repo.py
```

## Key Output

`data/processed/faers_signal_screening.csv` contains:

- generic drug term
- reaction term
- pair report count
- drug report total
- reaction report total
- background report total
- contingency-table cells a/b/c/d
- ROR
- ROR 95% lower and upper confidence limits
- PRR
- portfolio screening flag

## SQL

The SQLite warehouse supports queries such as:

- highest ROR pairs subject to a minimum report count
- highest PRR pairs
- flagged pairs by drug
- reaction coverage by drug
- drug report totals
- screening pairs with the strongest lower ROR confidence bound

## Power BI

The repository contains a Power BI blueprint and DAX measure definitions rather than pretending a `.pbix` was built when no such binary artifact existed.

Recommended pages:

1. Executive Pharmacovigilance Overview
2. Drug–Reaction Screening Matrix
3. ROR / PRR Signal Exploration
4. Drug-Level Reaction Profile
5. Methodology & Limitations

## Interview Summary

> I replaced a generic classification template with a real pharmacovigilance workflow. I query the FDA openFDA adverse-event endpoint for a fixed 2024 reporting window, save extraction metadata so the snapshot is auditable, build drug–reaction 2×2 tables, calculate ROR, 95% ROR confidence intervals and PRR, load the results into SQLite, export Power BI-ready tables, and clearly separate statistical screening from causal safety conclusions.

## Skills Demonstrated

- FDA/openFDA API integration
- pharmacovigilance analytics
- adverse-event data interpretation
- disproportionality analysis
- ROR / PRR
- confidence intervals
- Python ETL
- SQLite
- SQL
- Power BI data modeling
- data provenance
- reproducible analytical snapshots
- GitHub Actions CI

## Critical Limitations

FDA warns that adverse-event reports can be duplicate or incomplete, reports do not establish that the product caused the event, information may not be verified, and spontaneous-report data cannot establish event incidence.

This project must therefore **not** be used to make treatment decisions or to rank drugs by “safety.”

See `docs/limitations.md`.

## Author

**Abhijeet Vasantrao Patil**  
GitHub: https://github.com/abhijeet9066-hub
