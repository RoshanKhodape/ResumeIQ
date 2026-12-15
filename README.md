# ResumeIQ V3 — AI Resume Analyzer

## Features
- PDF, DOCX and TXT resume extraction
- Curated skill extraction with aliases
- Semantic matching using Sentence Transformers (`all-MiniLM-L6-v2`) when available
- TF-IDF word/character similarity fallback
- Job keyword coverage and potential skill gaps
- Resume section checks
- Suggested job-role matching
- SQLite analysis history
- Downloadable PDF analysis report

## Windows PowerShell setup
Run these commands from the folder containing `app.py`:

```powershell
py -3.10 -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python app.py
```

If activation is blocked:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

Open http://127.0.0.1:5000

## Semantic model note
The first analysis that uses Sentence Transformers may download `all-MiniLM-L6-v2` from the model host and can take several minutes. Internet access is needed for the first download. If the package/model is unavailable, the app automatically uses TF-IDF word and character similarity and shows that method in the report.

For a lighter install without semantic embeddings, remove `sentence-transformers` from requirements.txt and reinstall requirements; TF-IDF fallback remains available.

## Limitations and privacy
- Scanned/image-only PDFs are not OCR processed.
- Scores are heuristic estimates, not an employer's official ATS score or a hiring prediction.
- Skill extraction uses a curated dictionary; extend `SKILL_ALIASES` for new domains.
- Uploaded files are stored in `uploads/`. Remove them when no longer needed.
- This development build uses Flask debug mode. Before public deployment, turn debug off, set a strong secret key, add authentication, CSRF protection, rate limiting, secure upload isolation and a production WSGI server.
