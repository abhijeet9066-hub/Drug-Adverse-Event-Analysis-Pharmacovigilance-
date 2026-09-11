# Data Dictionary

## Snapshot tables

### `drug_reaction_counts.csv`

| Field | Meaning |
|---|---|
| drug_term | Generic-name watchlist term used in the API query |
| reaction_term | MedDRA preferred reaction term returned by openFDA |
| pair_count | Number of reports matching drug + reaction in the fixed window |
| drug_total | Number of reports matching the drug term in the fixed window |
| reaction_total | Number of reports matching the reaction term in the full fixed-window background |
| background_total | Total number of reports in the fixed reporting window |

### `global_reaction_counts.csv`

| Field | Meaning |
|---|---|
| reaction_term | MedDRA preferred term |
| count | Number of matching reports in the fixed window |

## Processed screening table

### `faers_signal_screening.csv`

| Field | Meaning |
|---|---|
| drug_term | Watchlist drug generic-name term |
| reaction_term | Reaction preferred term |
| pair_count | Cell `a` |
| drug_total | `a+b` |
| reaction_total | `a+c` |
| background_total | `N` |
| a | Drug present + reaction present |
| b | Drug present + reaction absent |
| c | Drug absent + reaction present |
| d | Drug absent + reaction absent |
| ror | Reporting Odds Ratio |
| ror_ci_lower | Lower 95% confidence bound |
| ror_ci_upper | Upper 95% confidence bound |
| prr | Proportional Reporting Ratio |
| screening_flag | Educational prioritization flag |
