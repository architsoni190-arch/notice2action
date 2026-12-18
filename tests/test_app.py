"""Headless UI test of every page via streamlit.testing. Run: python tests/test_app.py"""
import os, sys, tempfile
os.environ["N2A_DB_PATH"] = os.path.join(tempfile.mkdtemp(), "ui.db")
os.environ.setdefault("GROQ_API_KEY", "")
from streamlit.testing.v1 import AppTest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def run():
    at = AppTest.from_file(os.path.join(ROOT, "app.py"), default_timeout=60).run()
    assert not at.exception, at.exception
    for page in ["Dashboard", "Analyze Notice", "Notice Library", "AI Assistant", "Tasks", "Settings"]:
        at.button(key=f"nav_{page}").click().run()
        assert not at.exception, (page, at.exception)
        print("ok", page)
    # analyze a sample through the full pipeline
    at.button(key="nav_Analyze Notice").click().run()
    at.button(key="go_sample").click().run()
    assert not at.exception, at.exception
    assert "last" in at.session_state, "pipeline did not produce a result"
    print("ok pipeline:", at.session_state["last"]["source"], at.session_state["last"]["analysis"]["title"])
    # paste text
    at.text_area[0].input("Notice: Guest lecture on cloud computing. All students must register by 5 January 2027. Venue: Seminar Hall 1.").run()
    at.button(key="go_text").click().run()
    assert not at.exception, at.exception
    print("ok paste:", at.session_state["last"]["analysis"]["deadline"])
    # assistant
    at.button(key="nav_AI Assistant").click().run()
    at.button(key="sug_0").click().run()
    assert not at.exception, at.exception
    at.chat_input[0].set_value("Which documents do I need for the scholarship?").run()
    assert not at.exception, at.exception
    chat = at.session_state["chat"]
    print("ok assistant:", len(chat), "msgs; sources:", [s["title"][:30] for s in chat[-1]["sources"]])
    print("   answer:", chat[-1]["content"][:300])
    # tasks: complete one
    at.button(key="nav_Tasks").click().run()
    cb = at.checkbox[0]; cb.check().run()
    assert not at.exception, at.exception
    print("ok tasks toggle")
    print("ALL UI TESTS PASSED")

if __name__ == "__main__":
    run()
