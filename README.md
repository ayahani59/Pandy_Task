# AI Candidate Matching Module (Local, No Backend)

Deterministic Python baseline that ranks candidates for jobs, explains every score with evidence, and generates actionable candidate insights.

## Approach

Implemented **Option A: deterministic weighted baseline**.

Scoring formula (`0.0` to `1.0`, clamped):

- must-have match ratio * `0.60`
- nice-to-have match ratio * `0.15`
- experience fit ratio * `0.20`
- location match (optional) * `0.05`
- text evidence bonus (headline/summary/experience/projects/notes keyword hits) up to `0.03`
- minus missing must-have penalty up to `0.25`

This gives strong priority to must-have coverage while allowing nice-to-have, experience, and text evidence to improve ranking without dominating.

## Skill normalization

Implemented in `app/matching/skill_normalization.py`:

- case-insensitive matching
- trimming extra whitespace
- deterministic deduplication
- alias mapping, including:
  - `JS -> JavaScript`
  - `TS -> TypeScript`
  - `ReactJS -> React`
  - `Node -> Node.js`

## CLI usage

From repo root:

```bash
python -m app.rank --job-id j-001 --top-k 10 --out outputs/j-001.json
python -m app.explain --job-id j-001 --candidate-id c-002
python -m app.demo --out-dir outputs/
```

Optional: pass `--data-dir` if your data folder is elsewhere.

## Output shape

`app.rank` writes:

- `jobId`, `topK`
- `results[]` with:
  - `score`
  - `matchedSkills`
  - `missingMustHaveSkills`
  - `missingNiceToHaveSkills`
  - `reasons[]` (typed weighted evidence)
  - `scoreBreakdown`
  - `insights` (`strengths`, `skillGaps`, `recommendedNextSteps`)
  - `summary`
- `meta` including approach, timestamp, and any data warnings

## Robustness behavior

- unknown `jobId` / `candidateId`: exits with clear message
- malformed JSON: handled with warnings and graceful stop
- malformed candidate/job entries: skipped with warnings
- missing optional fields (`summary`, `projects`, `experience`, `notes`): handled safely
- empty skills arrays: handled without crashing

## Reproducibility

- deterministic ranking/tie-break (`score`, gap counts, candidate id)
- pinned dependency in `requirements.txt`
- local-only execution (no paid/external APIs)

Install:

```bash
pip install -r requirements.txt
```

Run tests:

```bash
pytest -q
```

## Example snippet

```json
{
  "candidateId": "c-002",
  "score": 0.7125,
  "matchedSkills": ["React", "TypeScript", "React Query"],
  "missingMustHaveSkills": ["CSS"],
  "reasons": [
    {"type": "must_have_match", "weight": 0.45},
    {"type": "must_have_gap_penalty", "weight": -0.0625}
  ],
  "insights": {
    "strengths": ["Covers must-have skills: React, TypeScript."],
    "skillGaps": ["Missing must-have skills: CSS."],
    "recommendedNextSteps": ["Prioritize projects or coursework covering CSS."]
  }
}
```

## Trade-offs and next improvements

- Deterministic baseline is transparent and fast, but less semantic than embedding-based methods.
- Next steps:
  - richer alias taxonomy (e.g., framework/library families)
  - optional embedding hybrid model (local sentence-transformers) with vector cache
  - lightweight evaluation report (precision of top-k vs manually labeled relevance)

## Time spent estimate

Approximately **14 hours** for implementation, testing, and documentation.

