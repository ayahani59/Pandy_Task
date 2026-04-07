"""CLI: run ranking for all jobs."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from app.io import default_data_dir, load_candidates, load_jobs
from app.matching.scoring import build_rank_output, rank_candidates


def main() -> None:
    parser = argparse.ArgumentParser(description="Run demo for all jobs")
    parser.add_argument("--out-dir", required=True, help="Output directory for one file per job")
    parser.add_argument("--top-k", type=int, default=10)
    parser.add_argument("--data-dir", default=str(default_data_dir()))
    args = parser.parse_args()

    data_dir = Path(args.data_dir)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    candidates, candidate_warnings = load_candidates(data_dir / "candidates.json")
    jobs, job_warnings = load_jobs(data_dir / "jobs.json")
    warnings = candidate_warnings + job_warnings

    if not jobs:
        raise SystemExit("No valid jobs found.")
    if not candidates:
        raise SystemExit("No valid candidates found.")

    for job in jobs:
        ranked = rank_candidates(candidates, job, args.top_k)
        output = build_rank_output(job["id"], args.top_k, ranked, warnings=warnings)
        out_path = out_dir / f"{job['id']}.json"
        with out_path.open("w", encoding="utf-8") as handle:
            json.dump(output, handle, indent=2, ensure_ascii=False)

    print(f"Wrote {len(jobs)} output files to {out_dir}")


if __name__ == "__main__":
    main()

