from __future__ import annotations

from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from datetime import datetime, timezone
import csv
import json
import os
import time

ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "config" / "config.json"
SNAPSHOT = ROOT / "data" / "snapshot"
SNAPSHOT.mkdir(parents=True, exist_ok=True)

config = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))

ENDPOINT = config["api_endpoint"]
START = config["receivedate_start"]
END = config["receivedate_end"]
WATCHLIST = config["watchlist_generic_names"]
TOP_N = int(config["top_reactions_per_drug"])
GLOBAL_LIMIT = int(config["global_reaction_limit"])

API_KEY = os.getenv("OPENFDA_API_KEY", "").strip()


def api_get(params: dict, retries: int = 4) -> dict:
    # openFDA documents api_key before the other query parameters.
    p = {}
    if API_KEY:
        p["api_key"] = API_KEY
    p.update(params)

    url = ENDPOINT + "?" + urlencode(p)

    last_error = None
    for attempt in range(retries):
        try:
            req = Request(
                url,
                headers={
                    "User-Agent": "faers-pharmacovigilance-portfolio/1.0",
                    "Accept": "application/json",
                },
            )
            with urlopen(req, timeout=90) as response:
                return json.loads(response.read().decode("utf-8"))
        except HTTPError as exc:
            last_error = exc
            # openFDA commonly returns 404 for a query with zero matches.
            if exc.code == 404:
                return {"meta": {"results": {"total": 0}}, "results": []}
            if exc.code in (429, 500, 502, 503, 504):
                time.sleep(2 ** attempt)
                continue
            raise
        except Exception as exc:
            last_error = exc
            time.sleep(2 ** attempt)

    raise RuntimeError(f"openFDA request failed after {retries} attempts: {last_error}")


def date_filter() -> str:
    return f"receivedate:[{START} TO {END}]"


def total_for(search: str) -> tuple[int, dict]:
    payload = api_get({"search": search, "limit": 1})
    meta = payload.get("meta", {})
    total = int(meta.get("results", {}).get("total", 0))
    return total, meta


def count_terms(search: str, field: str, limit: int) -> tuple[list[dict], dict]:
    # openFDA count queries already return up to the 1000 most frequent values.
    # Do not combine the aggregate count request with the search-record limit.
    payload = api_get({"search": search, "count": field})
    return payload.get("results", []), payload.get("meta", {})


def quoted(value: str) -> str:
    escaped = value.replace('"', r'\"')
    return f'"{escaped}"'


def main() -> None:
    print(f"openFDA reporting window: {START} to {END}")
    print(f"Watchlist drugs: {len(WATCHLIST)}")
    if API_KEY:
        print("API key: OPENFDA_API_KEY detected")
    else:
        print("API key: not set (using public unauthenticated limits)")

    base = date_filter()

    background_total, base_meta = total_for(base)
    if background_total <= 0:
        raise RuntimeError("No openFDA adverse-event reports found for configured reporting window.")

    global_results, global_meta = count_terms(
        base,
        "patient.reaction.reactionmeddrapt.exact",
        GLOBAL_LIMIT,
    )

    global_counts = {
        str(item["term"]): int(item["count"])
        for item in global_results
        if "term" in item and "count" in item
    }

    global_path = SNAPSHOT / "global_reaction_counts.csv"
    with global_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["reaction_term", "count"])
        for term, count in sorted(global_counts.items(), key=lambda x: (-x[1], x[0])):
            w.writerow([term, count])

    rows = []
    drug_summaries = []

    for idx, drug in enumerate(WATCHLIST, start=1):
        print(f"[{idx}/{len(WATCHLIST)}] Querying {drug}...")
        drug_clause = f"patient.drug.openfda.generic_name:{quoted(drug)}"
        drug_search = f"{base} AND {drug_clause}"

        drug_total, drug_meta = total_for(drug_search)
        drug_summaries.append({"drug_term": drug, "drug_total": drug_total})

        if drug_total <= 0:
            print(f"  No reports matched generic-name term: {drug}")
            continue

        reaction_results, _ = count_terms(
            drug_search,
            "patient.reaction.reactionmeddrapt.exact",
            TOP_N,
        )

        # openFDA count responses may return more terms than requested
        # when no server-side limit is supplied. Enforce the configured
        # portfolio top-N deterministically on the client side.
        reaction_results = reaction_results[:TOP_N]

        for item in reaction_results:
            reaction = str(item.get("term", "")).strip()
            pair_count = int(item.get("count", 0))
            if not reaction or pair_count <= 0:
                continue

            reaction_total = global_counts.get(reaction)
            if reaction_total is None:
                reaction_search = (
                    f"{base} AND "
                    f"patient.reaction.reactionmeddrapt:{quoted(reaction)}"
                )
                reaction_total, _ = total_for(reaction_search)
                global_counts[reaction] = reaction_total

            rows.append(
                {
                    "drug_term": drug,
                    "reaction_term": reaction,
                    "pair_count": pair_count,
                    "drug_total": drug_total,
                    "reaction_total": reaction_total,
                    "background_total": background_total,
                }
            )

    if not rows:
        raise RuntimeError("No drug–reaction aggregate rows were produced.")

    counts_path = SNAPSHOT / "drug_reaction_counts.csv"
    with counts_path.open("w", encoding="utf-8", newline="") as f:
        fields = [
            "drug_term", "reaction_term", "pair_count",
            "drug_total", "reaction_total", "background_total"
        ]
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)

    summary_path = SNAPSHOT / "drug_totals.csv"
    with summary_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["drug_term", "drug_total"])
        w.writeheader()
        w.writerows(drug_summaries)

    metadata = {
        "source": "FDA openFDA Drug Adverse Event API",
        "endpoint": ENDPOINT,
        "accessed_at_utc": datetime.now(timezone.utc).isoformat(),
        "receivedate_start": START,
        "receivedate_end": END,
        "background_report_total": background_total,
        "watchlist_generic_names": WATCHLIST,
        "top_reactions_per_drug": TOP_N,
        "global_reaction_limit": GLOBAL_LIMIT,
        "api_key_used": bool(API_KEY),
        "openfda_meta_sample": base_meta,
        "global_count_meta_sample": global_meta,
        "generated_pair_rows": len(rows),
        "interpretation": (
            "Aggregate reporting snapshot for disproportionality screening. "
            "Counts do not establish causality or incidence."
        ),
    }
    (SNAPSHOT / "extraction_metadata.json").write_text(
        json.dumps(metadata, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    print(f"Background reports in window: {background_total:,}")
    print(f"Drug–reaction aggregate rows: {len(rows):,}")
    print(f"Snapshot directory: {SNAPSHOT}")


if __name__ == "__main__":
    main()
