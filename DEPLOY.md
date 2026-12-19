# Deploying HiringSmart-Ai (Streamlit Community Cloud, proposed hosting)

Only deploy after the checks below. Never put real resumes, passwords or secrets in the repository.

## 1. Before you deploy
- `python test_core.py` and `python test_app.py` both pass.
- Repository contains only code and synthetic samples (`.gitignore` already excludes the database and secrets).
- Public repo = anyone can read it. Use synthetic or consented resumes only, also during the demo.

## 2. Put the code on GitHub
1. Create a new public repository (for example `hiresmart-ai`).
2. Upload all files from this folder (keep `app.py` and `requirements.txt` in the repo root), or:
   ```bash
   git init && git add . && git commit -m "HireSmart AI MVP"
   git branch -M main && git remote add origin <your-repo-url> && git push -u origin main
   ```

## 3. Deploy
1. Go to share.streamlit.io and sign in with GitHub.
2. Click "Create app", choose the repository, branch `main` and main file `app.py`, then click "Deploy".
3. Wait for the build, open the app link, register a recruiter account and run the demo flow (see `DEMO_SCRIPT.md`).

## 4. Known limits of this deployment
- SQLite is a local prototype store. On Community Cloud its data can be lost when the app restarts, so create demo data right before presenting. A secure production database is a later requirement.
- No authentication beyond the built-in accounts, no retention or deletion rules yet: these are required before any real use.

## 5. Submission checklist (PRD 13.6)
Enter a link only when the asset really exists and opens: code (GitHub), PRD (share link), working app (deployed link), slides (share link), presentation video (recording link). Do not submit placeholder URLs.
