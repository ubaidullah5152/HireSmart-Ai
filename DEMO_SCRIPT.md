# HiringSmart-Ai demo script (about 5 minutes)
Use only the synthetic files in `samples/`.

1. **Problem (30 s):** resumes, job requirements and interview progress live in separate emails and spreadsheets; manual comparison is slow and inconsistent.
2. **Register / sign in (20 s):** create a recruiter account. Point out that each recruiter sees only their own data.
3. **Job creation (60 s):** Jobs > "+ New job". Use `samples/job_python_developer.txt`. Required: Python, SQL, Git, Streamlit. Status: Open. Say that matching only uses criteria the recruiter confirms.
4. **Resume upload and text preview (60 s):** Upload resume > select both sample resumes. Show the extracted text preview and that it can be corrected. Save.
5. **Evidence review (90 s):** Review candidates > open Ayesha, then Bilal. Show terms found and not found with resume evidence. Read the warning: the similarity indicator is a TF-IDF text signal, not a measure of ability, and a missing term is not proof of a missing skill.
6. **Stage update (30 s):** set a stage and add a note. Show that "Hired" and "Not Selected" need the recruiter's own confirmation.
7. **Interview questions and dashboard (30 s):** show editable draft questions, then the dashboard counts.
8. **Close (20 s):** human control, no automatic rejection or selection, synthetic or consented data only. State the initial targets: at least 90% text extraction on a defined sample set, at least 90% workflow completion in test scenarios, 0 known critical demo defects. Be honest that this is an MVP starter and testing, privacy and security review are still pending.
