"""Configuration for deterministic baseline scoring."""

from dataclasses import dataclass


@dataclass(frozen=True)
class ScoreWeights:
    must_have: float = 0.60
    nice_to_have: float = 0.15
    experience: float = 0.20
    location: float = 0.05
    missing_must_penalty: float = 0.25
    text_evidence_bonus_cap: float = 0.03


DEFAULT_WEIGHTS = ScoreWeights()

