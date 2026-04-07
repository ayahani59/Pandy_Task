from app.matching.skill_normalization import normalize_skill, normalize_skills


def test_aliases_and_casefolding():
    assert normalize_skill("js") == "JavaScript"
    assert normalize_skill("TS") == "TypeScript"
    assert normalize_skill("ReactJS") == "React"
    assert normalize_skill("  node  ") == "Node.js"


def test_normalize_skills_ordered_dedup():
    skills = [" JS ", "JavaScript", "reactjs", "React", "", "Node"]
    assert normalize_skills(skills) == ["JavaScript", "React", "Node.js"]
