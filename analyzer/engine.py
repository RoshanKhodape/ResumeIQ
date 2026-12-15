
import re
from collections import Counter

from sklearn.feature_extraction.text import (
    TfidfVectorizer,
    ENGLISH_STOP_WORDS
)
from sklearn.metrics.pairwise import cosine_similarity


# ==========================================
# 1. SKILL DATABASE
# ==========================================

SKILL_ALIASES = {

    "python": ["python", "python programming"],
    "java": ["java", "core java"],
    "javascript": ["javascript", "js"],
    "sql": ["sql", "structured query language"],
    "mysql": ["mysql"],
    "sqlite": ["sqlite"],
    "postgresql": ["postgresql", "postgres"],

    "flask": ["flask"],
    "django": ["django"],
    "fastapi": ["fastapi"],

    "rest api": ["rest api", "restful api", "rest apis"],

    "html": ["html", "html5"],
    "css": ["css", "css3"],
    "bootstrap": ["bootstrap"],
    "react": ["react", "reactjs"],

    "git": ["git"],
    "github": ["github"],
    "docker": ["docker"],
    "aws": ["aws"],
    "azure": ["azure"],

    "pandas": ["pandas"],
    "numpy": ["numpy"],

    "machine learning": ["machine learning"],
    "deep learning": ["deep learning"],
    "scikit-learn": ["scikit-learn", "sklearn"],
    "tensorflow": ["tensorflow"],
    "pytorch": ["pytorch"],
    "nlp": ["nlp", "natural language processing"],

    "oop": [
        "oop",
        "object oriented programming",
        "object-oriented programming"
    ],

    "data structures": ["data structures", "data structure"],
    "algorithms": ["algorithms", "algorithm"],

    "testing": ["testing", "software testing"],
    "unit testing": ["unit testing"],

    "excel": ["excel", "ms excel"],
    "power bi": ["power bi", "powerbi"],
    "tableau": ["tableau"],

    "linux": ["linux"],
    "communication": ["communication"],
    "teamwork": ["teamwork", "collaboration"],
    "data analysis": ["data analysis", "data analytics"],

    "c++": ["c++"],
    "c#": ["c#"]

}


# ==========================================
# 2. GENERIC WORD FILTER
# ==========================================

GENERIC_WORDS = {
    "job", "jobs",
    "fresher", "freshers", "fresh",
    "graduate", "graduates",
    "candidate", "candidates",
    "encouraged", "welcome",
    "eligible", "eligibility",
    "application", "apply",
    "opportunity", "opportunities",
    "position", "positions",
    "role", "roles",
    "company", "companies",
    "organization", "organizations",
    "title", "description",
    "developer", "developers",
    "responsibility", "responsibilities",
    "requirement", "requirements",
    "required", "preferred",
    "qualification", "qualifications",
    "equivalent", "degree",
    "experience", "years", "year",
    "knowledge", "understanding",
    "ability", "abilities",
    "good", "strong", "excellent",
    "basic", "familiarity",
    "familiar", "proficient",
    "enthusiastic", "passionate",
    "looking", "join", "joining",
    "team", "teams",
    "work", "working",
    "include", "including",
    "must", "should", "will",
    "responsible", "develop",
    "maintain", "participate",
    "support", "help",
    "etc", "using", "use",
    "new", "various", "related",
    "across", "within"
}



# ==========================================
# 3. TEXT CLEANING
# ==========================================

def clean_text(text):

    text = (text or "").lower()

    text = re.sub(
        r"[^a-z0-9+#./\s-]",
        " ",
        text
    )

    text = re.sub(
        r"\s+",
        " ",
        text
    )

    return text.strip()


# ==========================================
# 4. PHRASE DETECTION
# ==========================================

def contains_phrase(text, phrase):

    phrase = clean_text(phrase)

    if not phrase:
        return False

    pattern = (
        r"(?<![a-z0-9])"
        + re.escape(phrase)
        + r"(?![a-z0-9])"
    )

    return bool(
        re.search(pattern, text)
    )


# ==========================================
# 5. SKILL EXTRACTION
# ==========================================

def extract_skills(text):

    normalized = clean_text(text)

    found = []

    for skill, aliases in SKILL_ALIASES.items():

        for alias in aliases:

            if contains_phrase(normalized, alias):

                found.append(skill)

                break

    return sorted(set(found))


# ==========================================
# 6. SEMANTIC MATCHING
# ==========================================

def semantic_similarity(resume, job):

    try:

        from sentence_transformers import SentenceTransformer

        model = SentenceTransformer(
            "all-MiniLM-L6-v2"
        )

        embeddings = model.encode(
            [resume, job],
            normalize_embeddings=True
        )

        score = float(
            embeddings[0] @ embeddings[1]
        ) * 100

        score = max(
            0,
            min(100, score)
        )

        return round(score, 1), (
            "Sentence Transformers (all-MiniLM-L6-v2)"
        )

    except Exception:

        vectorizer = TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 2),
            max_features=10000,
            sublinear_tf=True
        )

        matrix = vectorizer.fit_transform(
            [resume, job]
        )

        score = cosine_similarity(
            matrix[0:1],
            matrix[1:2]
        )[0][0] * 100

        return round(score, 1), "TF-IDF Fallback"


# ==========================================
# 7. REQUIRED / OPTIONAL SKILL CLASSIFICATION
# ==========================================

def classify_skills(job_description):

    text = clean_text(job_description)

    required = []
    optional = []

    optional_words = [
        "preferred",
        "nice to have",
        "good to have",
        "bonus",
        "optional",
        "advantage",
        "desirable"
    ]

    for skill in extract_skills(text):

        aliases = SKILL_ALIASES[skill]

        position = -1

        for alias in aliases:

            position = text.find(
                clean_text(alias)
            )

            if position >= 0:
                break

        if position < 0:
            continue

        context = text[
            max(0, position - 100):
            position + len(skill) + 100
        ]

        is_optional = any(
            word in context
            for word in optional_words
        )

        if is_optional:

            optional.append(skill)

        else:

            required.append(skill)

    return (
        sorted(set(required)),
        sorted(set(optional))
    )


# ==========================================
# 8. KEYWORD EXTRACTION
# ==========================================


# ==========================================
# ADVANCED KEYWORD EXTRACTION
# ==========================================

def extract_keywords(text):

    normalized = clean_text(text)

    if not normalized:
        return []

    # Token extraction

    words = re.findall(
        r"[a-z][a-z0-9+#.-]{1,}",
        normalized
    )

    stop_words = (
        set(ENGLISH_STOP_WORDS)
        | GENERIC_WORDS
    )

    # Remove generic and meaningless words

    filtered_words = [

        word for word in words

        if word not in stop_words

        and len(word) >= 2

        and not word.isdigit()

    ]

    # Count keyword frequency

    keyword_counts = Counter(
        filtered_words
    )

    # Extract recognized technical skills

    technical_skills = extract_skills(
        normalized
    )

    # Prioritize multi-word technical skills

    important_phrases = [

        skill for skill in technical_skills

        if " " in skill

    ]

    # Add recognized single-word skills

    single_skills = [

        skill for skill in technical_skills

        if " " not in skill

    ]

    # Rank remaining meaningful keywords

    ranked_keywords = [

        word

        for word, count in keyword_counts.most_common(30)

        if word not in GENERIC_WORDS

    ]

    # Combine and remove duplicates

    final_keywords = list(
        dict.fromkeys(
            important_phrases
            + single_skills
            + ranked_keywords
        )
    )

    return final_keywords[:20]

# ==========================================
# 9. TARGET JOB ROLE DETECTION
# ==========================================

def detect_target_role(job):

    text = clean_text(job)

    roles = {

        "Junior Python Developer": [
            "python developer",
            "junior python developer",
            "python programmer"
        ],

        "Full Stack Developer": [
            "full stack developer",
            "fullstack developer"
        ],

        "Data Analyst": [
            "data analyst",
            "business analyst"
        ],

        "Machine Learning Intern": [
            "machine learning intern",
            "ml intern",
            "machine learning engineer"
        ]

    }

    for role, keywords in roles.items():

        for keyword in keywords:

            if contains_phrase(text, keyword):

                return role

    return None


# ==========================================
# 10. JOB ROLE RECOMMENDATION
# ==========================================

ROLE_SKILLS = {

    "Junior Python Developer": [
        "python",
        "flask",
        "django",
        "sql",
        "rest api",
        "git",
        "oop",
        "testing"
    ],

    "Full Stack Developer": [
        "python",
        "javascript",
        "html",
        "css",
        "react",
        "sql",
        "rest api",
        "git"
    ],

    "Data Analyst": [
        "python",
        "sql",
        "excel",
        "pandas",
        "numpy",
        "power bi",
        "tableau",
        "data analysis"
    ],

    "Machine Learning Intern": [
        "python",
        "machine learning",
        "scikit-learn",
        "pandas",
        "numpy",
        "tensorflow"
    ]

}


def recommend_roles(resume_skills, job_description):

    target = detect_target_role(
        job_description
    )

    recommendations = []

    for role, required in ROLE_SKILLS.items():

        matched = sorted(
            set(resume_skills) & set(required)
        )

        score = round(
            len(matched) / len(required) * 100
        )

        recommendations.append({

            "role": role,

            "score": score,

            "matched": matched,

            "missing": sorted(
                set(required) - set(resume_skills)
            ),

            "target_role": role == target

        })

    recommendations.sort(
        key=lambda x: (
            x["target_role"],
            x["score"]
        ),
        reverse=True
    )

    return recommendations


# ==========================================
# 11. RESUME SECTION DETECTION
# ==========================================

def detect_resume_sections(resume_text):

    raw_resume = resume_text or ""

    resume = clean_text(raw_resume)

    sections = {

        "Professional Summary": (
            "summary" in resume
            or "objective" in resume
        ),

        "Technical Skills": (
            "technical skills" in resume
            or "skills" in resume
        ),

        "Projects": (
            "projects" in resume
            or "project experience" in resume
        ),

        "Education": (
            "education" in resume
            or "academic qualifications" in resume
        ),

        "Contact Details": (
            bool(re.search(
                r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
                raw_resume
            ))
            or bool(re.search(
                r"(?:\+91[\s-]?)?[6-9]\d{9}",
                raw_resume
            ))
        )

    }

    found_sections = [
        name
        for name, found in sections.items()
        if found
    ]

    missing_sections = [
        name
        for name, found in sections.items()
        if not found
    ]

    # Fresher-friendly experience detection

    if re.search(
        r"\b(work experience|professional experience|internship|employment)\b",
        resume
    ):

        found_sections.append(
            "Work Experience / Internship"
        )

    elif sections["Projects"]:

        found_sections.append(
            "Projects-based Experience"
        )

    # Work experience is not mandatory for freshers.

    return found_sections, missing_sections


# ==========================================
# 12. KEYWORD COVERAGE
# ==========================================

def calculate_keyword_coverage(
    resume,
    job_description
):

    keywords = extract_keywords(
        job_description
    )

    matched_keywords = [
        word
        for word in keywords
        if contains_phrase(resume, word)
    ]

    score = (

        round(
            len(matched_keywords)
            / len(keywords) * 100,
            1
        )

        if keywords else None

    )

    return (
        score,
        keywords,
        matched_keywords
    )


# ==========================================
# 13. MAIN RESUME ANALYSIS ENGINE
# ==========================================

def analyze_resume(resume_text, job_description):

    resume = clean_text(
        resume_text
    )

    job = clean_text(
        job_description
    )

    # Validate input

    if len(resume) < 40:

        raise ValueError(
            "Resume text is too short or unreadable."
        )

    if len(job) < 60:

        raise ValueError(
            "Please enter a complete job description."
        )

    # --------------------------------------
    # Extract Resume Skills
    # --------------------------------------

    resume_skills = extract_skills(
        resume
    )

    # --------------------------------------
    # Extract Job Skills
    # --------------------------------------

    required_skills, optional_skills = classify_skills(
        job_description
    )

    # --------------------------------------
    # Required Skill Matching
    # --------------------------------------

    matched_skills = sorted(
        set(resume_skills) & set(required_skills)
    )

    missing_skills = sorted(
        set(required_skills) - set(resume_skills)
    )

    # --------------------------------------
    # Optional Skill Matching
    # --------------------------------------

    optional_matched = sorted(
        set(resume_skills) & set(optional_skills)
    )

    optional_missing = sorted(
        set(optional_skills) - set(resume_skills)
    )

    # --------------------------------------
    # Skill Match Score
    # --------------------------------------

    skill_score = (

        round(
            len(matched_skills)
            / len(required_skills) * 100,
            1
        )

        if required_skills else None

    )

    # --------------------------------------
    # Semantic Similarity
    # --------------------------------------

    semantic_score, method = semantic_similarity(
        resume,
        job
    )

    # --------------------------------------
    # Keyword Analysis
    # --------------------------------------

    (
        keyword_score,
        keywords,
        matched_keywords
    ) = calculate_keyword_coverage(
        resume,
        job_description
    )

    # --------------------------------------
    # Overall Weighted Score
    # --------------------------------------

    components = [
        (semantic_score, 0.30)
    ]

    if skill_score is not None:

        components.append(
            (skill_score, 0.50)
        )

    if keyword_score is not None:

        components.append(
            (keyword_score, 0.20)
        )

    overall_score = round(

        sum(
            value * weight
            for value, weight in components
        )

        /

        sum(
            weight
            for value, weight in components
        )

    )

    # --------------------------------------
    # Resume Section Analysis
    # --------------------------------------

    (
        found_sections,
        missing_sections
    ) = detect_resume_sections(
        resume_text
    )

    # --------------------------------------
    # Target Job Detection
    # --------------------------------------

    target_role = detect_target_role(
        job_description
    )

    # --------------------------------------
    # Job Role Recommendations
    # --------------------------------------

    role_recommendations = recommend_roles(
        resume_skills,
        job_description
    )

    # --------------------------------------
    # AI Improvement Suggestions
    # --------------------------------------

    suggestions = []

    if missing_skills:

        suggestions.append(
            "Develop and demonstrate these required skills through "
            "projects, coursework or practical examples: "
            + ", ".join(missing_skills)
            + "."
        )

    if optional_missing:

        suggestions.append(
            "These preferred skills may improve your profile: "
            + ", ".join(optional_missing)
            + "."
        )

    if "Projects" in missing_sections:

        suggestions.append(
            "Add practical projects with technologies used, "
            "your contribution and measurable outcomes."
        )

    if "Professional Summary" in missing_sections:

        suggestions.append(
            "Add a short Professional Summary tailored to the target job."
        )

    if "Contact Details" in missing_sections:

        suggestions.append(
            "Add a clearly visible email address and phone number."
        )

    if semantic_score < 30:

        suggestions.append(
            "Improve the connection between your project descriptions "
            "and the job responsibilities using specific examples."
        )

    if not suggestions:

        suggestions.append(
            "Good initial alignment. Add measurable achievements "
            "and practical evidence for your important skills."
        )

    # --------------------------------------
    # Final Analysis Result
    # --------------------------------------

    return {

        "overall_score": overall_score,

        "skill_score": skill_score,

        "semantic_score": semantic_score,

        "keyword_score": keyword_score,

        "semantic_method": method,

        "resume_skills": resume_skills,

        "job_skills": sorted(
            set(required_skills + optional_skills)
        ),

        "required_skills": required_skills,

        "optional_skills": optional_skills,

        "matched_skills": matched_skills,

        "missing_skills": missing_skills,

        "optional_matched": optional_matched,

        "optional_missing": optional_missing,

        "important_keywords": keywords,

        "matched_keywords": matched_keywords,

        "found_sections": found_sections,

        "missing_sections": missing_sections,

        "target_role": target_role,

        "role_recommendations": role_recommendations,

        "suggestions": suggestions,

        "resume_characters": len(resume),

        "job_characters": len(job),

        "analysis_note": (
            "Scores are estimates for decision support. "
            "They are not an official ATS score or hiring prediction."
        )

    }
