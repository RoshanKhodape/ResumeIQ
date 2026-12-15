import re
from collections import Counter
from sklearn.feature_extraction.text import TfidfVectorizer, ENGLISH_STOP_WORDS
from sklearn.metrics.pairwise import cosine_similarity

SKILL_ALIASES = {
    "python": ["python", "python 3", "python programming"],
    "java": ["java", "core java"], "javascript": ["javascript", "js"],
    "typescript": ["typescript"], "sql": ["sql", "structured query language"],
    "mysql": ["mysql"], "postgresql": ["postgresql", "postgres"],
    "sqlite": ["sqlite"], "mongodb": ["mongodb", "mongo db"],
    "flask": ["flask"], "django": ["django"], "fastapi": ["fastapi"],
    "react": ["react", "reactjs", "react.js"], "html": ["html", "html5"],
    "css": ["css", "css3"], "bootstrap": ["bootstrap"],
    "rest api": ["rest api", "restful api", "rest apis"],
    "git": ["git", "version control"], "github": ["github"],
    "docker": ["docker", "containerization"], "kubernetes": ["kubernetes", "k8s"],
    "aws": ["aws", "amazon web services"], "azure": ["azure", "microsoft azure"],
    "linux": ["linux"], "machine learning": ["machine learning", "ml"],
    "deep learning": ["deep learning"], "nlp": ["nlp", "natural language processing"],
    "scikit-learn": ["scikit-learn", "sklearn"], "tensorflow": ["tensorflow"],
    "pytorch": ["pytorch"], "pandas": ["pandas"], "numpy": ["numpy"],
    "data analysis": ["data analysis", "data analytics"], "excel": ["excel", "ms excel"],
    "power bi": ["power bi", "powerbi"], "tableau": ["tableau"],
    "communication": ["communication", "verbal communication", "written communication"],
    "teamwork": ["teamwork", "team player", "collaboration"],
    "problem solving": ["problem solving", "problem-solving"],
    "leadership": ["leadership"], "agile": ["agile", "scrum"],
    "testing": ["testing", "software testing"], "unit testing": ["unit testing"],
    "ci/cd": ["ci/cd", "continuous integration", "continuous deployment"],
    "oop": ["oop", "object oriented programming", "object-oriented programming"],
    "data structures": ["data structures", "data structure"], "algorithms": ["algorithms", "algorithm"],
    "c++": ["c++"], "c#": ["c#"], "computer networks": ["computer networks", "networking"],
    "operating systems": ["operating systems", "operating system"],
    "tally": ["tally", "tally erp", "tally prime"], "accounting": ["accounting", "bookkeeping"],
    "billing": ["billing", "invoicing"], "data entry": ["data entry", "data-entry"],
    "customer service": ["customer service", "customer support"]
}

GENERIC_TERMS = set("""
job jobs fresher freshers candidate candidates role position company work working
required requirement requirements responsibility responsibilities description
apply application good excellent strong ability knowledge experience years year
non it india immediate joiner preferred must should will can able looking team
including developer junior senior position opportunity enthusiastic welcome join
basic understanding skills skill
""".split())

SECTION_PATTERNS = {
    "Contact details": [r"@", r"\b\d{10}\b"],
    "Professional summary": [r"professional summary", r"summary", r"objective"],
    "Technical skills": [r"technical skills", r"skills", r"technologies"],
    "Projects": [r"projects", r"project experience"],
    "Work experience": [r"work experience", r"professional experience", r"internship", r"employment"],
    "Education": [r"education", r"academic"],
}

ROLE_SKILLS = {
    "Junior Python Developer": ["python", "flask", "django", "sql", "rest api", "git", "oop", "testing"],
    "Data Analyst": ["python", "sql", "excel", "pandas", "numpy", "power bi", "tableau", "data analysis"],
    "Machine Learning Intern": ["python", "machine learning", "scikit-learn", "pandas", "numpy", "statistics", "tensorflow"],
    "Full Stack Developer": ["python", "javascript", "html", "css", "react", "sql", "rest api", "git"],
}

def clean_text(text):
    text = (text or "").lower().replace("&", " and ")
    text = re.sub(r"[^a-z0-9+#./\s-]", " ", text)
    return re.sub(r"\s+", " ", text).strip()

def contains_phrase(text, phrase):
    phrase = clean_text(phrase).strip()
    if not phrase:
        return False
    if phrase in {"c++", "c#"}:
        return bool(re.search(r"(?<![a-z0-9])" + re.escape(phrase) + r"(?![a-z0-9])", text))
    return bool(re.search(r"(?<![a-z0-9])" + re.escape(phrase) + r"(?![a-z0-9])", text))

def extract_skills(text):
    normalized = " " + clean_text(text) + " "
    return sorted(k for k, aliases in SKILL_ALIASES.items()
                  if any(contains_phrase(normalized, alias) for alias in aliases))

def tfidf_similarity(resume, job):
    parts = []
    for analyzer, ngram in [("word", (1, 2)), ("char_wb", (3, 5))]:
        vec = TfidfVectorizer(stop_words="english" if analyzer == "word" else None,
                              analyzer=analyzer, ngram_range=ngram, max_features=12000,
                              sublinear_tf=True)
        matrix = vec.fit_transform([resume, job])
        parts.append(float(cosine_similarity(matrix[0:1], matrix[1:2])[0][0]))
    return (0.75 * parts[0] + 0.25 * parts[1]) * 100

def semantic_similarity(resume, job):
    """Use Sentence Transformers when installed; otherwise fall back to TF-IDF."""
    try:
        from sentence_transformers import SentenceTransformer
        model_name = "all-MiniLM-L6-v2"
        model = SentenceTransformer(model_name)
        embeddings = model.encode([resume, job], normalize_embeddings=True)
        score = float((embeddings[0] @ embeddings[1]) * 100)
        return round(max(0.0, min(100.0, score)), 1), "Sentence Transformers (all-MiniLM-L6-v2)"
    except Exception:
        return round(tfidf_similarity(resume, job), 1), "TF-IDF fallback (install sentence-transformers for semantic embeddings)"

def extract_keywords(job, limit=20):
    tokens = re.findall(r"[a-z][a-z0-9+#-]{2,}", clean_text(job))
    tokens = [t for t in tokens if t not in ENGLISH_STOP_WORDS and t not in GENERIC_TERMS]
    counts = Counter(tokens)
    return [word for word, _ in counts.most_common(limit)]

def keyword_coverage(resume, job):
    keywords = extract_keywords(job, 25)
    present = [word for word in keywords if contains_phrase(clean_text(resume), word)]
    score = round(len(present) / len(keywords) * 100, 1) if keywords else None
    return score, keywords, present

def section_analysis(resume_text):
    text = clean_text(resume_text)
    found = []
    missing = []
    for section, patterns in SECTION_PATTERNS.items():
        if any(re.search(p, text) for p in patterns):
            found.append(section)
        else:
            missing.append(section)
    # Contact details is present if either email or a 10-digit phone appears.
    return found, missing

def recommend_roles(resume_skills):
    skills = set(resume_skills)
    scored = []
    for role, required in ROLE_SKILLS.items():
        overlap = sorted(skills.intersection(required))
        pct = round(len(overlap) / len(required) * 100)
        scored.append({"role": role, "score": pct, "matched": overlap,
                       "missing": sorted(set(required) - skills)})
    return sorted(scored, key=lambda x: x["score"], reverse=True)

def analyze_resume(resume_text, job_description):
    resume = clean_text(resume_text)
    job = clean_text(job_description)
    if len(resume) < 40:
        raise ValueError("Resume text is too short or could not be extracted. Use a text-based PDF/DOCX.")
    if len(job) < 60:
        raise ValueError("Please paste the complete job description (at least 60 characters).")

    resume_skills, job_skills = extract_skills(resume), extract_skills(job)
    matched = sorted(set(resume_skills) & set(job_skills))
    missing = sorted(set(job_skills) - set(resume_skills))
    skill_score = round(len(matched) / len(set(job_skills)) * 100, 1) if job_skills else None

    semantic_score, semantic_method = semantic_similarity(resume, job)
    keyword_score, keywords, present = keyword_coverage(resume, job)
    components, weights = [semantic_score], [0.30]
    if skill_score is not None:
        components.append(skill_score); weights.append(0.50)
    if keyword_score is not None:
        components.append(keyword_score); weights.append(0.20)
    overall = round(sum(v*w for v, w in zip(components, weights)) / sum(weights))

    found_sections, missing_sections = section_analysis(resume_text)
    suggestions = []
    if missing:
        suggestions.append("If you genuinely have these skills, show evidence in projects or experience: " + ", ".join(missing[:12]) + ".")
    if semantic_score < 30:
        suggestions.append("The resume and job post still have low semantic similarity. Add truthful, specific examples that connect your project work to the job responsibilities.")
    if "Projects" in missing_sections:
        suggestions.append("Add a clearly labelled Projects section with your role, tools used and measurable outcomes.")
    if "Professional summary" in missing_sections:
        suggestions.append("Add a short Professional Summary tailored to the target role.")
    if "Contact details" in missing_sections:
        suggestions.append("Check that your email address and phone number are visible in the resume text.")
    if not suggestions:
        suggestions.append("Good initial alignment. Add measurable achievements and evidence for each important skill.")

    return {
        "overall_score": overall, "semantic_score": semantic_score,
        "skill_score": skill_score, "keyword_score": keyword_score,
        "semantic_method": semantic_method,
        "resume_skills": resume_skills, "job_skills": job_skills,
        "matched_skills": matched, "missing_skills": missing,
        "important_keywords": keywords, "present_keywords": present,
        "found_sections": found_sections, "missing_sections": missing_sections,
        "role_recommendations": recommend_roles(resume_skills),
        "suggestions": suggestions, "resume_characters": len(resume),
        "job_characters": len(job),
        "analysis_note": "Scores are estimates for decision support, not an official ATS score or a hiring prediction."
    }
