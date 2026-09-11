from __future__ import annotations

from pathlib import Path
import csv
import json
import math

ROOT = Path(__file__).resolve().parents[1]
CONFIG = json.loads((ROOT / "config" / "config.json").read_text(encoding="utf-8"))
INPUT = ROOT / "data" / "snapshot" / "drug_reaction_counts.csv"
OUTPUT_DIR = ROOT / "data" / "processed"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT = OUTPUT_DIR / "faers_signal_screening.csv"

thresholds = CONFIG["screening_thresholds"]
MIN_N = int(thresholds["minimum_pair_reports"])
MIN_PRR = float(thresholds["minimum_prr"])
MIN_ROR_LOW = float(thresholds["minimum_ror_ci_lower"])


def safe_div(num: float, den: float):
    return None if den == 0 else num / den


def fmt(x):
    return "" if x is None or not math.isfinite(x) else f"{x:.6f}"


def main() -> None:
    if not INPUT.exists():
        raise FileNotFoundError("Run src/01_extract_openfda.py first.")

    with INPUT.open("r", encoding="utf-8", newline="") as f:
        source_rows = list(csv.DictReader(f))

    output_rows = []
    skipped_invalid = 0

    for r in source_rows:
        a = int(r["pair_count"])
        drug_total = int(r["drug_total"])
        reaction_total = int(r["reaction_total"])
        n = int(r["background_total"])

        b = drug_total - a
        c = reaction_total - a
        d = n - a - b - c

        if min(a, b, c, d) < 0:
            skipped_invalid += 1
            continue

        ror = None
        ror_low = None
        ror_high = None
        prr = None

        if a > 0 and b > 0 and c > 0 and d > 0:
            ror = (a * d) / (b * c)
            se = math.sqrt((1 / a) + (1 / b) + (1 / c) + (1 / d))
            log_ror = math.log(ror)
            ror_low = math.exp(log_ror - 1.96 * se)
            ror_high = math.exp(log_ror + 1.96 * se)

            exposed_rate = a / (a + b)
            background_rate = c / (c + d)
            prr = safe_div(exposed_rate, background_rate)

        flag = (
            a >= MIN_N
            and prr is not None and prr >= MIN_PRR
            and ror_low is not None and ror_low > MIN_ROR_LOW
        )

        output_rows.append(
            {
                "drug_term": r["drug_term"],
                "reaction_term": r["reaction_term"],
                "pair_count": a,
                "drug_total": drug_total,
                "reaction_total": reaction_total,
                "background_total": n,
                "a": a,
                "b": b,
                "c": c,
                "d": d,
                "ror": fmt(ror),
                "ror_ci_lower": fmt(ror_low),
                "ror_ci_upper": fmt(ror_high),
                "prr": fmt(prr),
                "screening_flag": 1 if flag else 0,
            }
        )

    if not output_rows:
        raise RuntimeError("No valid disproportionality rows were produced.")

    fields = list(output_rows[0].keys())
    with OUTPUT.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(output_rows)

    flagged = sum(int(r["screening_flag"]) for r in output_rows)
    print(f"Processed pairs: {len(output_rows):,}")
    print(f"Screening-flagged pairs: {flagged:,}")
    print(f"Invalid contingency rows skipped: {skipped_invalid:,}")
    print(f"Output: {OUTPUT}")


if __name__ == "__main__":
    main()
