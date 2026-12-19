"""HireSmart AI core logic: database, resume text extraction and baseline TF-IDF matching."""
import hashlib
import hmac
import io
import os
import re
import sqlite3
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

DB = Path(os.environ.get("HIRESMART_DB", Path(__file__).with_name("hiresmart.db")))
STAGES = ["Received", "Under Review", "Shortlisted", "Interview", "On Hold", "Not Selected", "Hired"]
DECISION_STAGES = {"Not Selected", "Hired"}  # recruiter decisions, need explicit confirmation in the UI
JOB_STATUS = ["Draft", "Open", "On Hold", "Closed"]
EMP_TYPES = ["", "Full-time", "Part-time", "Contract", "Internship"]
MAX_MB = 5
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]{2,}$")
SKILLS = ["python", "java", "javascript", "typescript", "c++", "c#", "sql", "mysql", "postgresql", "sqlite",
          "mongodb", "html", "css", "react", "angular", "node.js", "django", "flask", "fastapi", "streamlit",
          "pandas", "numpy", "scikit-learn", "tensorflow", "pytorch", "machine learning", "deep learning", "nlp",
          "data analysis", "data visualization", "excel", "power bi", "tableau", "git", "github", "docker",
          "kubernetes", "aws", "azure", "linux", "rest api", "communication", "teamwork", "leadership",
          "problem solving", "project management", "agile", "scrum", "testing", "ui/ux"]

SCHEMA = """
CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT UNIQUE NOT NULL,
  pw_hash TEXT NOT NULL, salt TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS jobs(id INTEGER PRIMARY KEY, owner_id INTEGER NOT NULL REFERENCES users(id),
  title TEXT NOT NULL, department TEXT, description TEXT, required TEXT, preferred TEXT, emp_type TEXT,
  location TEXT, status TEXT NOT NULL DEFAULT 'Draft', interview_q TEXT, created TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS applications(id INTEGER PRIMARY KEY, job_id INTEGER NOT NULL REFERENCES jobs(id) ON DELETE CASCADE,
  name TEXT NOT NULL, email TEXT, filename TEXT, resume_text TEXT NOT NULL, stage TEXT NOT NULL DEFAULT 'Received',
  notes TEXT, created TEXT DEFAULT CURRENT_TIMESTAMP);
"""


def _conn():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    c.execute("PRAGMA foreign_keys=ON")
    return c


def init():
    c = _conn()
    try:
        with c:
            c.executescript(SCHEMA)
    finally:
        c.close()


def _rows(sql, args=()):
    c = _conn()
    try:
        return [dict(r) for r in c.execute(sql, args).fetchall()]
    finally:
        c.close()


def _run(sql, args=()):
    c = _conn()
    try:
        with c:
            return c.execute(sql, args).lastrowid
    finally:
        c.close()


# ---------- recruiter accounts ----------
def _hash(pw, salt):
    return hashlib.pbkdf2_hmac("sha256", pw.encode(), salt, 200_000).hex()


def register(name, email, pw):
    email = email.strip().lower()
    if not name.strip() or not EMAIL_RE.match(email):
        return None, "Enter your name and a valid email."
    if len(pw) < 8:
        return None, "Password must be at least 8 characters."
    if _rows("SELECT 1 FROM users WHERE email=?", (email,)):
        return None, "This email is already registered."
    salt = os.urandom(16)
    uid = _run("INSERT INTO users(name,email,pw_hash,salt) VALUES(?,?,?,?)", (name.strip(), email, _hash(pw, salt), salt.hex()))
    return uid, None


def login(email, pw):
    r = _rows("SELECT * FROM users WHERE email=?", (email.strip().lower(),))
    if r and hmac.compare_digest(r[0]["pw_hash"], _hash(pw, bytes.fromhex(r[0]["salt"]))):
        return {"id": r[0]["id"], "name": r[0]["name"], "email": r[0]["email"]}
    return None


# ---------- jobs (every query is scoped to the signed-in owner) ----------
def jobs(owner):
    return _rows("SELECT * FROM jobs WHERE owner_id=? ORDER BY id DESC", (owner,))


def job(owner, jid):
    r = _rows("SELECT * FROM jobs WHERE id=? AND owner_id=?", (jid, owner))
    return r[0] if r else None


def save_job(owner, jid, f):
    cols = ("title", "department", "description", "required", "preferred", "emp_type", "location", "status")
    vals = [f.get(k, "") for k in cols]
    if jid:
        if not job(owner, jid):
            raise PermissionError("Job not found.")
        _run("UPDATE jobs SET " + ",".join(c + "=?" for c in cols) + " WHERE id=? AND owner_id=?", (*vals, jid, owner))
        return jid
    return _run("INSERT INTO jobs(owner_id," + ",".join(cols) + ") VALUES(?" + ",?" * len(cols) + ")", (owner, *vals))


def save_questions(owner, jid, text):
    if not job(owner, jid):
        raise PermissionError("Job not found.")
    _run("UPDATE jobs SET interview_q=? WHERE id=? AND owner_id=?", (text, jid, owner))


# ---------- applications ----------
def add_application(owner, jid, name, email, filename, text):
    if not job(owner, jid):
        raise PermissionError("Job not found.")
    return _run("INSERT INTO applications(job_id,name,email,filename,resume_text) VALUES(?,?,?,?,?)",
                (jid, name.strip() or "Unnamed candidate", email.strip(), filename, text))


def applications(owner, jid):
    return _rows("SELECT a.* FROM applications a JOIN jobs j ON j.id=a.job_id WHERE a.job_id=? AND j.owner_id=? ORDER BY a.id", (jid, owner))


def update_application(owner, aid, stage, notes):
    if stage not in STAGES:
        raise ValueError("Unknown stage.")
    _run("UPDATE applications SET stage=?,notes=? WHERE id=? AND job_id IN (SELECT id FROM jobs WHERE owner_id=?)", (stage, notes, aid, owner))


def dashboard(owner):
    active = _rows("SELECT COUNT(*) n FROM jobs WHERE owner_id=? AND status='Open'", (owner,))[0]["n"]
    per_job = _rows("SELECT j.title, j.status, COUNT(a.id) applications FROM jobs j LEFT JOIN applications a ON a.job_id=j.id "
                    "WHERE j.owner_id=? GROUP BY j.id ORDER BY j.id DESC", (owner,))
    counts = {r["stage"]: r["n"] for r in _rows("SELECT a.stage, COUNT(*) n FROM applications a JOIN jobs j ON j.id=a.job_id "
                                                "WHERE j.owner_id=? GROUP BY a.stage", (owner,))}
    return {"active_jobs": active, "per_job": per_job, "by_stage": {s: counts.get(s, 0) for s in STAGES}}


# ---------- resume text extraction ----------
def extract_text(filename, data):
    ext = Path(filename).suffix.lower()
    if ext not in (".txt", ".pdf", ".docx"):
        raise ValueError(f'Unsupported file type "{ext}". Use TXT, text-based PDF or DOCX.')
    if len(data) > MAX_MB * 1024 * 1024:
        raise ValueError(f"The file is larger than {MAX_MB} MB.")
    try:
        if ext == ".txt":
            text = data.decode("utf-8", errors="ignore")
        elif ext == ".pdf":
            from pypdf import PdfReader
            text = "\n".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(data)).pages)
        else:
            from docx import Document
            d = Document(io.BytesIO(data))
            text = "\n".join([p.text for p in d.paragraphs] + [c.text for t in d.tables for r in t.rows for c in r.cells])
    except Exception as e:
        raise ValueError("The file could not be read. It may be corrupted or password-protected.") from e
    text = re.sub(r"[ \t]+", " ", text).strip()
    if len(text) < 30:
        raise ValueError("No readable text found. The file may be empty or a scanned image.")
    return text


# ---------- baseline matching ----------
def parse_terms(s):
    return [t.strip() for t in re.split(r"[,\n;]", s or "") if t.strip()]


def has_term(term, text):
    return re.search(r"(?<![\w+#])" + re.escape(term) + r"(?![\w+#])", text, re.I) is not None


def suggest_skills(text):
    return [s for s in SKILLS if has_term(s, text or "")]


def evidence(term, text):
    for sent in re.split(r"(?<=[.!?])\s+|\n+", text):
        if has_term(term, sent):
            return sent.strip()[:220]
    return None


def match(job_row, resume_text):
    """Baseline TF-IDF text-similarity indicator plus term evidence. It never decides anything."""
    job_text = " ".join([job_row["title"] or "", job_row["description"] or "", job_row["required"] or "", job_row["preferred"] or ""])
    sim = 0.0
    try:
        m = TfidfVectorizer(stop_words="english", ngram_range=(1, 2)).fit_transform([job_text, resume_text])
        sim = float(cosine_similarity(m[0], m[1])[0, 0])
    except ValueError:
        pass
    res = lambda terms: [{"term": t, "found": has_term(t, resume_text), "evidence": evidence(t, resume_text)} for t in terms]
    return {"similarity": round(sim * 100, 1), "required": res(parse_terms(job_row["required"])), "preferred": res(parse_terms(job_row["preferred"]))}


def interview_questions(job_row):
    q = [f"Technical: Describe a project where you used {t}. What was your role and what was the outcome?" for t in parse_terms(job_row["required"])[:6]]
    q += ["Behavioural: Tell me about a time you had to learn something new quickly to deliver your work.",
          "Behavioural: Describe a disagreement with a teammate and how you resolved it.",
          f'Role: Why are you interested in the {job_row["title"]} role, and what do you want to achieve in your first 90 days?']
    return "\n".join(q)
