"""Smoke tests for the core pipeline. Run: python -m pytest -q  (or python tests/test_core.py)"""
import os, sys, tempfile
os.environ["N2A_DB_PATH"] = os.path.join(tempfile.mkdtemp(), "test.db")
os.environ["GROQ_API_KEY"] = ""
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from datetime import date, timedelta
from n2a import ai, db, demo_data, extract
from n2a.retrieval import Index

def test_all():
    db.init_db(); demo_data.load_demo()
    notices = db.get_notices()
    assert len(notices) >= 10 and all(n["source"] == "demo" for n in notices)
    assert {n["category"] for n in notices} >= {"Placement", "Internship", "Scholarship", "Examination", "Event", "Fees"}
    tasks = db.get_tasks(); assert len(tasks) > 20
    # every demo deadline is grounded in its own text
    for n in notices:
        if n["deadline"]:
            assert ai.date_grounded(date.fromisoformat(n["deadline"]), n["raw_text"]), n["title"]
    # task completion persists
    t = db.get_tasks("pending")[0]; db.set_task_status(t["id"], True)
    assert next(x for x in db.get_tasks() if x["id"] == t["id"])["status"] == "done"
    # PDF round trip + heuristic analysis
    title, text = demo_data.sample_texts()[2]
    out, method = extract.extract(extract.make_sample_pdf(text), "x.pdf")
    assert "Scholarship" in out and "PyMuPDF" in method
    a, w, src = ai.analyze(out)
    assert src == "heuristic" and a["category"] == "Scholarship" and a["deadline"], a
    nid = db.add_notice(a, src, out, "x.pdf")
    assert db.get_notice(nid)["analysis"]["title"]
    # invalid files are rejected gracefully
    for bad, name in [(b"not a pdf", "a.pdf"), (b"", "a.pdf"), (b"xx", "a.docx"), (b"garbage", "a.png")]:
        try: extract.extract(bad, name); assert False, name
        except extract.ExtractionError: pass
    # validator removes hallucinated dates and normalises fields
    v, warns = ai.validate_analysis({"title": "T", "category": "placement drive", "priority": "urgent",
        "deadline": "2027-03-09", "important_dates": [{"label": "x", "date": "2027-03-09"}, {"label": "y", "date": "2027-01-15"}],
        "action_items": "Register", "eligibility": None}, "Register by 15 January 2027.")
    assert v["deadline"] is None and len(v["important_dates"]) == 1 and v["category"] == "Placement"
    assert v["priority"] == "Medium" and v["action_items"] == ["Register"] and len(warns) == 2
    # retrieval
    idx = Index(db.get_notices())
    hits = idx.search("what documents are needed for the scholarship", k=3)
    assert hits and "Scholarship" in hits[0]["title"], [h["title"] for h in hits]
    assert idx.search("quantum chromodynamics lattice gauge") == []
    db.delete_notice(nid); assert db.get_notice(nid) is None

if __name__ == "__main__":
    test_all(); print("ALL TESTS PASSED")
