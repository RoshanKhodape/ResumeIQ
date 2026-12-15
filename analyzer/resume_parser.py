
import os
import re

from pypdf import PdfReader
from docx import Document


# =====================================
# 1. PDF TEXT EXTRACTION
# =====================================

def extract_pdf_text(file_path):

    try:

        reader = PdfReader(file_path)

        pages_text = []

        for page_number, page in enumerate(reader.pages, start=1):

            text = page.extract_text(
                extraction_mode="layout"
            )

            if text:

                pages_text.append(text)

        return "\n".join(pages_text)

    except Exception as error:

        raise ValueError(
            f"PDF extraction failed: {error}"
        )


# =====================================
# 2. DOCX TEXT EXTRACTION
# =====================================

def extract_docx_text(file_path):

    try:

        document = Document(file_path)

        content = []

        # Extract paragraphs

        for paragraph in document.paragraphs:

            text = paragraph.text.strip()

            if text:

                content.append(text)

        # Extract tables

        for table in document.tables:

            for row in table.rows:

                row_data = []

                for cell in row.cells:

                    cell_text = cell.text.strip()

                    if cell_text:

                        row_data.append(cell_text)

                if row_data:

                    content.append(
                        " | ".join(row_data)
                    )

        return "\n".join(content)

    except Exception as error:

        raise ValueError(
            f"DOCX extraction failed: {error}"
        )


# =====================================
# 3. TXT EXTRACTION
# =====================================

def extract_txt_text(file_path):

    try:

        with open(
            file_path,
            "r",
            encoding="utf-8",
            errors="ignore"
        ) as file:

            return file.read()

    except Exception as error:

        raise ValueError(
            f"TXT extraction failed: {error}"
        )


# =====================================
# 4. EMAIL EXTRACTION
# =====================================

def extract_email(text):

    pattern = r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"

    matches = re.findall(
        pattern,
        text
    )

    return list(set(matches))


# =====================================
# 5. PHONE NUMBER EXTRACTION
# =====================================

def extract_phone(text):

    pattern = r"(?:\+91[\s-]?)?[6-9]\d{9}\b"

    matches = re.findall(
        pattern,
        text
    )

    return list(set(matches))


# =====================================
# 6. LINKEDIN EXTRACTION
# =====================================

def extract_linkedin(text):

    pattern = r"(?:https?://)?(?:www\.)?linkedin\.com/in/[a-zA-Z0-9_-]+"

    matches = re.findall(
        pattern,
        text,
        re.IGNORECASE
    )

    return list(set(matches))


# =====================================
# 7. GITHUB EXTRACTION
# =====================================

def extract_github(text):

    pattern = r"(?:https?://)?(?:www\.)?github\.com/[a-zA-Z0-9_-]+"

    matches = re.findall(
        pattern,
        text,
        re.IGNORECASE
    )

    return list(set(matches))


# =====================================
# 8. RESUME SECTION DETECTION
# =====================================

def detect_sections(text):

    sections = {

        "Professional Summary": [
            "professional summary",
            "summary",
            "career objective",
            "objective"
        ],

        "Technical Skills": [
            "technical skills",
            "skills",
            "technical expertise"
        ],

        "Projects": [
            "projects",
            "project experience",
            "academic projects"
        ],

        "Work Experience": [
            "work experience",
            "professional experience",
            "employment history"
        ],

        "Education": [
            "education",
            "academic qualifications"
        ],

        "Certifications": [
            "certifications",
            "certificates"
        ],

        "Achievements": [
            "achievements",
            "accomplishments"
        ]

    }

    normalized = text.lower()

    detected = []

    for section, keywords in sections.items():

        for keyword in keywords:

            if keyword in normalized:

                detected.append(section)

                break

    return detected


# =====================================
# 9. MAIN RESUME EXTRACTION
# =====================================

def extract_text(file_path):

    if not os.path.exists(file_path):

        raise FileNotFoundError(
            "Resume file not found."
        )

    extension = os.path.splitext(
        file_path
    )[1].lower()

    if extension == ".pdf":

        text = extract_pdf_text(file_path)

    elif extension == ".docx":

        text = extract_docx_text(file_path)

    elif extension == ".txt":

        text = extract_txt_text(file_path)

    else:

        raise ValueError(
            "Only PDF, DOCX and TXT files are supported."
        )

    if not text or len(text.strip()) < 30:

        raise ValueError(
            "No readable resume text found. "
            "Scanned PDFs require OCR."
        )

    return text


# =====================================
# 10. COMPLETE RESUME PROFILE
# =====================================

def extract_resume_profile(file_path):

    text = extract_text(file_path)

    profile = {

        "full_text": text,

        "email": extract_email(text),

        "phone": extract_phone(text),

        "linkedin": extract_linkedin(text),

        "github": extract_github(text),

        "sections": detect_sections(text),

        "character_count": len(text),

        "word_count": len(text.split())

    }

    return profile
