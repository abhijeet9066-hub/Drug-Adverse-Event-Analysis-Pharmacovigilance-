# Methodology

## 1. Define a fixed reporting window

The analysis uses reports whose `receivedate` falls between 2024-01-01 and 2024-12-31.

## 2. Define a configurable drug watchlist

The default generic-name watchlist is stored in `config/config.json`.

It is a portfolio configuration, not a clinical priority list.

## 3. Obtain aggregate report counts

For each drug:

- `N` = all adverse-event reports in the reporting window
- `drug_total` = reports matching the selected drug generic-name term
- `pair_count` = reports containing both the drug term and a reaction term
- `reaction_total` = reports containing that reaction term across the full reporting window

## 4. Construct a 2×2 table

For a drug–reaction pair:

- `a = pair_count`
- `b = drug_total - a`
- `c = reaction_total - a`
- `d = N - a - b - c`

Pairs producing invalid negative cells are excluded and recorded by the processing logic.

## 5. Reporting Odds Ratio

`ROR = (a*d)/(b*c)`

95% CI:

- `log_ror = ln(ROR)`
- `SE = sqrt(1/a + 1/b + 1/c + 1/d)`
- lower = `exp(log_ror - 1.96*SE)`
- upper = `exp(log_ror + 1.96*SE)`

## 6. Proportional Reporting Ratio

`PRR = [a/(a+b)] / [c/(c+d)]`

## 7. Portfolio screening flag

For educational prioritization only:

- pair reports >= 5
- PRR >= 2
- lower 95% ROR CI > 1

This is not represented as a regulatory validation rule and does not establish causal association.

## 8. Interpretation

A high disproportionality value means the drug–reaction combination is reported relatively more often than the selected background comparison.

It does **not** prove:

- the drug caused the event;
- the event incidence is high;
- the drug is less safe than another drug;
- treatment should be changed.
