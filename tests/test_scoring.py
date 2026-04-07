from app.matching.scoring import rank_candidates, score_candidate


def test_score_includes_gaps_and_reasons():
    candidate = {
        "id": "c1",
        "fullName": "A",
        "skills": ["React", "JS"],
        "yearsOfExperience": 2,
        "location": "Cairo, Egypt",
    }
    job = {
        "id": "j1",
        "requirements": {
            "mustHaveSkills": ["JavaScript", "TypeScript"],
            "niceToHaveSkills": ["React"],
            "minYears": 3,
            "location": "Cairo, Egypt",
        },
    }
    result = score_candidate(candidate, job)
    assert "JavaScript" in result["matchedSkills"]
    assert "TypeScript" in result["missingMustHaveSkills"]
    assert any(reason["type"] == "must_have_gap_penalty" for reason in result["reasons"])
    assert "insights" in result


def test_rank_is_deterministic():
    candidates = [
        {"id": "c2", "fullName": "B", "skills": ["React", "TypeScript"], "yearsOfExperience": 4, "location": "Cairo, Egypt"},
        {"id": "c1", "fullName": "A", "skills": ["React", "JavaScript"], "yearsOfExperience": 4, "location": "Cairo, Egypt"},
    ]
    job = {
        "id": "j1",
        "requirements": {"mustHaveSkills": ["React"], "niceToHaveSkills": [], "minYears": 1, "location": "Cairo, Egypt"},
    }
    ranked = rank_candidates(candidates, job, top_k=2)
    assert [item["candidateId"] for item in ranked] == ["c1", "c2"]
