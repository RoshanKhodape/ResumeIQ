# ResumeIQ V4 – AI Resume Analyzer

**An AI-powered Resume Analysis and Job Matching System built using Python, Flask, NLP, Machine Learning and Sentence Transformers.**

ResumeIQ helps job seekers evaluate their resumes against job descriptions, identify skill gaps, analyze keywords and discover suitable job roles.

## 🚀 Features

- Resume upload and text extraction (PDF, DOCX, TXT)
- AI-powered resume and job description matching
- Semantic similarity using Sentence Transformers
- TF-IDF similarity fallback
- Required and preferred skill matching
- Missing skill identification
- Job keyword extraction and coverage analysis
- Resume section detection
- LinkedIn and GitHub URL detection
- Suggested job role recommendations
- AI-based resume improvement suggestions
- Downloadable professional PDF analysis report
- SQLite-based analysis history
- Premium dark-themed analysis dashboard

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web application framework |
| NLP | Resume text processing |
| Sentence Transformers | Semantic similarity |
| Scikit-learn | TF-IDF and ML utilities |
| PyPDF | PDF text extraction |
| python-docx | DOCX text extraction |
| SQLite | Database |
| HTML & CSS | Frontend |
| ReportLab | PDF report generation |

## 📸 Application Screenshots

Add your application screenshots inside the `screenshots/` folder.

Suggested screenshots:

- `screenshots/home.png`
- `screenshots/dashboard.png`
- `screenshots/pdf-report.png`

Then display them here:

### Home Page
![ResumeIQ Home](screenshots/home.png)

### Analysis Dashboard
![ResumeIQ Dashboard](screenshots/dashboard.png)

### PDF Analysis Report
![ResumeIQ PDF Report](screenshots/pdf-report.png)

## ⚙️ Installation & Setup

### 1. Clone Repository

```bash
git clone https://github.com/RoshanKhodape/ResumeIQ.git
```

### 2. Open Project Folder

```bash
cd ResumeIQ
```

### 3. Create Virtual Environment

```bash
py -3.10 -m venv venv
```

### 4. Activate Virtual Environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

If activation is blocked:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

### 5. Install Dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 6. Run Application

```bash
python app.py
```

### 7. Open Browser

```text
http://127.0.0.1:5000
```

## 🧠 AI Matching Method

ResumeIQ uses multiple analysis techniques:

1. Resume text extraction.
2. Technical skill identification.
3. Semantic similarity analysis.
4. TF-IDF fallback matching.
5. Keyword coverage calculation.
6. Missing skill detection.
7. Job role recommendations.

The Sentence Transformer model `all-MiniLM-L6-v2` is used when available. The application can fall back to TF-IDF similarity if semantic model loading is unavailable.

## 📂 Project Structure

```text
ResumeIQ/
│
├── analyzer/
│   ├── __init__.py
│   ├── analyzer.py
│   ├── engine.py
│   └── resume_parser.py
│
├── database/
│   ├── __init__.py
│   └── db.py
│
├── static/
│   └── style.css
│
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── result.html
│   └── history.html
│
├── screenshots/
│
├── app.py
├── requirements.txt
├── test_parser.py
├── .gitignore
└── README.md
```

## 🔒 Privacy & Security

- Uploaded resumes are processed by the application.
- Do not commit personal resumes, uploaded files, database files or secret credentials to GitHub.
- Configure a secure Flask secret key for deployment.
- Review your deployment configuration before using real candidate information.

## ⚠️ Disclaimer

ResumeIQ is a career decision-support tool. Its scores are heuristic estimates and are not official ATS scores, hiring predictions or guarantees of employment.

## 👨‍💻 Developer

**Roshan Khodape**

- LinkedIn: https://www.linkedin.com/in/roshan-khodape-718a252a6/
- GitHub: https://github.com/RoshanKhodape

---

⭐ If you find this project interesting, consider giving the repository a star!
