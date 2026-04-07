"""CLI: rank candidates for a job."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Dict

from app.io import default_data_dir, load_candidates, load_jobs
from app.matching.scoring import build_rank_output, rank_candidates


def _find_by_id(items: list[Dict], item_id: str) -> Dict | None:
    for item in items:
        if item.get("id") == item_id:
            return item
    return None


def main() -> None:
    parser = argparse.ArgumentParser(description="Rank candidates for a job")
    parser.add_argument("--job-id", required=True, help="Job id in jobs.json")
    parser.add_argument("--top-k", type=int, default=10, help="Number of top candidates to return")
    parser.add_argument("--out", required=True, help="Output JSON file path")
    parser.add_argument("--data-dir", default=str(default_data_dir()), help="Directory containing candidates.json/jobs.json")
    args = parser.parse_args()

    data_dir = Path(args.data_dir)
    candidates, candidate_warnings = load_candidates(data_dir / "candidates.json")
    jobs, job_warnings = load_jobs(data_dir / "jobs.json")
    warnings = candidate_warnings + job_warnings

    if not jobs:
        raise SystemExit("No valid jobs found. Check data/jobs.json.")
    if not candidates:
        raise SystemExit("No valid candidates found. Check data/candidates.json.")

    job = _find_by_id(jobs, args.job_id)
    if not job:
        known = ", ".join(sorted(job_item["id"] for job_item in jobs))
        raise SystemExit(f"Unknown jobId '{args.job_id}'. Known ids: {known}")

    ranked = rank_candidates(candidates, job, args.top_k)
    output = build_rank_output(job["id"], args.top_k, ranked, warnings=warnings)

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8") as handle:
        json.dump(output, handle, indent=2, ensure_ascii=False)

    print(f"Wrote ranked output for {job['id']} to {out_path}")


if __name__ == "__main__":
    main()

