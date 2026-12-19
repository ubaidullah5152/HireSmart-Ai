# HiringSmart-Ai: AI Hiring Process Management System
AI Hiring Process Management System. Recruiters create jobs, upload resumes, inspect extracted text, review job-related match evidence and track application stages. Humans make every decision.

## Run
```bash
pip install -r requirements.txt
streamlit run app.py
```
Register a recruiter account, create a job (see `samples/job_python_developer.txt`), upload the sample resumes, then open "Review candidates". Checks: `python test_core.py` (logic), `python test_ui.py` (UI components and HTML escaping) and `python test_app.py` (UI flow). Deployment: `DEPLOY.md`. Demo: `DEMO_SCRIPT.md`.

## What is built (PRD section 7)
| PRD feature | Where |
|---|---|
| Recruiter account access | Register / sign in / sign out; salted PBKDF2 password hashes; every query scoped to the owner |
| Job description workspace | Jobs page: required and preferred skills, status Draft/Open/On Hold/Closed |
| Resume upload and parsing | TXT, text-based PDF, DOCX; type and 5 MB validation; editable text preview; clear errors |
| Screening and matching results | Baseline TF-IDF text-similarity indicator, terms found and not found with resume evidence |
| Interview question suggestions | Draft questions from required skills; editable, saveable, downloadable |
| Application tracking | 7 stages and notes; "Not Selected" and "Hired" need an explicit decision confirmation |
| Basic dashboard | Active jobs, applications per job, awaiting review, counts by stage |

## Responsible AI
No automatic rejection or selection. No protected or sensitive traits are used: matching only reads the job text and resume text. A missing term is shown as "verify manually". Use synthetic or consented resumes only.

## Status and limits
MVP starter implementation. Still to do before public release: test PDF/DOCX files from real-world layouts, verify explanations, review privacy and security controls (access control, retention, deletion, secrets) and deploy (Streamlit Community Cloud proposed). SQLite is for the local prototype only.

## Design system (v2 redesign)
Dark, glass-style interface with an aurora background, Bricolage Grotesque + Inter typography, violet-to-cyan accent and stage colours.
- `ui.py` holds the theme CSS and all HTML components (hero, KPI cards, pipeline, candidate rows, similarity ring, evidence list, stage track, empty states). All user text is HTML-escaped.
- `.streamlit/config.toml` sets the base theme. `app.py` contains page logic only.
- Motion: staggered page entrance and page transition (keyed containers), count-up KPIs, animated ring and bars, scroll-reveal where the browser supports it, loading bar while the app reruns. Everything is disabled under `prefers-reduced-motion`.
- Responsive: KPI grid and rows reflow at 1000 px and 700 px; Streamlit stacks columns on phones.
- Added: sign-in lockout after 5 failed attempts (30 s), confirm-password and stricter email check, duplicate-file warning, candidate CSV export, interview draft reset, spinners and success/error states.
