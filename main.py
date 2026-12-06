from src.document import extract_text, clean_text
from src.skills import extract_skills, compare_skills

from pathlib import Path

RESUME_FOLDER = Path("data/resumes")

resume_files = (
    list(RESUME_FOLDER.glob("*.pdf"))
    + list(RESUME_FOLDER.glob("*.docx"))
)

if not resume_files:
    print(f"Error: No PDF or DOCX resume found in {RESUME_FOLDER}")
    raise SystemExit(1)

if len(resume_files) > 1:
    print("Error: Multiple resumes found:")
    for file in resume_files:
        print(f"  {file}")
    print("Keep only one resume in the folder or select one explicitly.")
    raise SystemExit(1)

resume_path = str(resume_files[0])
print(f"Using resume: {resume_path}")
try:
    # Extract raw text first so extraction can be diagnosed.
    raw_text = extract_text(resume_path)

    print("\n--- Extraction Diagnostic ---")
    print(f"Extracted characters: {len(raw_text)}")
    print(f"First 300 characters: {raw_text[:300]!r}")

    # Clean the extracted text.
    resume_text = clean_text(raw_text)

    print("\n--- Cleaned Resume Text ---\n")
    print(resume_text)

    resume_skills = extract_skills(resume_text)

    print("\n--- Resume Skills ---")
    print(resume_skills)

except (FileNotFoundError, ValueError) as error:
    print(f"Error: {error}")
    raise SystemExit(1)

# --- Job Description ---
print("\nPaste the job description below.")
print("When done, type END on a new line and press Enter:\n")

lines = []

while True:
    line = input()

    if line.strip().upper() == "END":
        break

    lines.append(line)

job_text = "\n".join(lines)
job_skills = extract_skills(job_text)

print("\n--- Job Description Skills ---")
print(job_skills)

# --- Gap Analysis ---
result = compare_skills(resume_skills, job_skills)

print("\n--- Skill Gap Analysis ---")
print(f"Matching skills  : {result['matching_skills']}")
print(f"Missing skills   : {result['missing_skills']}")
print(f"Additional skills: {result['additional_skills']}")
print(f"Coverage score   : {result['coverage_score']}%")