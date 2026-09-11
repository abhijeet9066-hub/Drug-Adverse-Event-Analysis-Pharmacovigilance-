-- FDA Adverse Event Signal Screening
-- SQLite table: signal_screening

-- 1. Highest ROR pairs with a minimum support count
SELECT
    drug_term,
    reaction_term,
    pair_count,
    ROUND(ror, 2) AS ror,
    ROUND(ror_ci_lower, 2) AS ror_ci_lower,
    ROUND(ror_ci_upper, 2) AS ror_ci_upper,
    ROUND(prr, 2) AS prr,
    screening_flag
FROM signal_screening
WHERE pair_count >= 5
  AND ror IS NOT NULL
ORDER BY ror DESC
LIMIT 50;

-- 2. Educational screening flags by drug
SELECT
    drug_term,
    COUNT(*) AS flagged_pairs
FROM signal_screening
WHERE screening_flag = 1
GROUP BY drug_term
ORDER BY flagged_pairs DESC, drug_term;

-- 3. Strongest lower confidence bound
SELECT
    drug_term,
    reaction_term,
    pair_count,
    ROUND(ror_ci_lower, 2) AS ror_ci_lower,
    ROUND(ror, 2) AS ror,
    ROUND(prr, 2) AS prr
FROM signal_screening
WHERE pair_count >= 5
  AND ror_ci_lower IS NOT NULL
ORDER BY ror_ci_lower DESC
LIMIT 50;

-- 4. Highest PRR pairs
SELECT
    drug_term,
    reaction_term,
    pair_count,
    ROUND(prr, 2) AS prr,
    ROUND(ror, 2) AS ror
FROM signal_screening
WHERE pair_count >= 5
  AND prr IS NOT NULL
ORDER BY prr DESC
LIMIT 50;

-- 5. Reaction coverage per watchlist drug
SELECT
    drug_term,
    COUNT(*) AS screened_reactions,
    SUM(screening_flag) AS flagged_reactions,
    MAX(drug_total) AS drug_report_total
FROM signal_screening
GROUP BY drug_term
ORDER BY drug_report_total DESC;
