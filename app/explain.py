"""CLI: explain a candidate-vs-job match."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Dict

from app.io import default_data_dir, load_candidates, load_jobs
from app.matching.scoring import score_candidate


def _find_by_id(items: list[Dict], item_id: str) -> Dict | None:
    for item in items:
        if item.get("id") == item_id:
            return item
    return None


def main() -> None:
    parser = argparse.ArgumentParser(description="Explain one candidate against one job")
    parser.add_argument("--job-id", required=True)
    parser.add_argument("--candidate-id", required=True)
    parser.add_argument("--data-dir", default=str(default_data_dir()))
    args = parser.parse_args()

    data_dir = Path(args.data_dir)
    candidates, candidate_warnings = load_candidates(data_dir / "candidates.json")
    jobs, job_warnings = load_jobs(data_dir / "jobs.json")
    warnings = candidate_warnings + job_warnings

    job = _find_by_id(jobs, args.job_id)
    if not job:
        raise SystemExit(f"Unknown jobId '{args.job_id}'")
    candidate = _find_by_id(candidates, args.candidate_id)
    if not candidate:
        raise SystemExit(f"Unknown candidateId '{args.candidate_id}'")

    explanation = {
        "jobId": job["id"],
        "candidateId": candidate["id"],
        "result": score_candidate(candidate, job),
        "meta": {"warnings": warnings},
    }
    print(json.dumps(explanation, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()

