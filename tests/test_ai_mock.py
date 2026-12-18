"""Exercise the live-AI code path with a mocked Groq response (no network)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ["GROQ_API_KEY"] = "gsk_test"
from n2a import ai, demo_data

title, text = demo_data.sample_texts()[0]
fake = {"title": "Zentrix campus drive", "category": "placement", "summary": "Register soon.",
        "important_dates": [{"label": "Registration", "date": "2026-12-21"}, {"label": "Made up", "date": "2027-02-30"},
                            {"label": "Hallucinated", "date": "2027-03-03"}],
        "deadline": "2026-12-21", "eligibility": ["7.0 CGPA"], "required_documents": "Resume", "venue": None,
        "instructions": [], "action_items": ["Register on the portal"], "priority": "HIGH"}
calls = []
ai._chat = lambda msgs, **kw: (calls.append(kw), "```json\n" + json.dumps(fake) + "\n```")[1]
a, warns, src = ai.analyze(text)
assert src == "ai" and calls[0]["json_mode"]
assert a["category"] == "Placement" and a["priority"] == "High" and a["required_documents"] == ["Resume"]
assert [d["label"] for d in a["important_dates"]] == ["Registration"], a["important_dates"]
assert len(warns) == 1 and "Hallucinated" in warns[0], warns
ai._chat = lambda msgs, **kw: "Bring your resume [S1]."
assert "[S1]" in ai.answer_question("docs?", [{"title": "t", "notice_id": 1, "text": "Bring resume"}])
print("AI PATH OK", warns)
