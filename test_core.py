"""Core checks: python test_core.py"""
import io, os, tempfile
os.environ["HIRESMART_DB"] = os.path.join(tempfile.mkdtemp(), "t.db")
import core

core.init()
uid, err = core.register("Test Recruiter", "t@example.com", "password123"); assert uid and not err
assert core.register("Dup", "t@example.com", "password123")[1] and core.register("X", "x@example.com", "short")[1]
assert core.login("t@example.com", "password123") and not core.login("t@example.com", "wrong")
uid2, _ = core.register("Other", "o@example.com", "password123")

jid = core.save_job(uid, 0, dict(title="Python Developer", description="Build Streamlit tools.", required="Python, SQL, Docker", preferred="Git", status="Open"))
assert core.job(uid2, jid) is None and core.jobs(uid2) == []          # access control
resume = b"Ayesha Khan. Experienced Python developer. Built dashboards with Streamlit and SQL. Uses git daily."
text = core.extract_text("a.txt", resume)
m = core.match(core.job(uid, jid), text)
found = {r["term"]: r["found"] for r in m["required"]}
assert found == {"Python": True, "SQL": True, "Docker": False} and m["similarity"] > 0
assert m["required"][0]["evidence"] and {r["term"]: r["found"] for r in m["preferred"]} == {"Git": True}
for bad in (("a.exe", resume), ("a.txt", b"short"), ("a.txt", b"x" * (6 * 1024 * 1024)), ("a.docx", b"not a docx")):
    try:
        core.extract_text(*bad); raise SystemExit("expected ValueError for " + bad[0])
    except ValueError:
        pass
from docx import Document
d = Document(); d.add_paragraph("Bilal Ahmed. Data analyst with Excel, SQL and Power BI experience."); b = io.BytesIO(); d.save(b)
assert "Power BI" in core.extract_text("b.docx", b.getvalue())
aid = core.add_application(uid, jid, "Ayesha Khan", "", "a.txt", text)
core.update_application(uid, aid, "Shortlisted", "Good fit on Python.")
core.update_application(uid2, aid, "Hired", "")                         # other owner: must be ignored
assert core.applications(uid, jid)[0]["stage"] == "Shortlisted"
dash = core.dashboard(uid); assert dash["active_jobs"] == 1 and dash["by_stage"]["Shortlisted"] == 1
assert "Python" in core.interview_questions(core.job(uid, jid))
print("All core tests passed")
