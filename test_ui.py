"""UI component checks (no browser needed): python test_ui.py"""
import ui

evil = '<img src=x onerror=alert(1)>'
rows = [dict(name=evil, email=evil, stage="Hired", similarity=50.0, found=1, total=2)]
res = [dict(term="Python", found=True, evidence=f"I use python {evil}"), dict(term="Docker", found=False, evidence=None)]
a = dict(name=evil, email=evil, filename=evil, stage="Received")
parts = [ui.candidate_rows(rows), ui.criteria(res), ui.candidate_header(a, 12.5), ui.user_card(evil, evil),
         ui.job_rows([dict(title=evil, status="Open", applications=3)]), ui.callout(evil), ui.empty("+", evil, evil)]
for h in parts:
    assert "<img" not in h and "onerror=alert" not in h.replace("&lt;img src=x onerror=alert(1)&gt;", ""), h[:120]
    assert "\n\n" not in h and "\n    " not in h          # one compact HTML block, safe for Markdown
assert "<mark>python</mark>" in ui.criteria(res).lower() or "<mark>Python</mark>" in ui.criteria(res)
assert ui.initials("jhon doe") == "JD" and ui.initials("") == "?"
assert "--to:82" in ui.ring(82) and "--to:100" in ui.ring(250)   # ring is clamped to 0-100
assert ui.pipeline({s: 0 for s in ui.STAGE_TONE})                # all-zero pipeline must not divide by zero
print("UI component tests passed")
