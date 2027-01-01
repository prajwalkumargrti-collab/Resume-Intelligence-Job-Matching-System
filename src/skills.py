import re

# ---------------------------------------------------------------------------
# Skill Taxonomy
# ---------------------------------------------------------------------------

SKILL_TAXONOMY = {
    "programming_languages": [
        "python", "java", "javascript", "c", "c++", "c#", "r",
        "go", "rust", "swift", "kotlin", "typescript", "php",
        "ruby", "scala", "matlab", "verilog", "arduino"
    ],
    "web_development": [
        "html", "css", "react", "angular", "vue", "django",
        "flask", "fastapi", "node.js", "express", "bootstrap",
        "tailwind css", "rest api", "graphql"
    ],
    "databases": [
        "sql", "postgresql", "mysql", "sqlite", "mongodb",
        "redis", "oracle", "firebase"
    ],
    "data_science_ml": [
        "machine learning", "deep learning", "nlp",
        "natural language processing", "computer vision",
        "tensorflow", "pytorch", "scikit-learn", "keras",
        "opencv", "pandas", "numpy", "matplotlib", "seaborn",
        "data analysis", "data visualization"
    ],
    "tools_platforms": [
        "git", "github", "docker", "kubernetes", "aws",
        "azure", "google cloud", "linux", "bash", "jenkins",
        "jira", "postman", "figma"
    ],
    "soft_skills": [
        "communication", "teamwork", "problem solving",
        "leadership", "time management", "critical thinking"
    ]
}

# ---------------------------------------------------------------------------
# Alias Map  (alias -> canonical skill name)
# ---------------------------------------------------------------------------

SKILL_ALIASES = {
    "js": "javascript",
    "nodejs": "node.js",
    "node js": "node.js",
    "postgres": "postgresql",
    "postgre sql": "postgresql",
    "sklearn": "scikit-learn",
    "scikit learn": "scikit-learn",
    "natural language processing": "nlp",
    "cv": "computer vision",
    "ml": "machine learning",
    "dl": "deep learning",
    "amazon web services": "aws",
    "gcp": "google cloud",
    "microsoft azure": "azure",
    "cpp": "c++",
    "csharp": "c#"
}

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _flatten_taxonomy(taxonomy):
    """Return a deduplicated list of all skills from the taxonomy."""
    skills = []
    for category_skills in taxonomy.values():
        skills.extend(category_skills)
    return sorted(set(skills))


def _apply_aliases(text, alias_map):
    """Replace known aliases in text with their canonical form."""
    normalised = text.lower()
    for alias, canonical in alias_map.items():
        pattern = rf"(?<!\w){re.escape(alias)}(?!\w)"
        normalised = re.sub(pattern, canonical, normalised)
    return normalised


# ---------------------------------------------------------------------------
# Core extraction
# ---------------------------------------------------------------------------

def extract_skills(text, taxonomy=None, alias_map=None):
    """
    Extract skills from plain text (resume or job description).

    Parameters
    ----------
    text      : str  — cleaned plain text from document.py
    taxonomy  : dict — skill taxonomy (defaults to SKILL_TAXONOMY)
    alias_map : dict — alias map (defaults to SKILL_ALIASES)

    Returns
    -------
    list[str] — sorted list of canonical skill names found in the text
    """
    if taxonomy is None:
        taxonomy = SKILL_TAXONOMY
    if alias_map is None:
        alias_map = SKILL_ALIASES

    # Expand aliases before searching
    normalised_text = _apply_aliases(text, alias_map)

    all_skills = _flatten_taxonomy(taxonomy)
    found = []

    for skill in all_skills:
        pattern = rf"(?<!\w){re.escape(skill.lower())}(?!\w)"
        if re.search(pattern, normalised_text):
            found.append(skill)

    return sorted(set(found))


# ---------------------------------------------------------------------------
# Skill gap analysis
# ---------------------------------------------------------------------------

def compare_skills(resume_skills, job_skills):
    """
    Compare resume skills against job-description skills.

    Parameters
    ----------
    resume_skills : list[str] — output of extract_skills() on a resume
    job_skills    : list[str] — output of extract_skills() on a job description

    Returns
    -------
    dict with keys:
        matching_skills   — skills present in both
        missing_skills    — skills the job requires but resume lacks
        additional_skills — skills the resume has beyond what the job needs
        coverage_score    — % of job skills covered by the resume (0-100)
    """
    resume_set = {s.lower() for s in resume_skills}
    job_set    = {s.lower() for s in job_skills}

    matching   = sorted(resume_set & job_set)
    missing    = sorted(job_set - resume_set)
    additional = sorted(resume_set - job_set)

    coverage = (
        round(len(matching) / len(job_set) * 100, 2)
        if job_set else 0.0
    )

    return {
        "matching_skills":   matching,
        "missing_skills":    missing,
        "additional_skills": additional,
        "coverage_score":    coverage
    }