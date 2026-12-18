"""NOTICE2ACTION — AI-powered college notice intelligence platform."""
import re
from datetime import date, timedelta

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from n2a import ai, db, demo_data, extract
from n2a import ui
from n2a.retrieval import Index
from n2a.ui import esc, md

st.set_page_config(page_title="Notice2Action · College Notice Intelligence", page_icon="⚡", layout="wide",
                   initial_sidebar_state="expanded")
ui.inject_css()
st.markdown("""<style>
div[class*="st-key-panel"]{ background:var(--surface); border:1px solid var(--border); border-radius:16px; padding:1rem 1.1rem .6rem; }
div[class*="st-key-panel"] h4{ margin:0; font-size:.95rem; font-weight:700; display:flex; gap:.5rem; align-items:center; }
</style>""", unsafe_allow_html=True)


# ------------------------------------------------------------------ bootstrap
@st.cache_resource
def _bootstrap():
    db.init_db()
    if db.count_notices() == 0:  # first launch: seed demo mode so the app is explorable immediately
        demo_data.load_demo()
    return True


_bootstrap()
AI_ON = ai.is_configured()

PAGES = [("Dashboard", ":material/space_dashboard:"), ("Analyze Notice", ":material/upload_file:"),
         ("Notice Library", ":material/folder_open:"), ("AI Assistant", ":material/forum:"),
         ("Tasks", ":material/task_alt:"), ("Settings", ":material/tune:")]
if "page" not in st.session_state:  # deep links, e.g. ?page=Tasks
    qp = st.query_params.get("page", "Dashboard").replace("_", " ")
    st.session_state.page = qp if qp in [p for p, _ in PAGES] else "Dashboard"
st.session_state.setdefault("chat", [])


def go_to(page: str):
    st.session_state.page = page
    st.query_params["page"] = page.replace(" ", "_")


# ------------------------------------------------------------------ sidebar
with st.sidebar:
    md(f"""<div class="n2a-brand"><div class="n2a-logo">{ui.icon('bolt', 20, '#fff')}</div>
        <div><h3>NOTICE2ACTION</h3><p>College notice intelligence</p></div></div>""")
    md('<div class="n2a-side-label">Workspace</div>')
    for name, ic in PAGES:
        st.button(name, icon=ic, key=f"nav_{name}", width="stretch",
                  type="primary" if st.session_state.page == name else "secondary", on_click=go_to, args=(name,))
    pending = len(db.get_tasks("pending"))
    status = (f'<span class="dot on"></span><b>Live AI connected</b><br><span class="dim">Groq · {esc(ai.text_model_name())}</span>'
              if AI_ON else
              '<span class="dot off"></span><b>Demo mode</b><br><span class="dim">No GROQ_API_KEY set — uploads use rule-based extraction. Add a key for live AI.</span>')
    md(f'<div class="n2a-side-label">Status</div><div class="n2a-status">{status}</div>'
       f'<div class="n2a-status"><b>{db.count_notices()}</b> notices · <b>{pending}</b> pending tasks</div>')


def mode_pill(on_text: str, off_text: str) -> str:
    cls, txt = ("on", on_text) if AI_ON else ("off", off_text)
    return f'<span class="n2a-pill"><span class="dot {cls}"></span>{esc(txt)}</span>'


def chart_layout(fig, height=300, legend=True, top=8):
    fig.update_layout(height=height, margin=dict(l=8, r=8, t=top, b=8), paper_bgcolor="rgba(0,0,0,0)",
                      plot_bgcolor="rgba(0,0,0,0)", font=dict(family="Inter", color="#C9CEE6", size=12),
                      showlegend=legend, hoverlabel=dict(bgcolor="#172044", bordercolor="#8B5CF6", font=dict(color="#E7EAF6")),
                      legend=dict(orientation="h", y=-0.12, x=0, font=dict(size=11)))
    return fig


# ================================================================== pages
def page_dashboard():
    notices = db.get_notices()
    tasks = db.get_tasks()
    today = date.today()
    ui.header("Overview", "Good to see you 👋",
              "Every notice, deadline and to-do from your college — in one place.",
              f'<span class="n2a-pill">{ui.icon("cal", 14)} {today.strftime("%A, %d %B %Y")}</span>')

    if not notices:
        md('<div class="info">No notices yet. Load the demo dataset or analyze your first notice to get started.</div>')
        c1, c2, _ = st.columns([1, 1, 3])
        if c1.button("Load demo notices", type="primary", width="stretch"):
            demo_data.load_demo()
            st.rerun()
        c2.button("Analyze a notice", width="stretch", on_click=go_to, args=("Analyze Notice",))
        return

    def dl(n):
        return ui.days_left(n["deadline"])

    upcoming = [n for n in notices if dl(n) is not None and 0 <= dl(n) <= 14]
    urgent = [n for n in notices if dl(n) is not None and 0 <= dl(n) <= 7 and (n["priority"] == "High" or dl(n) <= 3)]
    pending = [t for t in tasks if t["status"] == "pending"]
    overdue_t = [t for t in pending if ui.days_left(t["deadline"]) is not None and ui.days_left(t["deadline"]) < 0]
    done = len(tasks) - len(pending)

    k = st.columns(4, gap="medium")
    with k[0]:
        ui.kpi("Notices processed", len(notices), f"{sum(n['source'] == 'ai' for n in notices)} by live AI · "
               f"{sum(n['source'] == 'demo' for n in notices)} demo", "file", "#8B5CF6")
    with k[1]:
        ui.kpi("Upcoming deadlines", len(upcoming), "in the next 14 days", "clock", "#3B82F6")
    with k[2]:
        ui.kpi("Urgent notices", len(urgent), "due within a week, high priority", "alert", "#F43F5E")
    with k[3]:
        ui.kpi("Pending tasks", len(pending), f"{len(overdue_t)} overdue · {done} completed", "check", "#10B981")

    st.write("")
    c1, c2 = st.columns([1.55, 1], gap="medium")
    with c1, st.container(key="panel_radar"):
        md(f'<h4>{ui.icon("cal", 16, "#A78BFA")} Deadline radar <span class="dim" style="font-weight:500">· past week → next 6 weeks</span></h4>')
        rows = [n for n in notices if dl(n) is not None and -7 <= dl(n) <= 45]
        if rows:
            fig = go.Figure()
            cats = [c for c in ui.CAT_COLORS if any(n["category"] == c for n in rows)]
            for c in cats:
                sub = [n for n in rows if n["category"] == c]
                fig.add_trace(go.Scatter(
                    x=[n["deadline"] for n in sub], y=[c] * len(sub), mode="markers", name=c,
                    marker=dict(size=[22 if n["priority"] == "High" else 16 if n["priority"] == "Medium" else 12 for n in sub],
                                color=ui.CAT_COLORS[c], line=dict(color="#121A36", width=2)),
                    customdata=[[n["title"], n["priority"], dl(n)] for n in sub],
                    hovertemplate="<b>%{customdata[0]}</b><br>Deadline: %{x|%d %b %Y}<br>Priority: %{customdata[1]}"
                                  "<br>Days left: %{customdata[2]}<extra></extra>"))
            fig.add_vline(x=today.isoformat(), line=dict(color="#F43F5E", width=1.5, dash="dot"))
            fig.add_annotation(x=today.isoformat(), y=1.06, yref="paper", text="Today", showarrow=False,
                               font=dict(color="#FDA4AF", size=11))
            fig.update_xaxes(range=[(today - timedelta(days=8)).isoformat(), (today + timedelta(days=46)).isoformat()],
                             gridcolor="rgba(148,163,255,.07)", zeroline=False, tickformat="%d %b")
            fig.update_yaxes(gridcolor="rgba(148,163,255,.07)", categoryorder="array", categoryarray=cats[::-1])
            st.plotly_chart(chart_layout(fig, 310, legend=False, top=30), width="stretch", config={"displayModeBar": False})
            md('<div class="dim" style="margin:-.3rem 0 .4rem">Marker size = priority · hover a marker for details</div>')
        else:
            md('<div class="empty" style="padding:2rem 0">No deadlines in this window.</div>')
    with c2, st.container(key="panel_cats"):
        md(f'<h4>{ui.icon("pie", 16, "#60A5FA")} Category distribution</h4>')
        counts = pd.Series([n["category"] or "General" for n in notices]).value_counts()
        order = [c for c in ui.CAT_COLORS if c in counts.index]
        fig = go.Figure(go.Pie(labels=order, values=[int(counts[c]) for c in order], hole=.68, sort=False,
                               marker=dict(colors=[ui.CAT_COLORS[c] for c in order], line=dict(color="#121A36", width=2)),
                               textinfo="none", hovertemplate="<b>%{label}</b><br>%{value} notices · %{percent}<extra></extra>"))
        fig.add_annotation(text=f"<b style='font-size:28px'>{len(notices)}</b><br><span style='color:#8C94B8'>notices</span>",
                           showarrow=False, font=dict(size=13, color="#E7EAF6"))
        chart_layout(fig, 310)
        fig.update_layout(legend=dict(orientation="v", x=1.02, y=0.5, yanchor="middle"))
        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

    c1, c2 = st.columns([1, 1], gap="medium")
    with c1:
        up = sorted([n for n in notices if dl(n) is not None and dl(n) >= 0], key=lambda n: n["deadline"])[:6]
        rows = "".join(ui.date_row(n["deadline"], n["title"], f'{esc(n["category"])} · {ui.fmt_date(n["deadline"], True)}',
                                   ui.due_badge(n["deadline"])) for n in up) or '<div class="empty">No upcoming deadlines 🎉</div>'
        md(f'<div class="card"><h4>{ui.icon("clock", 16, "#60A5FA")} Upcoming deadlines</h4>{rows}</div>')
    with c2:
        rows = "".join(ui.date_row(n["deadline"], n["title"], f'Added {n["created_at"][:10]} · {esc(n["category"])}',
                                   ui.source_badge(n["source"]) + " " + ui.priority_badge(n["priority"])) for n in notices[:6])
        md(f'<div class="card"><h4>{ui.icon("file", 16, "#A78BFA")} Recent notices</h4>{rows}</div>')


# ------------------------------------------------------------------ analyze
def run_pipeline(get_text, filename: str):
    """Extract → analyse → validate → save. get_text returns (text, method)."""
    with st.status("Processing notice…", expanded=True) as s:
        st.write("📄 Extracting text…")
        try:
            text, method = get_text()
        except extract.ExtractionError as e:
            s.update(label="Could not read this document", state="error")
            st.error(str(e))
            return
        except Exception as e:  # noqa: BLE001
            s.update(label="Text extraction failed", state="error")
            st.error(f"Text extraction failed: {e}")
            return
        st.write(f"✅ Extracted **{len(text):,}** characters via {method}")

        warnings = []
        if AI_ON:
            st.write(f"🧠 Analyzing with Groq · `{ai.text_model_name()}`…")
            try:
                analysis, warnings, source = ai.analyze(text)
            except Exception as e:  # noqa: BLE001
                st.warning(f"Live AI analysis failed ({type(e).__name__}: {str(e)[:160]}). Falling back to rule-based extraction.")
                analysis, warnings = ai.analyze_heuristic(text)
                source = "heuristic"
        else:
            st.write("🔎 No API key — running rule-based extraction (not AI)…")
            analysis, warnings, source = ai.analyze(text)
        st.write(f"🛡️ Validated JSON schema · {len(warnings)} ungrounded field(s) removed")

        nid = db.add_notice(analysis, source, text, filename=filename)
        st.write(f"💾 Saved to library · created **{len(analysis['action_items'])}** tasks")
        s.update(label="Notice analyzed successfully", state="complete", expanded=False)
    st.session_state.last = dict(nid=nid, analysis=analysis, warnings=warnings, source=source, text=text, method=method)
    st.toast(f"Saved · {len(analysis['action_items'])} tasks added", icon="✅")


def page_analyze():
    ui.header("AI Notice Analyzer", "Turn a notice into actions",
              "Upload a PDF or photo of any college notice. We extract the text, analyze it and create your to-dos.",
              mode_pill("Live AI · Groq", "Rule-based mode (no API key)"))
    md("""<div class="steps">
        <div class="step"><div class="n">1</div><div class="x"><b>Upload</b>PDF, image or text</div></div>
        <div class="step"><div class="n">2</div><div class="x"><b>Extract</b>PyMuPDF / vision OCR</div></div>
        <div class="step"><div class="n">3</div><div class="x"><b>Analyze</b>LLM via Groq → JSON</div></div>
        <div class="step"><div class="n">4</div><div class="x"><b>Act</b>Tasks & deadlines saved</div></div></div>""")
    if not AI_ON:
        md('<div class="info">ℹ️ <b>Live AI is not configured.</b> Uploads will be processed with a transparent rule-based extractor and '
           'labelled <b>Rule-based</b>. Add <code>GROQ_API_KEY</code> (see Settings) to enable real AI analysis. '
           'Image OCR also requires the API key.</div>')

    t1, t2, t3 = st.tabs(["Upload file", "Paste text", "Try a sample notice"])
    with t1:
        md(f"""<div style="display:flex;align-items:center;gap:.9rem;margin:.2rem 0 .8rem"><div class="n2a-logo" style="width:44px;height:44px">
            {ui.icon('file', 22, '#fff')}</div><div><div class="card-title">Upload a college notice</div>
            <div class="dim">PDF circulars, scanned notices, photos of the notice board, or .txt — up to 25 MB</div></div></div>""")
        f = st.file_uploader("Drop a notice here", type=["pdf", "png", "jpg", "jpeg", "webp", "txt"],
                             label_visibility="collapsed")
        if f is not None:
            md(f'<div class="dim">Selected: <b>{esc(f.name)}</b> · {f.size / 1024:.1f} KB</div>')
            if st.button("Analyze notice", type="primary", icon=":material/auto_awesome:", key="go_file"):
                data = f.getvalue()
                run_pipeline(lambda: extract.extract(data, f.name), f.name)
    with t2:
        txt = st.text_area("Notice text", height=220, placeholder="Paste the full text of a notice, e-mail or WhatsApp forward…")
        if st.button("Analyze text", type="primary", icon=":material/auto_awesome:", key="go_text"):
            if len(txt.strip()) < extract.MIN_TEXT_CHARS:
                st.error("Please paste at least a few sentences of the notice.")
            else:
                run_pipeline(lambda: (extract.clean_text(txt), "Pasted text"), "pasted_text.txt")
    with t3:
        samples = demo_data.sample_texts()
        titles = [t for t, _ in samples]
        pick = st.selectbox("Sample notice", titles, index=0)
        text = dict(samples)[pick]
        st.code(text, language=None, wrap_lines=True, height=220)
        c1, c2, _ = st.columns([1.1, 1.1, 2])
        if c1.button("Analyze this sample", type="primary", icon=":material/auto_awesome:", key="go_sample", width="stretch"):
            pdf = extract.make_sample_pdf(text)
            run_pipeline(lambda: extract.extract(pdf, "sample_notice.pdf"), f"sample – {pick}.pdf")
        c2.download_button("Download as PDF", extract.make_sample_pdf(text), file_name="sample_notice.pdf",
                           mime="application/pdf", icon=":material/download:", width="stretch",
                           help="Download and re-upload it in the Upload tab to test the full file flow")

    last = st.session_state.get("last")
    if last:
        st.write("")
        md('<div class="n2a-eyebrow" style="margin-top:.5rem">Analysis result</div>')
        ui.render_analysis(last["analysis"], last["source"], last["warnings"])
        with st.expander(f"Extracted text · {last['method']}"):
            st.code(last["text"], language=None, wrap_lines=True, height=300)
        c1, c2, c3, _ = st.columns([1, 1, 1, 2])
        c1.button("View tasks", icon=":material/task_alt:", on_click=go_to, args=("Tasks",), width="stretch")
        c2.button("Ask about it", icon=":material/forum:", on_click=go_to, args=("AI Assistant",), width="stretch")
        if c3.button("Clear result", icon=":material/close:", width="stretch"):
            st.session_state.pop("last", None)
            st.rerun()


# ------------------------------------------------------------------ library
def page_library():
    notices = db.get_notices()
    ui.header("Library", "Notice library", f"{len(notices)} notices analyzed and stored in SQLite.")
    c1, c2, c3 = st.columns([2, 1.2, 1])
    q = c1.text_input("Search", placeholder="Search titles and text…", label_visibility="collapsed")
    cats = c2.multiselect("Category", ai.CATEGORIES, placeholder="All categories", label_visibility="collapsed")
    src = c3.selectbox("Source", ["All sources", "Live AI", "Demo data", "Rule-based"], label_visibility="collapsed")
    smap = {"Live AI": "ai", "Demo data": "demo", "Rule-based": "heuristic"}
    rows = [n for n in notices
            if (not q or q.lower() in (n["title"] + " " + (n["raw_text"] or "")).lower())
            and (not cats or n["category"] in cats) and (src == "All sources" or n["source"] == smap[src])]
    if not rows:
        md('<div class="info">No notices match your filters.</div>')
    for n in rows:
        label = f"{n['title']}  ·  {n['category']}  ·  due {ui.fmt_date(n['deadline'])}"
        with st.expander(label, icon=":material/description:"):
            t1, t2 = st.tabs(["Analysis", "Original text"])
            with t1:
                ui.render_analysis(n["analysis"], n["source"])
            with t2:
                st.code(n["raw_text"] or "", language=None, wrap_lines=True, height=320)
            md(f'<div class="dim">Added {esc(n["created_at"].replace("T", " "))} · file: {esc(n["filename"] or "—")}</div>')
            if st.button("Delete notice", key=f"del_{n['id']}", icon=":material/delete:"):
                db.delete_notice(n["id"])
                st.toast("Notice deleted")
                st.rerun()


# ------------------------------------------------------------------ assistant
@st.cache_resource(max_entries=4)
def get_index(signature: tuple):
    return Index(db.get_notices())


SUGGESTIONS = ["What deadlines do I have this week?", "Which documents do I need for the scholarship?",
               "What is the eligibility for the placement drive?", "How much is the semester fee and what is the late fine?"]


def page_assistant():
    notices = db.get_notices()
    ui.header("AI Assistant", "Ask your notices anything",
              "Answers are grounded only in your uploaded notices, with sources. If it isn't in a notice, we say so.",
              mode_pill("Groq · " + ai.text_model_name(), "Retrieval-only (no API key)"))
    if not notices:
        md('<div class="info">Upload a notice or load the demo data first.</div>')
        return
    idx = get_index(tuple((n["id"], len(n["raw_text"] or "")) for n in notices))

    main, side = st.columns([2.3, 1], gap="medium")
    with side:
        with st.container(key="panel_scope"):
            md(f'<h4>{ui.icon("file", 16, "#A78BFA")} Scope</h4>')
            opts = {"All notices": None} | {f"{n['title'][:60]}": n["id"] for n in notices}
            scope_name = st.selectbox("Search in", list(opts), label_visibility="collapsed")
            scope = opts[scope_name]
            md('<div class="dim" style="margin:.6rem 0 .3rem">Try asking</div>')
            for i, s in enumerate(SUGGESTIONS):
                if st.button(s, key=f"sug_{i}", width="stretch"):
                    st.session_state.pending_q = s
            if st.session_state.chat and st.button("Clear conversation", icon=":material/delete_sweep:", width="stretch"):
                st.session_state.chat = []
                st.rerun()
        if not AI_ON:
            md('<div class="info" style="margin-top:.8rem">Without an API key the assistant shows the most relevant passages '
               '(semantic search) instead of generating an answer.</div>')

    with main:
        if not st.session_state.chat:
            md(f"""<div class="card" style="text-align:center;padding:2.2rem 1rem">{ui.icon('spark', 34, '#A78BFA')}
                <div class="card-title" style="margin-top:.6rem">Your notices, answerable</div>
                <div class="muted" style="font-size:.88rem">Searching {len(notices)} notices · {len(idx.chunks)} indexed passages</div></div>""")
        box = st.container()
        for m in st.session_state.chat:
            with box, st.chat_message(m["role"], avatar=":material/person:" if m["role"] == "user" else ":material/auto_awesome:"):
                st.markdown(m["content"])
                if m.get("sources"):
                    render_sources(m["sources"])

        q = st.chat_input("Ask about deadlines, eligibility, documents, venues…")
        q = q or st.session_state.pop("pending_q", None)
        if q:
            st.session_state.chat.append({"role": "user", "content": q})
            with box, st.chat_message("user", avatar=":material/person:"):
                st.markdown(q)
            with box, st.chat_message("assistant", avatar=":material/auto_awesome:"):
                hits = idx.search(q, k=4, notice_id=scope)
                if DEADLINE_Q.search(q):  # aggregate question: add the structured deadline tracker as a source
                    hits = [deadline_digest(notices, scope)] + hits[:3]
                if not hits:
                    ans, srcs = "I couldn't find this in your uploaded notices.", []
                elif AI_ON:
                    with st.spinner("Reading your notices…"):
                        try:
                            history = [{"role": m["role"], "content": m["content"]} for m in st.session_state.chat[:-1]]
                            ans = ai.answer_question(q, hits, history)
                        except Exception as e:  # noqa: BLE001
                            ans = f"⚠️ The AI service returned an error ({type(e).__name__}). Showing the most relevant passages instead."
                    srcs = [] if "couldn't find" in ans.lower() else hits
                elif DEADLINE_Q.search(q):
                    ans, srcs = deadline_answer(notices, scope, q), hits[:1]
                else:
                    ans = "**Live AI is off** — here are the most relevant passages from your notices:"
                    srcs = hits
                st.markdown(ans)
                if srcs:
                    render_sources(srcs)
            st.session_state.chat.append({"role": "assistant", "content": ans, "sources": srcs})


DEADLINE_Q = re.compile(r"\b(deadline|due|this week|next week|upcoming|pending|when|today|tomorrow|overdue)\b", re.I)


def deadline_digest(notices, scope=None) -> dict:
    rows = []
    for n in sorted([n for n in notices if n["deadline"] and (scope is None or n["id"] == scope)], key=lambda n: n["deadline"]):
        d = ui.days_left(n["deadline"])
        when = f"{-d} day(s) overdue" if d < 0 else "due today" if d == 0 else f"{d} day{'s' if d != 1 else ''} left"
        rows.append(f"- {n['title']} ({n['category']}): deadline {ui.fmt_date(n['deadline'], True)} — {when}")
    return {"notice_id": 0, "title": "Deadline tracker (all saved notices)", "source": "tracker",
            "text": f"Today is {date.today():%A, %d %B %Y}. Saved deadlines:\n" + "\n".join(rows), "score": 1.0}


def deadline_answer(notices, scope, q) -> str:
    """Deterministic answer from the deadline tracker (used when live AI is off)."""
    horizon = 7 if re.search(r"\b(this week|7 days|today|tomorrow)\b", q, re.I) else 30
    items = sorted([n for n in notices if n["deadline"] and (scope is None or n["id"] == scope)
                    and 0 <= ui.days_left(n["deadline"]) <= horizon], key=lambda n: n["deadline"])
    if not items:
        return f"No deadlines in the next {horizon} days in your saved notices."
    lines = [f"- **{ui.fmt_date(n['deadline'], True)}** — {n['title']} ({ui.days_left(n['deadline'])}d left)" for n in items]
    return (f"From your deadline tracker (structured data, not AI) — **{len(items)} deadline(s) in the next {horizon} days:**\n\n"
            + "\n".join(lines))


def render_sources(srcs):
    with st.expander(f"Sources · {len(srcs)} passage{'s' if len(srcs) != 1 else ''}", icon=":material/menu_book:"):
        for i, s in enumerate(srcs):
            demo = " · demo data" if s.get("source") == "demo" else ""
            md(f'<div class="src"><b>[S{i + 1}] {esc(s["title"])}</b> <span class="dim">· {"structured data" if s.get("source") == "tracker" else f"relevance {s['score']:.2f}"}{demo}</span>'
               f'<br>{esc(s["text"][:700]).replace(chr(10), "<br>")}{"…" if len(s["text"]) > 700 else ""}</div>')


# ------------------------------------------------------------------ tasks
def _toggle(tid):
    db.set_task_status(tid, st.session_state[f"t_{tid}"])


def page_tasks():
    tasks = db.get_tasks()
    pending = [t for t in tasks if t["status"] == "pending"]
    done = [t for t in tasks if t["status"] == "done"]
    overdue = [t for t in pending if (ui.days_left(t["deadline"]) or 0) < 0 and t["deadline"]]
    ui.header("Task Manager", "Your action items", "Auto-generated from every analyzed notice. Tick them off as you go.")

    k = st.columns(4, gap="medium")
    with k[0]:
        ui.kpi("Pending", len(pending), "tasks to do", "list", "#3B82F6")
    with k[1]:
        ui.kpi("Overdue", len(overdue), "past their deadline", "alert", "#F43F5E")
    with k[2]:
        ui.kpi("Completed", len(done), "nice work", "check", "#10B981")
    with k[3]:
        pct = round(100 * len(done) / len(tasks)) if tasks else 0
        ui.kpi("Progress", f"{pct}%", "of all tasks completed", "spark", "#8B5CF6")
    st.write("")
    st.progress(pct / 100 if tasks else 0.0)

    with st.expander("Add a custom task", icon=":material/add_task:"):
        with st.form("add_task", clear_on_submit=True, border=False):
            c1, c2, c3 = st.columns([2.2, 1, 1])
            title = c1.text_input("Task", placeholder="e.g. Print resume copies")
            has_dl = c2.date_input("Deadline", value=None, min_value=date.today() - timedelta(days=365))
            pri = c3.selectbox("Priority", ai.PRIORITIES, index=1)
            if st.form_submit_button("Add task", icon=":material/add:"):
                if title.strip():
                    db.add_task(title.strip(), has_dl.isoformat() if has_dl else None, pri)
                    st.toast("Task added", icon="✅")
                    st.rerun()
                else:
                    st.error("Task title can't be empty.")

    view = st.segmented_control("Show", ["Pending", "Completed", "All"], default="Pending", label_visibility="collapsed")
    view = view or "Pending"
    shown = pending if view == "Pending" else done if view == "Completed" else tasks

    def bucket(t):
        if t["status"] == "done":
            return "Completed"
        n = ui.days_left(t["deadline"])
        if n is None:
            return "No deadline"
        return "Overdue" if n < 0 else "Due this week" if n <= 7 else "Later"

    groups = ["Overdue", "Due this week", "Later", "No deadline", "Completed"]
    if not shown:
        md('<div class="info">Nothing here. 🎉</div>')
    for g in groups:
        items = [t for t in shown if bucket(t) == g]
        if not items:
            continue
        md(f'<div class="n2a-side-label" style="margin:1.2rem 0 .4rem">{g} · {len(items)}</div>')
        with st.container(key=f"panel_tasks_{g.replace(' ', '_')}"):
            for t in items:
                c1, c2, c3 = st.columns([6, 2.4, .5], vertical_alignment="center")
                c1.checkbox(t["title"], value=t["status"] == "done", key=f"t_{t['id']}", on_change=_toggle, args=(t["id"],))
                with c1:
                    origin = esc(t["notice_title"] or "Custom task")
                    md(f'<div class="task-meta">{origin} · {ui.fmt_date(t["deadline"])}</div>')
                with c2:
                    md(f'<div style="text-align:right">{ui.priority_badge(t["priority"])} {ui.due_badge(t["deadline"], t["status"] == "done")}</div>')
                if c3.button("", key=f"dt_{t['id']}", icon=":material/close:", help="Delete task"):
                    db.delete_task(t["id"])
                    st.rerun()


# ------------------------------------------------------------------ settings
def page_settings():
    ui.header("Settings", "Configuration & data", "Manage the AI connection and demo dataset.")
    c1, c2 = st.columns(2, gap="medium")
    with c1:
        if AI_ON:
            body = (f'<span class="dot on"></span><b>Connected to Groq</b><br><br>Text model: <code>{esc(ai.text_model_name())}</code>'
                    f'<br>Vision OCR model: <code>{esc(ai._models("vision")[0])}</code><br><br>'
                    '<span class="dim">The key is read from Streamlit secrets / environment and never displayed.</span>')
        else:
            body = ('<span class="dot off"></span><b>No API key configured</b><br><br>To enable live AI analysis, vision OCR and '
                    'generated answers:<br><br>• <b>Locally:</b> put <code>GROQ_API_KEY=...</code> in a <code>.env</code> file<br>'
                    '• <b>Streamlit Cloud:</b> App → Settings → Secrets → <code>GROQ_API_KEY = "..."</code><br><br>'
                    '<span class="dim">Free keys: console.groq.com/keys</span>')
        md(f'<div class="card"><h4>{ui.icon("bolt", 16, "#A78BFA")} AI engine</h4>{body}</div>')
    with c2:
        demo_n = len(db.get_notices("demo"))
        md(f'<div class="card"><h4>{ui.icon("spark", 16, "#F0ABFC")} Demo mode</h4>'
           f'{demo_n} sample notices loaded. Demo notices use hand-written sample analyses and are always labelled '
           '<span class="badge b-demo">Demo data</span> so they are never confused with live AI output.</div>')
        b1, b2 = st.columns(2)
        if b1.button("Reload demo data", icon=":material/refresh:", width="stretch"):
            demo_data.load_demo()
            st.toast("Demo data reloaded", icon="✅")
            st.rerun()
        if b2.button("Remove demo data", icon=":material/delete:", width="stretch"):
            db.clear_source("demo")
            st.toast("Demo data removed")
            st.rerun()

    md(f"""<div class="card"><h4>{ui.icon("list", 16, "#60A5FA")} How it works</h4><ul class="clean">
        <li><b>Extraction</b> — PyMuPDF reads PDF text layers; scanned PDFs & photos are transcribed by a Qwen vision model on Groq.</li>
        <li><b>Analysis</b> — GPT-OSS 120B (via Groq) returns strict JSON: title, category, summary, dates, deadline, eligibility, documents, venue, instructions, action items, priority.</li>
        <li><b>Validation</b> — the JSON is normalised to a fixed schema and every date is checked against the source text; any date not written in the notice is removed.</li>
        <li><b>Assistant</b> — notices are chunked by sentence and indexed with TF-IDF (word + character n-grams); top passages are sent to the LLM with instructions to answer only from them and cite sources.</li>
        <li><b>Storage</b> — notices and tasks persist in SQLite.</li></ul></div>""")


{"Dashboard": page_dashboard, "Analyze Notice": page_analyze, "Notice Library": page_library,
 "AI Assistant": page_assistant, "Tasks": page_tasks, "Settings": page_settings}[st.session_state.page]()
