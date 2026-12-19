"""HiringSmart-AI - Streamlit recruiter workspace (MVP prototype). Run: streamlit run app.py"""
import time
from pathlib import Path

import pandas as pd
import streamlit as st

import core
import ui

st.set_page_config(page_title="HiringSmart-AI | AI Hiring Process Management System", page_icon="🧭", layout="wide",
                   initial_sidebar_state="expanded",
                   menu_items={"About": "HiringSmart-Ai: AI Hiring Process Management System. Humans make every decision."})
core.init()
ui.inject()
AI_NOTE = ("This is a TF-IDF text-similarity indicator only. It is not a probability of job performance or suitability. "
           "A missing term does not prove that a candidate lacks a skill.")
MAX_TRIES, LOCK_SECONDS = 5, 30


def flash():
    if "flash" in st.session_state:
        st.success(st.session_state.pop("flash"), icon=":material/check_circle:")


def goto(page):
    st.session_state["nav"] = page


def auth():
    left, right = st.columns([1.15, 1], gap="large")
    with left:
        ui.md(ui.auth_landing())
    with right, st.container(key="authcard"):
        t1, t2 = st.tabs(["Sign in", "Create account"])
        with t1, st.form("login_form"):
            e = st.text_input("Email", key="li_e", placeholder="you@company.com")
            p = st.text_input("Password", type="password", key="li_p", placeholder="Your password")
            go = st.form_submit_button("Sign in", type="primary", width="stretch", icon=":material/login:")
        if go:
            wait = st.session_state.get("lock_until", 0) - time.time()
            if wait > 0:
                st.error(f"Too many attempts. Try again in {int(wait) + 1} seconds.")
            elif not e.strip() or not p:
                st.error("Enter your email and password.")
            else:
                with st.spinner("Signing you in..."):
                    u = core.login(e, p)
                if u:
                    st.session_state["fails"] = 0
                    st.session_state["user"] = u
                    st.rerun()
                st.session_state["fails"] = st.session_state.get("fails", 0) + 1
                if st.session_state["fails"] >= MAX_TRIES:
                    st.session_state.update(fails=0, lock_until=time.time() + LOCK_SECONDS)
                st.error("Incorrect email or password.")
        with t2, st.form("reg_form"):
            n = st.text_input("Full name", key="rg_n", placeholder="Jane Recruiter")
            e = st.text_input("Work email", key="rg_e", placeholder="you@company.com")
            p = st.text_input("Password (min. 8 characters)", type="password", key="rg_p")
            p2 = st.text_input("Confirm password", type="password", key="rg_p2")
            go = st.form_submit_button("Create account", type="primary", width="stretch", icon=":material/person_add:")
        if go:
            if p != p2:
                st.error("The two passwords do not match.")
            else:
                with st.spinner("Creating your workspace..."):
                    uid, err = core.register(n, e, p)
                if err:
                    st.error(err)
                else:
                    st.session_state["user"] = {"id": uid, "name": n.strip(), "email": e.strip().lower()}
                    st.session_state["flash"] = "Account created. Welcome to HiringSmart-AI."
                    st.rerun()
        st.caption("Each recruiter sees only their own jobs and candidates. Use synthetic or consented resumes only.")


def pick_job(u, label="Job", only_active=False, key=None):
    js = [j for j in core.jobs(u["id"]) if not (only_active and j["status"] == "Closed")]
    if not js:
        ui.md(ui.empty("+", "Create a job first", "Resumes, matching and interview questions all belong to a job."))
        st.button("Go to Jobs", type="primary", on_click=goto, args=("Jobs",), key=f"cta_{key}", icon=":material/work:")
        return None
    names = {j["id"]: f'{j["title"]} ({j["status"]})' for j in js}
    return st.selectbox(label, list(names), format_func=names.get, key=key)


def page_dashboard(u):
    d = core.dashboard(u["id"])
    s = d["by_stage"]
    total = sum(s.values())
    ui.md(ui.hero(u["name"].split()[0], d["active_jobs"], s["Received"]))
    ui.md(ui.kpi_row([("Active jobs (Open)", d["active_jobs"], "accepting applications", "violet"),
                      ("Applications", total, "across all jobs", "cyan"),
                      ("Awaiting review (Received)", s["Received"], "need a first look", "amber"),
                      ("In progress", s["Under Review"] + s["Shortlisted"] + s["Interview"], "review, shortlist, interview", "lime")]))
    c = st.columns(3)
    c[0].button("New job", on_click=goto, args=("Jobs",), width="stretch", icon=":material/add:")
    c[1].button("Upload resumes", on_click=goto, args=("Upload resume",), width="stretch", icon=":material/upload_file:")
    c[2].button("Review candidates", on_click=goto, args=("Review candidates",), width="stretch", icon=":material/groups:")
    left, right = st.columns([1, 1], gap="large")
    with left:
        ui.md(ui.subhead("Pipeline", "applications by stage"))
        ui.md(ui.pipeline(s))
    with right:
        ui.md(ui.subhead("Jobs", "applications per job"))
        ui.md(ui.job_rows(d["per_job"]))


def page_jobs(u):
    ui.md(ui.page_header("Job description workspace", 'Define the role. <span class="grad">Own the criteria.</span>',
                         "Matching only uses the criteria you confirm here."))
    if "pending_sel" in st.session_state:
        st.session_state["sel_job"] = st.session_state.pop("pending_sel")
    names = {0: "+ New job", **{j["id"]: f'{j["title"]} ({j["status"]})' for j in core.jobs(u["id"])}}
    jid = st.selectbox("Select a job", list(names), format_func=names.get, key="sel_job")
    j = core.job(u["id"], jid) if jid else {}
    v = lambda k: j.get(k) or ""
    if j:
        ui.md(f'<div class="hs-card"><h3>{ui.esc(j["title"])} {ui.job_badge(j["status"])}</h3>'
              f'<div style="color:var(--dim);font-size:.78rem;margin-bottom:.5rem">REQUIRED</div>{ui.chips(core.parse_terms(j["required"]))}'
              f'<div style="color:var(--dim);font-size:.78rem;margin:1rem 0 .5rem">PREFERRED</div>{ui.chips(core.parse_terms(j["preferred"]))}</div>')
    with st.form(f"job_form_{jid}"):
        title = st.text_input("Job title *", v("title"), placeholder="e.g. Python Developer")
        a, b = st.columns(2)
        dept = a.text_input("Department", v("department"))
        loc = b.text_input("Location (optional)", v("location"))
        desc = st.text_area("Job description and responsibilities", v("description"), height=160)
        req = st.text_area("Required skills and qualifications * (comma-separated)", v("required"), placeholder="Python, SQL, Git")
        pref = st.text_area("Preferred skills and experience (comma-separated)", v("preferred"))
        a, b = st.columns(2)
        emp = a.selectbox("Employment type (optional)", core.EMP_TYPES, index=core.EMP_TYPES.index(v("emp_type")) if v("emp_type") in core.EMP_TYPES else 0)
        status = b.selectbox("Status", core.JOB_STATUS, index=core.JOB_STATUS.index(j.get("status", "Draft")))
        st.caption("Matching only uses the criteria you confirm here.")
        ok = st.form_submit_button("Save job", type="primary", icon=":material/save:")
    if ok:
        if not title.strip() or not req.strip():
            st.error("Job title and required skills are needed.")
        else:
            with st.spinner("Saving job..."):
                new = core.save_job(u["id"], jid, dict(title=title.strip(), department=dept.strip(), description=desc, required=req,
                                                       preferred=pref, emp_type=emp, location=loc.strip(), status=status))
            have = [t.lower() for t in core.parse_terms(req + "," + pref)]
            miss = [s for s in core.suggest_skills(desc) if s.lower() not in have]
            st.session_state["pending_sel"] = new
            st.session_state["flash"] = "Job saved." + (" Skills found in the description but not in your lists (add them if relevant): " + ", ".join(miss) if miss else "")
            st.rerun()


def page_upload(u):
    ui.md(ui.page_header("Resume upload and parsing", 'Drop resumes. <span class="grad">Check the text.</span>',
                         "Supported: TXT, text-based PDF and DOCX, up to 5 MB each. Use synthetic or consented resumes only."))
    jid = pick_job(u, only_active=True, key="up_job")
    if not jid:
        return
    files = st.file_uploader("Resumes", type=["txt", "pdf", "docx"], accept_multiple_files=True, key=f"up{st.session_state.get('up', 0)}")
    existing = {a["filename"] for a in core.applications(u["id"], jid)}
    ready = []
    for i, f in enumerate(files or []):
        try:
            with st.spinner(f"Reading {f.name}..."):
                text = core.extract_text(f.name, f.getvalue())
        except ValueError as e:
            st.error(f"{f.name}: {e}")
            continue
        if f.name in existing:
            ui.md(ui.callout(f"A resume named {f.name} is already saved for this job. Saving again creates a second application.", "amber", "Possible duplicate."))
        with st.expander(f"{f.name}: extracted text preview", expanded=len(files) == 1):
            c = st.columns(2)
            name = c[0].text_input("Candidate name", Path(f.name).stem.replace("_", " ").title(), key=f"n{jid}{i}{f.name}")
            email = c[1].text_input("Email (optional)", key=f"e{jid}{i}{f.name}")
            text = st.text_area("Extracted text (correct it if needed)", text, height=220, key=f"t{jid}{i}{f.name}")
        ready.append((f.name, name, email, text))
    ui.md(ui.steps(["Choose job", "Upload files", "Check text", "Save"], 3 if ready else 1 if files else 0))
    if ready and st.button(f"Save {len(ready)} resume(s) to this job", type="primary", icon=":material/cloud_upload:"):
        with st.spinner("Saving resumes..."):
            for fn, name, email, text in ready:
                core.add_application(u["id"], jid, name, email, fn, text)
        st.session_state["up"] = st.session_state.get("up", 0) + 1
        st.session_state["flash"] = f"{len(ready)} resume(s) saved with stage Received."
        st.rerun()


def page_review(u):
    ui.md(ui.page_header("Candidate review and tracking", 'Evidence first. <span class="grad">You decide.</span>',
                         "Every match shows the resume lines behind it. Stages and decisions are yours."))
    jid = pick_job(u, key="rv_job")
    if not jid:
        return
    jb, apps = core.job(u["id"], jid), core.applications(u["id"], jid)
    if not apps:
        ui.md(ui.empty("↑", "No resumes for this job yet", "Upload resumes and they will appear here with their match evidence."))
        st.button("Upload resumes", type="primary", on_click=goto, args=("Upload resume",), key="cta_up", icon=":material/upload_file:")
        return
    with st.spinner("Comparing resumes with the job criteria..."):
        sims = {a["id"]: core.match(jb, a["resume_text"]) for a in apps}
    rows = [{"name": a["name"], "email": a["email"], "stage": a["stage"], "similarity": sims[a["id"]]["similarity"],
             "found": sum(r["found"] for r in sims[a["id"]]["required"]), "total": len(sims[a["id"]]["required"])} for a in apps]
    ui.md(ui.subhead(f"{len(apps)} candidate{'s' if len(apps) != 1 else ''}", "upload order"))
    ui.md(ui.candidate_rows(rows))
    csv = pd.DataFrame([{"Candidate": r["name"], "Stage": r["stage"], "Text similarity (%)": r["similarity"],
                         "Required terms found": f'{r["found"]}/{r["total"]}'} for r in rows]).to_csv(index=False)
    st.download_button("Export list (CSV)", csv, file_name="candidates.csv", mime="text/csv", icon=":material/download:")
    st.caption("Listed in upload order. The similarity indicator is a limited text signal, not a measure of candidate quality.")
    names = {a["id"]: a["name"] for a in apps}
    aid = st.selectbox("Open candidate", list(names), format_func=names.get, key=f"cand{jid}")
    a, m = next(x for x in apps if x["id"] == aid), sims[aid]
    left, right = st.columns([3, 2], gap="large")
    with left:
        ui.md(ui.candidate_header(a, m["similarity"]))
        ui.md(ui.callout(AI_NOTE, "amber", "Read this first."))
        for label, key in (("Required criteria", "required"), ("Preferred criteria", "preferred")):
            ui.md(ui.subhead(label))
            ui.md(ui.criteria(m[key]))
        with st.expander("Original extracted resume text"):
            st.text(a["resume_text"])
    with right:
        ui.md(ui.subhead("Human review"))
        ui.md(ui.stage_track(core.STAGES, a["stage"]))
        stage = st.selectbox("Application stage", core.STAGES, index=core.STAGES.index(a["stage"]), key=f"st{aid}")
        notes = st.text_area("Job-related notes", a["notes"] or "", key=f"nt{aid}")
        allowed = True
        if stage in core.DECISION_STAGES and stage != a["stage"]:
            allowed = st.checkbox(f'I confirm that "{stage}" is my own decision as the reviewer.', key=f"cf{aid}{stage}")
        if st.button("Save review", type="primary", key=f"sv{aid}", disabled=not allowed, icon=":material/task_alt:"):
            with st.spinner("Saving review..."):
                core.update_application(u["id"], aid, stage, notes)
            st.session_state["flash"] = "Review saved."
            st.rerun()


def page_interview(u):
    ui.md(ui.page_header("Interview question suggestions", 'Draft fast. <span class="grad">Edit freely.</span>',
                         "Draft questions generated from the required skills. Edit, delete or ignore any of them before use."))
    jid = pick_job(u, key="iq_job")
    if not jid:
        return
    jb = core.job(u["id"], jid)
    text = st.text_area("Interview questions (draft)", jb["interview_q"] or core.interview_questions(jb), height=320, key=f"iq{jid}")
    n = len([l for l in text.splitlines() if l.strip()])
    st.caption(f"{n} question{'s' if n != 1 else ''} in this draft.")

    def regenerate():
        st.session_state[f"iq{jid}"] = core.interview_questions(jb)

    c = st.columns([1, 1, 1, 3])
    if c[0].button("Save questions", type="primary", icon=":material/save:"):
        core.save_questions(u["id"], jid, text)
        st.success("Questions saved.")
    c[1].download_button("Download .txt", text, file_name="interview_questions.txt", mime="text/plain", icon=":material/download:")
    c[2].button("Reset draft", on_click=regenerate, icon=":material/refresh:", help="Replace the text with fresh questions from the required skills.")


PAGES = {"Dashboard": page_dashboard, "Jobs": page_jobs, "Upload resume": page_upload,
         "Review candidates": page_review, "Interview questions": page_interview}
ICONS = {"Dashboard": "space_dashboard", "Jobs": "work", "Upload resume": "upload_file",
         "Review candidates": "groups", "Interview questions": "forum"}
user = st.session_state.get("user")
if not user:
    auth()
    st.stop()
with st.sidebar:
    ui.md(ui.brand())
    page = st.radio("Menu", list(PAGES), key="nav", format_func=lambda p: f":material/{ICONS[p]}: {p}")
    ui.md(ui.user_card(user["name"], user["email"]))
    if st.button("Sign out", width="stretch", icon=":material/logout:"):
        st.session_state.clear()
        st.rerun()
    ui.md(ui.sidebar_note())
with st.container(key="page-" + page.split()[0].lower()):
    flash()
    PAGES[page](user)
