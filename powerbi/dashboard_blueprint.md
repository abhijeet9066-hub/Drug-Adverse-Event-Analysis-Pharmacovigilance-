# Power BI Dashboard Blueprint

## Page 1 — Executive Pharmacovigilance Overview

Cards:
- background adverse-event reports in snapshot
- watchlist drugs represented
- screened drug–reaction pairs
- educational screening flags
- distinct reaction terms

Mandatory visible note:

> Spontaneous adverse-event reports do not establish causality or incidence. Screening metrics are for prioritization only.

## Page 2 — Drug–Reaction Screening Matrix

Matrix:
- rows: drug_term
- columns: reaction_term
- values: pair_count / ROR / PRR

Filters:
- minimum pair count
- screening flag
- drug

## Page 3 — ROR / PRR Exploration

Scatter:
- x = PRR
- y = ROR
- size = pair_count
- color/category = drug_term

Reference filters:
- pair_count >= 5
- ROR lower CI > 1

## Page 4 — Drug Profile

For selected drug:
- report total
- top reaction pairs by count
- top ROR pairs
- top PRR pairs
- confidence-interval table

## Page 5 — Methodology & Limitations

Display:
- fixed reporting window
- extraction timestamp
- openFDA source
- 2×2 table definition
- ROR formula
- PRR formula
- screening heuristic
- FDA interpretation limitations
