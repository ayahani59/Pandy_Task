"""Deterministic baseline scoring and explanations."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from typing import Any, Dict, Iterable, List, Tuple

from app.config import DEFAULT_WEIGHTS, ScoreWeights
from app.matching.skill_normalization import normalize_skills


@dataclass(frozen=True)
class ScoreBreakdown:
    must_have: float
    nice_to_have: float
    experience: float
    location: float
    text_evidence_bonus: float
    missing_must_penalty: float


def _normalized_location(value: str | None) -> str:
    if not value or not isinstance(value, str):
        return ""
    return " ".join(value.strip().lower().split())


def _candidate_text(candidate: Dict[str, Any]) -> str:
    parts: List[str] = []
    for key in ("headline", "summary"):
        value = candidate.get(key)
        if isinstance(value, str):
            parts.append(value)

    for field in ("experience", "projects", "notes"):
        for item in candidate.get(field, []) or []:
            if not isinstance(item, dict):
                continue
            for value in item.values():
                if isinstance(value, str):
                    parts.append(value)
                elif isinstance(value, list):
                    parts.extend([entry for entry in value if isinstance(entry, str)])
    return " ".join(parts).lower()


def _text_skill_hits(text: str, targets: Iterable[str], already_skills: set[str]) -> List[str]:
    hits: List[str] = []
    for skill in targets:
        if skill in already_skills:
            continue
        if skill.lower() in text:
            hits.append(skill)
    return hits


def _create_reasons(
    matched_must: List[str],
    matched_nice: List[str],
    text_hits: List[str],
    missing_must: List[str],
    missing_nice: List[str],
    years: float,
    min_years: float,
    location_reason: Tuple[str, float],
    breakdown: ScoreBreakdown,
) -> List[Dict[str, Any]]:
    reasons: List[Dict[str, Any]] = []
    reasons.append(
        {
            "type": "must_have_match",
            "evidence": ", ".join(matched_must) if matched_must else "No must-have skills matched",
            "weight": round(breakdown.must_have, 4),
        }
    )
    if missing_must:
        reasons.append(
            {
                "type": "must_have_gap_penalty",
                "evidence": ", ".join(missing_must),
                "weight": round(-breakdown.missing_must_penalty, 4),
            }
        )
    reasons.append(
        {
            "type": "nice_to_have_match",
            "evidence": ", ".join(matched_nice) if matched_nice else "No nice-to-have skills matched",
            "weight": round(breakdown.nice_to_have, 4),
        }
    )
    reasons.append(
        {
            "type": "experience_fit",
            "evidence": f"{years} years vs minimum {min_years}",
            "weight": round(breakdown.experience, 4),
        }
    )
    reasons.append(
        {
            "type": location_reason[0],
            "evidence": location_reason[0].replace("_", " "),
            "weight": round(location_reason[1], 4),
        }
    )
    if text_hits:
        reasons.append(
            {
                "type": "text_evidence_bonus",
                "evidence": ", ".join(text_hits),
                "weight": round(breakdown.text_evidence_bonus, 4),
            }
        )
    if missing_nice:
        reasons.append(
            {
                "type": "nice_to_have_gaps",
                "evidence": ", ".join(missing_nice),
                "weight": 0.0,
            }
        )
    return reasons


def build_insights(
    candidate: Dict[str, Any],
    job: Dict[str, Any],
    matched_must: List[str],
    matched_nice: List[str],
    missing_must: List[str],
    missing_nice: List[str],
) -> Dict[str, List[str]]:
    strengths: List[str] = []
    gaps: List[str] = []
    next_steps: List[str] = []

    if matched_must:
        strengths.append(f"Covers must-have skills: {', '.join(matched_must)}.")
    if matched_nice:
        strengths.append(f"Also matches nice-to-have skills: {', '.join(matched_nice)}.")
    years = candidate.get("yearsOfExperience", 0)
    min_years = job["requirements"].get("minYears", 0)
    if years >= min_years:
        strengths.append(f"Experience meets threshold ({years} years >= {min_years}).")

    if missing_must:
        gaps.append(f"Missing must-have skills: {', '.join(missing_must)}.")
        next_steps.append(f"Prioritize projects or coursework covering {', '.join(missing_must)}.")
    if missing_nice:
        gaps.append(f"Missing nice-to-have skills: {', '.join(missing_nice)}.")
        next_steps.append(f"Add one practical demo using {missing_nice[0]} to improve fit quickly.")
    if years < min_years:
        gaps.append(f"Experience is below the minimum ({years} vs {min_years}).")
        next_steps.append("Highlight ownership scope and measurable impact from recent projects.")

    if not next_steps:
        next_steps.append("Proceed to technical interview focused on depth in matched must-have areas.")

    return {"strengths": strengths, "skillGaps": gaps, "recommendedNextSteps": next_steps}


def score_candidate(
    candidate: Dict[str, Any],
    job: Dict[str, Any],
    *,
    weights: ScoreWeights = DEFAULT_WEIGHTS,
) -> Dict[str, Any]:
    requirements = job["requirements"]
    candidate_skills = normalize_skills(candidate.get("skills", []))
    candidate_skill_set = set(candidate_skills)

    must_have = normalize_skills(requirements.get("mustHaveSkills", []))
    nice_to_have = normalize_skills(requirements.get("niceToHaveSkills", []))
    min_years = float(requirements.get("minYears", 0))

    matched_must = [skill for skill in must_have if skill in candidate_skill_set]
    missing_must = [skill for skill in must_have if skill not in candidate_skill_set]
    matched_nice = [skill for skill in nice_to_have if skill in candidate_skill_set]
    missing_nice = [skill for skill in nice_to_have if skill not in candidate_skill_set]

    must_ratio = (len(matched_must) / len(must_have)) if must_have else 1.0
    nice_ratio = (len(matched_nice) / len(nice_to_have)) if nice_to_have else 0.0
    years = float(candidate.get("yearsOfExperience", 0) or 0)
    experience_ratio = 1.0 if min_years <= 0 else min(years / min_years, 1.0)

    job_location = _normalized_location(requirements.get("location"))
    candidate_location = _normalized_location(candidate.get("location"))
    if not job_location:
        location_component = weights.location
        location_reason = ("location_not_required", location_component)
    elif candidate_location == job_location:
        location_component = weights.location
        location_reason = ("location_match", location_component)
    else:
        location_component = 0.0
        location_reason = ("location_mismatch", location_component)

    profile_text = _candidate_text(candidate)
    text_hits = _text_skill_hits(profile_text, must_have + nice_to_have, candidate_skill_set)
    text_bonus = min(
        weights.text_evidence_bonus_cap,
        (len(text_hits) / max(len(must_have) + len(nice_to_have), 1)) * weights.text_evidence_bonus_cap,
    )

    must_component = must_ratio * weights.must_have
    nice_component = nice_ratio * weights.nice_to_have
    experience_component = experience_ratio * weights.experience
    missing_penalty = (
        (len(missing_must) / len(must_have)) * weights.missing_must_penalty if must_have else 0.0
    )

    total = must_component + nice_component + experience_component + location_component + text_bonus - missing_penalty
    score = max(0.0, min(1.0, total))

    breakdown = ScoreBreakdown(
        must_have=must_component,
        nice_to_have=nice_component,
        experience=experience_component,
        location=location_component,
        text_evidence_bonus=text_bonus,
        missing_must_penalty=missing_penalty,
    )
    reasons = _create_reasons(
        matched_must=matched_must,
        matched_nice=matched_nice,
        text_hits=text_hits,
        missing_must=missing_must,
        missing_nice=missing_nice,
        years=years,
        min_years=min_years,
        location_reason=location_reason,
        breakdown=breakdown,
    )
    insights = build_insights(
        candidate=candidate,
        job=job,
        matched_must=matched_must,
        matched_nice=matched_nice,
        missing_must=missing_must,
        missing_nice=missing_nice,
    )

    summary = (
        f"{candidate.get('fullName', candidate.get('id', 'Candidate'))} matches "
        f"{len(matched_must)}/{len(must_have)} must-have and {len(matched_nice)}/{len(nice_to_have)} nice-to-have skills."
    )

    return {
        "candidateId": candidate["id"],
        "candidateName": candidate.get("fullName", ""),
        "score": round(score, 4),
        "matchedSkills": matched_must + [s for s in matched_nice if s not in matched_must],
        "missingMustHaveSkills": missing_must,
        "missingNiceToHaveSkills": missing_nice,
        "reasons": reasons,
        "scoreBreakdown": asdict(breakdown),
        "insights": insights,
        "summary": summary,
    }


def rank_candidates(
    candidates: List[Dict[str, Any]], job: Dict[str, Any], top_k: int
) -> List[Dict[str, Any]]:
    scored = [score_candidate(candidate, job) for candidate in candidates]
    scored.sort(
        key=lambda item: (
            -item["score"],
            len(item["missingMustHaveSkills"]),
            len(item["missingNiceToHaveSkills"]),
            item["candidateId"],
        )
    )
    return scored[: max(top_k, 0)]


def build_rank_output(
    job_id: str,
    top_k: int,
    ranked_results: List[Dict[str, Any]],
    warnings: List[str] | None = None,
) -> Dict[str, Any]:
    return {
        "jobId": job_id,
        "topK": top_k,
        "results": ranked_results,
        "meta": {
            "approach": "baseline-v1-deterministic",
            "generatedAt": datetime.now(timezone.utc).isoformat(),
            "warnings": warnings or [],
        },
    }

