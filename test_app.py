"""UI flow check without a browser: python test_app.py"""
import os, tempfile
os.environ["HIRESMART_DB"] = os.path.join(tempfile.mkdtemp(), "ui.db")
import core
from streamlit.testing.v1 import AppTest

core.init()
uid, _ = core.register("UI Tester", "ui@example.com", "password123")
jid = core.save_job(uid, 0, dict(title="Python Developer", description="Streamlit and SQL.", required="Python, SQL", preferred="Docker", status="Open"))
aid = core.add_application(uid, jid, "Ayesha Khan", "", "a.txt", "Ayesha Khan. Python developer with SQL and Streamlit experience on internal dashboards.")

at = AppTest.from_file("app.py", default_timeout=30)
at.session_state["user"] = {"id": uid, "name": "UI Tester", "email": "ui@example.com"}
at.run(); assert not at.exception, at.exception
click = lambda label: [b for b in at.button if b.label == label][0].click().run()

for page in ("Dashboard", "Jobs", "Upload resume", "Review candidates", "Interview questions"):
    at.sidebar.radio[0].set_value(page).run()
    assert not at.exception, (page, at.exception)

at.sidebar.radio[0].set_value("Jobs").run()                      # create a job through the form
at.text_input[0].set_value("Data Analyst")
at.text_area[1].set_value("SQL, Excel")
click("Save job"); assert not at.exception, at.exception
assert len(core.jobs(uid)) == 2

at.sidebar.radio[0].set_value("Review candidates").run()         # decision stage needs confirmation
sel = [s for s in at.selectbox if s.key == f"st{aid}"]
if not sel:                                                      # newest job is listed first: switch to the first job
    at.selectbox(key="rv_job").set_value(jid).run()
at.selectbox(key=f"st{aid}").set_value("Hired").run()
assert [b for b in at.button if b.label == "Save review"][0].disabled
at.checkbox[0].check().run()
click("Save review"); assert not at.exception, at.exception
assert core.applications(uid, jid)[0]["stage"] == "Hired"

at.sidebar.radio[0].set_value("Interview questions").run()
at.selectbox(key="iq_job").set_value(jid).run()
click("Save questions"); assert core.job(uid, jid)["interview_q"]
print("UI flow tests passed")
