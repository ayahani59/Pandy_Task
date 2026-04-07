"""Data loading and validation helpers."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Tuple


def default_data_dir() -> Path:
    return Path(__file__).resolve().parents[1] / "data"


def _load_json_file(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def _safe_list(value: Any) -> list:
    return value if isinstance(value, list) else []


def load_candidates(path: Path) -> Tuple[List[Dict[str, Any]], List[str]]:
    warnings: List[str] = []
    try:
        raw = _load_json_file(path)
    except FileNotFoundError:
        return [], [f"Candidates file not found: {path}"]
    except json.JSONDecodeError as exc:
        return [], [f"Candidates file malformed: {exc}"]

    if not isinstance(raw, list):
        return [], [f"Candidates file must contain a list, found {type(raw).__name__}"]

    cleaned: List[Dict[str, Any]] = []
    for index, candidate in enumerate(raw):
        if not isinstance(candidate, dict):
            warnings.append(f"Skipping candidate at index {index}: not an object")
            continue
        if not candidate.get("id"):
            warnings.append(f"Skipping candidate at index {index}: missing id")
            continue
        if not candidate.get("fullName"):
            warnings.append(f"Skipping candidate {candidate.get('id')}: missing fullName")
            continue
        years = candidate.get("yearsOfExperience", 0)
        if not isinstance(years, (int, float)):
            warnings.append(f"Candidate {candidate['id']} has invalid yearsOfExperience; using 0")
            candidate["yearsOfExperience"] = 0
        candidate["skills"] = _safe_list(candidate.get("skills"))
        cleaned.append(candidate)
    return cleaned, warnings


def load_jobs(path: Path) -> Tuple[List[Dict[str, Any]], List[str]]:
    warnings: List[str] = []
    try:
        raw = _load_json_file(path)
    except FileNotFoundError:
        return [], [f"Jobs file not found: {path}"]
    except json.JSONDecodeError as exc:
        return [], [f"Jobs file malformed: {exc}"]

    if not isinstance(raw, list):
        return [], [f"Jobs file must contain a list, found {type(raw).__name__}"]

    cleaned: List[Dict[str, Any]] = []
    for index, job in enumerate(raw):
        if not isinstance(job, dict):
            warnings.append(f"Skipping job at index {index}: not an object")
            continue
        if not job.get("id"):
            warnings.append(f"Skipping job at index {index}: missing id")
            continue
        requirements = job.get("requirements", {})
        if not isinstance(requirements, dict):
            warnings.append(f"Skipping job {job['id']}: requirements must be an object")
            continue
        requirements["mustHaveSkills"] = _safe_list(requirements.get("mustHaveSkills"))
        requirements["niceToHaveSkills"] = _safe_list(requirements.get("niceToHaveSkills"))
        min_years = requirements.get("minYears", 0)
        if not isinstance(min_years, (int, float)):
            warnings.append(f"Job {job['id']} has invalid minYears; using 0")
            requirements["minYears"] = 0
        job["requirements"] = requirements
        cleaned.append(job)
    return cleaned, warnings

