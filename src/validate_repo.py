from pathlib import Path
import csv
import json
import sqlite3

ROOT = Path(__file__).resolve().parents[1]

required = [
    ROOT / "README.md",
    ROOT / "config" / "config.json",
    ROOT / "data" / "source_manifest.csv",
    ROOT / "data" / "snapshot" / "extraction_metadata.json",
    ROOT / "data" / "snapshot" / "drug_reaction_counts.csv",
    ROOT / "data" / "snapshot" / "drug_totals.csv",
    ROOT / "data" / "snapshot" / "global_reaction_counts.csv",
    ROOT / "data" / "processed" / "faers_signal_screening.csv",
    ROOT / "data" / "processed" / "pharmacovigilance.sqlite",
    ROOT / "data" / "powerbi" / "faers_signal_screening.csv",
    ROOT / "docs" / "data_provenance.md",
    ROOT / "docs" / "methodology.md",
    ROOT / "docs" / "data_dictionary.md",
    ROOT / "docs" / "limitations.md",
    ROOT / "sql" / "analysis_queries.sql",
    ROOT / "powerbi" / "dashboard_blueprint.md",
    ROOT / "powerbi" / "measures.dax",
    ROOT / ".github" / "workflows" / "ci.yml",
]

missing = [str(p.relative_to(ROOT)) for p in required if not p.exists()]
if missing:
    raise SystemExit("Missing required files: " + ", ".join(missing))

if (ROOT / "src" / "03_train_model.py").exists():
    raise SystemExit("Legacy fabricated-target ML script still exists.")

if (ROOT / "config" / "config.yaml").exists():
    raise SystemExit("Legacy placeholder config.yaml still exists.")

metadata = json.loads(
    (ROOT / "data" / "snapshot" / "extraction_metadata.json").read_text(encoding="utf-8")
)
if metadata.get("receivedate_start") != "20240101":
    raise SystemExit("Unexpected snapshot start date.")
if metadata.get("receivedate_end") != "20241231":
    raise SystemExit("Unexpected snapshot end date.")
if int(metadata.get("background_report_total", 0)) <= 0:
    raise SystemExit("Background report total is not positive.")

with (ROOT / "data" / "processed" / "faers_signal_screening.csv").open(
    "r", encoding="utf-8", newline=""
) as f:
    rows = list(csv.DictReader(f))

if not rows:
    raise SystemExit("Signal screening table is empty.")

required_cols = {
    "drug_term", "reaction_term", "pair_count", "drug_total",
    "reaction_total", "background_total", "a", "b", "c", "d",
    "ror", "ror_ci_lower", "ror_ci_upper", "prr", "screening_flag",
}
if not required_cols.issubset(rows[0].keys()):
    raise SystemExit("Signal screening table is missing required columns.")

drugs = {r["drug_term"] for r in rows}
if len(drugs) < 3:
    raise SystemExit(f"Expected at least 3 watchlist drugs with data; found {len(drugs)}.")

if any(min(int(r[x]) for x in ("a", "b", "c", "d")) < 0 for r in rows):
    raise SystemExit("Negative contingency-table cell found.")

conn = sqlite3.connect(ROOT / "data" / "processed" / "pharmacovigilance.sqlite")
try:
    db_count = conn.execute("SELECT COUNT(*) FROM signal_screening").fetchone()[0]
finally:
    conn.close()

if db_count != len(rows):
    raise SystemExit("SQLite signal row count does not match processed CSV.")

readme = (ROOT / "README.md").read_text(encoding="utf-8")
for phrase in [
    "prediction accuracy / ROC-AUC",
    "Creates a demo target",
    "proves that a drug caused",
]:
    if phrase in readme:
        raise SystemExit(f"Blocked legacy/misleading claim found in README: {phrase}")

required_warnings = [
    "does not prove that a drug caused",
    "cannot be used to estimate incidence",
    "screening tools",
]
for phrase in required_warnings:
    if phrase not in readme:
        raise SystemExit(f"Required safety interpretation warning missing: {phrase}")

print(f"PASS: FDA snapshot background total = {int(metadata['background_report_total']):,}")
print(f"PASS: processed signal-screening rows = {len(rows):,}")
print(f"PASS: watchlist drugs represented = {len(drugs)}")
print("PASS: all contingency-table cells are non-negative")
print(f"PASS: SQLite signal_screening rows = {db_count:,}")
print("PASS: fabricated-target ML workflow removed")
print("PASS: causality/incidence/screening limitations are documented")
