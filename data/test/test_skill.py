from src.skills import extract_skills, compare_skills

TEST_TAXONOMY = {
    "programming": ["python", "java", "javascript"],
    "databases":   ["postgresql", "mysql", "sql"],
    "tools":       ["git", "docker"]
}

TEST_ALIASES = {
    "postgres": "postgresql",
    "js": "javascript"
}


def test_basic_extraction():
    text = "Experienced in Python, PostgreSQL and Docker."
    result = extract_skills(text, TEST_TAXONOMY, TEST_ALIASES)
    assert "python"     in result
    assert "postgresql" in result
    assert "docker"     in result


def test_case_insensitive():
    text = "PYTHON and JAVA developer"
    result = extract_skills(text, TEST_TAXONOMY, TEST_ALIASES)
    assert "python" in result
    assert "java"   in result


def test_alias_resolved():
    text = "Worked with Postgres and JS daily."
    result = extract_skills(text, TEST_TAXONOMY, TEST_ALIASES)
    assert "postgresql" in result
    assert "javascript" in result


def test_no_partial_match():
    # "git" must not match inside "digital"
    text = "Worked on digital projects."
    result = extract_skills(text, TEST_TAXONOMY, TEST_ALIASES)
    assert "git" not in result


def test_compare_skills():
    result = compare_skills(
        resume_skills=["python", "sql", "git"],
        job_skills=["python", "sql", "docker", "aws"]
    )
    assert result["matching_skills"]   == ["python", "sql"]
    assert result["missing_skills"]    == ["aws", "docker"]
    assert result["additional_skills"] == ["git"]
    assert result["coverage_score"]    == 50.0