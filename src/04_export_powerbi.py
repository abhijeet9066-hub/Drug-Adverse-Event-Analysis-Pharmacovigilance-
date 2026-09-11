from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"
SNAPSHOT = ROOT / "data" / "snapshot"
POWERBI = ROOT / "data" / "powerbi"
POWERBI.mkdir(parents=True, exist_ok=True)

FILES = [
    (PROCESSED / "faers_signal_screening.csv", POWERBI / "faers_signal_screening.csv"),
    (SNAPSHOT / "drug_totals.csv", POWERBI / "drug_totals.csv"),
    (SNAPSHOT / "global_reaction_counts.csv", POWERBI / "global_reaction_counts.csv"),
]


def main() -> None:
    for src, dst in FILES:
        if not src.exists():
            raise FileNotFoundError(f"Missing {src}. Run prior pipeline steps first.")
        shutil.copy2(src, dst)
        print(f"Exported {dst}")


if __name__ == "__main__":
    main()
