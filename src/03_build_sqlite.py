from pathlib import Path
import csv
import sqlite3

ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"
SNAPSHOT = ROOT / "data" / "snapshot"
DB = PROCESSED / "pharmacovigilance.sqlite"
SIGNALS = PROCESSED / "faers_signal_screening.csv"
DRUG_TOTALS = SNAPSHOT / "drug_totals.csv"


def load_csv(path: Path):
    with path.open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def main() -> None:
    if not SIGNALS.exists():
        raise FileNotFoundError("Run src/02_signal_screening.py first.")

    signals = load_csv(SIGNALS)
    drug_totals = load_csv(DRUG_TOTALS)

    conn = sqlite3.connect(DB)
    try:
        conn.execute("DROP TABLE IF EXISTS signal_screening")
        conn.execute("DROP TABLE IF EXISTS drug_totals")

        conn.execute(
            """CREATE TABLE signal_screening (
                drug_term TEXT,
                reaction_term TEXT,
                pair_count INTEGER,
                drug_total INTEGER,
                reaction_total INTEGER,
                background_total INTEGER,
                a INTEGER,
                b INTEGER,
                c INTEGER,
                d INTEGER,
                ror REAL,
                ror_ci_lower REAL,
                ror_ci_upper REAL,
                prr REAL,
                screening_flag INTEGER
            )"""
        )

        conn.executemany(
            """INSERT INTO signal_screening VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            [
                (
                    r["drug_term"], r["reaction_term"], int(r["pair_count"]),
                    int(r["drug_total"]), int(r["reaction_total"]),
                    int(r["background_total"]), int(r["a"]), int(r["b"]),
                    int(r["c"]), int(r["d"]),
                    float(r["ror"]) if r["ror"] else None,
                    float(r["ror_ci_lower"]) if r["ror_ci_lower"] else None,
                    float(r["ror_ci_upper"]) if r["ror_ci_upper"] else None,
                    float(r["prr"]) if r["prr"] else None,
                    int(r["screening_flag"]),
                )
                for r in signals
            ],
        )

        conn.execute(
            """CREATE TABLE drug_totals (
                drug_term TEXT PRIMARY KEY,
                drug_total INTEGER
            )"""
        )
        conn.executemany(
            "INSERT INTO drug_totals VALUES (?,?)",
            [(r["drug_term"], int(r["drug_total"])) for r in drug_totals],
        )
        conn.commit()
    finally:
        conn.close()

    print(f"SQLite database: {DB}")
    print(f"signal_screening rows: {len(signals):,}")
    print(f"drug_totals rows: {len(drug_totals):,}")


if __name__ == "__main__":
    main()
