"""HireSmart AI - Streamlit recruiter workspace (MVP prototype). Run: streamlit run app.py"""
from pathlib import Path

import pandas as pd
import streamlit as st

import core

st.set_page_config(page_title="HireSmart AI", page_icon="🧭", layout="wide")
core.init()
AI_NOTE = ("This is a TF-IDF text-similarity indicator only. It is not a probability of job performance or suitability. "
           "A missing term does not prove that a candidate lacks a skill.")


def flash():
    if "flash" in st.session_state:
        st.success(st.session_state.pop("flash"))


def auth():
    st.title("HireSmart AI")
    st.caption("AI Hiring Process Management System | MVP prototype")
    t1, t2 = st.tabs(["Sign in", "Register"])
    with t1, st.form("login_form"):
        e = st.text_input("Email", key="li_e")
        p = st.text_input("Password", type="password", key="li_p")
        if st.form_submit_button("Sign in", type="primary"):
            u = core.login(e, p)
            if u:
                st.session_state["user"] = u
                st.rerun()
            st.error("Incorrect email or password.")
    with t2, st.form("reg_form"):
        n = st.text_input("Full name", key="rg_n")
        e = st.text_input("Email", key="rg_e")
        p = st.text_input("Password (min. 8 characters)", type="password", key="rg_p")
        if st.form_submit_button("Create account"):
            uid, err = core.register(n, e, p)
            if err:
                st.error(err)
            else:
                st.session_state["user"] = {"id": uid, "name": n.strip(), "email": e.strip().lower()}
                st.rerun()


def pick_job(u, label="Job", only_active=False, key=None):
    js = [j for j in core.jobs(u["id"]) if not (only_active and j["status"] == "Closed")]
    if not js:
        st.info("Create a job in the Jobs page first.")
        return None
    names = {j["id"]: f'{j["title"]} ({j["status"]})' for j in js}
    return st.selectbox(label, list(names), format_func=names.get, key=key)


def page_dashboard(u):
    st.header("Dashboard")
    d = core.dashboard(u["id"])
    c = st.columns(3)
    c[0].metric("Active jobs (Open)", d["active_jobs"])
    c[1].metric("Applications", sum(d["by_stage"].values()))
    c[2].metric("Awaiting review (Received)", d["by_stage"]["Received"])
    st.subheader("Applications by stage")
    st.bar_chart(pd.Series(d["by_stage"]))
    st.subheader("Applications per job")
    st.dataframe(pd.DataFrame(d["per_job"], columns=["title", "status", "applications"]), width="stretch", hide_index=True)


def page_jobs(u):
    st.header("Job description workspace")
    if "pending_sel" in st.session_state:
        st.session_state["sel_job"] = st.session_state.pop("pending_sel")
    names = {0: "+ New job", **{j["id"]: f'{j["title"]} ({j["status"]})' for j in core.jobs(u["id"])}}
    jid = st.selectbox("Select a job", list(names), format_func=names.get, key="sel_job")
    j = core.job(u["id"], jid) if jid else {}
    v = lambda k: j.get(k) or ""
    with st.form(f"job_form_{jid}"):
        title = st.text_input("Job title *", v("title"))
        a, b = st.columns(2)
        dept = a.text_input("Department", v("department"))
        loc = b.text_input("Location (optional)", v("location"))
        desc = st.text_area("Job description and responsibilities", v("description"), height=160)
        req = st.text_area("Required skills and qualifications * (comma-separated)", v("required"))
        pref = st.text_area("Preferred skills and experience (comma-separated)", v("preferred"))
        a, b = st.columns(2)
        emp = a.selectbox("Employment type (optional)", core.EMP_TYPES, index=core.EMP_TYPES.index(v("emp_type")) if v("emp_type") in core.EMP_TYPES else 0)
        status = b.selectbox("Status", core.JOB_STATUS, index=core.JOB_STATUS.index(j.get("status", "Draft")))
        st.caption("Matching only uses the criteria you confirm here.")
        ok = st.form_submit_button("Save job", type="primary")
    if ok:
        if not title.strip() or not req.strip():
            st.error("Job title and required skills are needed.")
        else:
            new = core.save_job(u["id"], jid, dict(title=title.strip(), department=dept.strip(), description=desc, required=req,
                                                   preferred=pref, emp_type=emp, location=loc.strip(), status=status))
            have = [t.lower() for t in core.parse_terms(req + "," + pref)]
            miss = [s for s in core.suggest_skills(desc) if s.lower() not in have]
            st.session_state["pending_sel"] = new
            st.session_state["flash"] = "Job saved." + (" Skills found in the description but not in your lists (add them if relevant): " + ", ".join(miss) if miss else "")
            st.rerun()


def page_upload(u):
    st.header("Resume upload and parsing")
    jid = pick_job(u, only_active=True, key="up_job")
    if not jid:
        return
    st.caption("Supported: TXT, text-based PDF and DOCX, up to 5 MB each. Use synthetic or consented resumes only.")
    files = st.file_uploader("Resumes", type=["txt", "pdf", "docx"], accept_multiple_files=True, key=f"up{st.session_state.get('up', 0)}")
    ready = []
    for i, f in enumerate(files or []):
        try:
            text = core.extract_text(f.name, f.getvalue())
        except ValueError as e:
            st.error(f"{f.name}: {e}")
            continue
        with st.expander(f"{f.name}: extracted text preview", expanded=len(files) == 1):
            c = st.columns(2)
            name = c[0].text_input("Candidate name", Path(f.name).stem.replace("_", " ").title(), key=f"n{jid}{i}{f.name}")
            email = c[1].text_input("Email (optional)", key=f"e{jid}{i}{f.name}")
            text = st.text_area("Extracted text (correct it if needed)", text, height=220, key=f"t{jid}{i}{f.name}")
        ready.append((f.name, name, email, text))
    if ready and st.button(f"Save {len(ready)} resume(s) to this job", type="primary"):
        for fn, name, email, text in ready:
            core.add_application(u["id"], jid, name, email, fn, text)
        st.session_state["up"] = st.session_state.get("up", 0) + 1
        st.session_state["flash"] = f"{len(ready)} resume(s) saved with stage Received."
        st.rerun()


def page_review(u):
    st.header("Candidate review and tracking")
    jid = pick_job(u, key="rv_job")
    if not jid:
        return
    jb, apps = core.job(u["id"], jid), core.applications(u["id"], jid)
    if not apps:
        st.info("No resumes uploaded for this job yet.")
        return
    sims = {a["id"]: core.match(jb, a["resume_text"]) for a in apps}
    st.dataframe(pd.DataFrame([{"Candidate": a["name"], "Stage": a["stage"], "Text similarity (%)": sims[a["id"]]["similarity"],
                                "Required terms found": f'{sum(r["found"] for r in sims[a["id"]]["required"])}/{len(sims[a["id"]]["required"])}'}
                               for a in apps]), width="stretch", hide_index=True)
    st.caption("Listed in upload order. The similarity indicator is a limited text signal, not a measure of candidate quality.")
    names = {a["id"]: a["name"] for a in apps}
    aid = st.selectbox("Open candidate", list(names), format_func=names.get, key=f"cand{jid}")
    a, m = next(x for x in apps if x["id"] == aid), sims[aid]
    left, right = st.columns([3, 2])
    with left:
        st.subheader(a["name"])
        st.metric("Text similarity indicator", f'{m["similarity"]}%')
        st.warning(AI_NOTE)
        for label, key in (("Required criteria", "required"), ("Preferred criteria", "preferred")):
            st.markdown(f"**{label}**")
            if m[key]:
                st.dataframe(pd.DataFrame([{"Term": r["term"], "Result": "Evidence found" if r["found"] else "Not found: verify manually",
                                            "Resume evidence": r["evidence"] or ""} for r in m[key]]), width="stretch", hide_index=True)
            else:
                st.caption("None listed.")
        with st.expander("Original extracted resume text"):
            st.text(a["resume_text"])
    with right:
        st.subheader("Human review")
        stage = st.selectbox("Application stage", core.STAGES, index=core.STAGES.index(a["stage"]), key=f"st{aid}")
        notes = st.text_area("Job-related notes", a["notes"] or "", key=f"nt{aid}")
        allowed = True
        if stage in core.DECISION_STAGES and stage != a["stage"]:
            allowed = st.checkbox(f'I confirm that "{stage}" is my own decision as the reviewer.', key=f"cf{aid}{stage}")
        if st.button("Save review", type="primary", key=f"sv{aid}", disabled=not allowed):
            core.update_application(u["id"], aid, stage, notes)
            st.session_state["flash"] = "Review saved."
            st.rerun()


def page_interview(u):
    st.header("Interview question suggestions")
    jid = pick_job(u, key="iq_job")
    if not jid:
        return
    jb = core.job(u["id"], jid)
    st.caption("Draft questions generated from the required skills. Edit, delete or ignore any of them before use.")
    text = st.text_area("Interview questions (draft)", jb["interview_q"] or core.interview_questions(jb), height=320, key=f"iq{jid}")
    c = st.columns([1, 1, 4])
    if c[0].button("Save questions", type="primary"):
        core.save_questions(u["id"], jid, text)
        st.success("Questions saved.")
    c[1].download_button("Download .txt", text, file_name="interview_questions.txt")


PAGES = {"Dashboard": page_dashboard, "Jobs": page_jobs, "Upload resume": page_upload,
         "Review candidates": page_review, "Interview questions": page_interview}
user = st.session_state.get("user")
if not user:
    auth()
    st.stop()
with st.sidebar:
    st.title("HireSmart AI")
    st.caption(f"Signed in as {user['name']}")
    page = st.radio("Menu", list(PAGES))
    if st.button("Sign out"):
        st.session_state.clear()
        st.rerun()
    st.info("Human review required. HireSmart AI never rejects or selects candidates automatically. Use synthetic or consented resumes only.")
flash()
PAGES[page](user)
