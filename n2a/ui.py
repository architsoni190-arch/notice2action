"""Design system: global CSS + small HTML components."""
import html
import re
from datetime import date

import streamlit as st

from .db import parse_iso

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap');
:root{
  --bg:#0A0F1F; --bg2:#0E1530; --surface:#121A36; --surface2:#172044; --border:rgba(148,163,255,.10);
  --border2:rgba(148,163,255,.18); --text:#E7EAF6; --muted:#8C94B8; --dim:#5E6790;
  --violet:#8B5CF6; --blue:#3B82F6; --cyan:#22D3EE; --pink:#EC4899;
  --green:#10B981; --amber:#F59E0B; --red:#F43F5E;
  --grad:linear-gradient(135deg,#8B5CF6 0%,#6366F1 45%,#3B82F6 100%);
}
html, body, [class*="css"], .stApp, .stMarkdown, button, input, textarea { font-family:'Inter',system-ui,sans-serif !important; }
.stApp{ background: radial-gradient(1200px 600px at 85% -10%, rgba(99,102,241,.16), transparent 60%),
        radial-gradient(900px 500px at -10% 110%, rgba(139,92,246,.10), transparent 60%), var(--bg); color:var(--text); }
header[data-testid="stHeader"]{ background:transparent; height:0; }
#MainMenu, footer, [data-testid="stToolbar"], [data-testid="stDecoration"]{ display:none !important; }
.block-container{ padding-top:2.2rem !important; padding-bottom:3rem; max-width:1320px; }
h1,h2,h3,h4{ color:var(--text); letter-spacing:-.02em; }
p, li, label, .stMarkdown { color:var(--text); }
code{ font-family:'JetBrains Mono',monospace !important; }

/* Sidebar */
section[data-testid="stSidebar"]{ background:linear-gradient(180deg,#0C1226 0%,#0A0F1F 100%); border-right:1px solid var(--border); }
section[data-testid="stSidebar"] .block-container, section[data-testid="stSidebar"] > div{ padding-top:1.2rem; }
section[data-testid="stSidebar"] .stButton>button{ justify-content:flex-start; border:1px solid transparent; background:transparent;
  color:var(--muted); font-weight:500; padding:.55rem .9rem; border-radius:10px; transition:all .15s ease; }
section[data-testid="stSidebar"] .stButton>button:hover{ background:rgba(139,92,246,.08); color:var(--text); border-color:var(--border); }
section[data-testid="stSidebar"] .stButton>button[kind="primary"]{ background:linear-gradient(135deg,rgba(139,92,246,.22),rgba(59,130,246,.16));
  color:#fff; border:1px solid rgba(139,92,246,.35); box-shadow:inset 3px 0 0 #8B5CF6; }
section[data-testid="stSidebar"] .stButton{ margin-bottom:-.35rem; }
section[data-testid="stSidebar"] .stButton>button > div, section[data-testid="stSidebar"] .stButton>button span{ justify-content:flex-start !important; text-align:left; }
section[data-testid="stSidebar"] .stButton>button{ display:flex; }

/* Buttons */
.stButton>button, .stDownloadButton>button, .stFormSubmitButton>button{ border-radius:10px; font-weight:600; border:1px solid var(--border2);
  background:var(--surface); color:var(--text); transition:all .15s ease; }
.stButton>button:hover, .stDownloadButton>button:hover{ border-color:rgba(139,92,246,.6); color:#fff; transform:translateY(-1px); }
.main .stButton>button[kind="primary"], [data-testid="stMain"] .stButton>button[kind="primary"], .stFormSubmitButton>button{
  background:var(--grad); border:none; color:#fff; box-shadow:0 8px 24px -8px rgba(99,102,241,.7); }

/* Inputs */
.stTextInput input, .stTextArea textarea, .stSelectbox div[data-baseweb="select"]>div, .stDateInput input{
  background:var(--surface) !important; border-color:var(--border2) !important; border-radius:10px !important; color:var(--text) !important; }
[data-testid="stFileUploaderDropzone"]{ background:linear-gradient(135deg,rgba(139,92,246,.08),rgba(59,130,246,.06)) !important;
  border:1.5px dashed rgba(139,92,246,.45) !important; border-radius:16px !important; padding:2.2rem 1.5rem !important; }
[data-testid="stFileUploaderDropzone"]:hover{ border-color:#8B5CF6 !important; background:rgba(139,92,246,.12) !important; }

/* Tabs */
.stTabs [role="tablist"]{ gap:.35rem; background:var(--surface); padding:.35rem; border-radius:12px; border:1px solid var(--border);
  width:fit-content; margin-bottom:1rem; border-bottom:1px solid var(--border) !important; }
.stTabs [role="tablist"]::after, .stTabs .react-aria-SelectionIndicator{ display:none !important; }
.stTabs [data-testid="stTab"]{ padding:.45rem 1rem; border-radius:9px; color:var(--muted); font-weight:500; cursor:pointer; transition:all .15s; margin:0; }
.stTabs [data-testid="stTab"] p{ font-size:.88rem; font-weight:600; }
.stTabs [data-testid="stTab"]:hover{ color:var(--text); background:rgba(139,92,246,.08); }
.stTabs [data-testid="stTab"][aria-selected="true"]{ background:var(--grad) !important; color:#fff !important; box-shadow:0 6px 18px -8px rgba(99,102,241,.8); }

/* Expander, containers, chat */
[data-testid="stExpander"]{ background:var(--surface); border:1px solid var(--border); border-radius:14px; }
[data-testid="stExpander"] summary{ font-weight:600; }
div[data-testid="stVerticalBlockBorderWrapper"]:has(> div > div > .card-marker), .st-key-card{ background:var(--surface); }
[data-testid="stChatMessage"]{ background:var(--surface); border:1px solid var(--border); border-radius:14px; padding:1rem 1.1rem; }
[data-testid="stChatInput"] textarea{ background:var(--surface) !important; }
[data-testid="stStatusWidget"], [data-testid="stStatus"]{ border-radius:12px; }
[data-testid="stMetric"]{ background:var(--surface); border:1px solid var(--border); border-radius:14px; padding:1rem; }
.stCheckbox label p{ font-weight:500; }
.stProgress > div > div > div > div{ background:var(--grad); }

/* Components */
.n2a-brand{ display:flex; align-items:center; gap:.7rem; padding:.2rem .4rem 1.2rem; }
.n2a-logo{ width:38px; height:38px; border-radius:11px; background:var(--grad); display:grid; place-items:center;
  box-shadow:0 8px 24px -6px rgba(139,92,246,.7); }
.n2a-brand h3{ margin:0; font-size:1.02rem; font-weight:800; letter-spacing:.02em; }
.n2a-brand p{ margin:0; font-size:.72rem; color:var(--muted); }
.n2a-side-label{ font-size:.68rem; letter-spacing:.12em; text-transform:uppercase; color:var(--dim); font-weight:700; margin:1rem .5rem .5rem; }
.n2a-status{ border:1px solid var(--border); background:var(--surface); border-radius:12px; padding:.75rem .85rem; font-size:.78rem; color:var(--muted); margin-top:.6rem; }
.n2a-status b{ color:var(--text); }
.dot{ display:inline-block; width:8px; height:8px; border-radius:50%; margin-right:.45rem; vertical-align:middle; }
.dot.on{ background:var(--green); box-shadow:0 0 0 4px rgba(16,185,129,.18); }
.dot.off{ background:var(--amber); box-shadow:0 0 0 4px rgba(245,158,11,.18); }

.n2a-header{ display:flex; justify-content:space-between; align-items:flex-end; gap:1rem; margin-bottom:1.4rem; flex-wrap:wrap; }
.n2a-eyebrow{ font-size:.75rem; font-weight:700; letter-spacing:.14em; text-transform:uppercase;
  background:var(--grad); -webkit-background-clip:text; -webkit-text-fill-color:transparent; margin-bottom:.35rem; }
.n2a-header h1{ font-size:2rem; font-weight:800; margin:0; padding:0; line-height:1.15; }
.n2a-header p{ color:var(--muted); margin:.4rem 0 0; font-size:.95rem; }
.n2a-pill{ display:inline-flex; align-items:center; gap:.4rem; padding:.42rem .8rem; border-radius:999px; border:1px solid var(--border2);
  background:var(--surface); font-size:.8rem; color:var(--muted); white-space:nowrap; }

.kpi{ position:relative; overflow:hidden; background:linear-gradient(180deg,var(--surface2),var(--surface)); border:1px solid var(--border);
  border-radius:16px; padding:1.15rem 1.2rem; height:100%; transition:transform .15s, border-color .15s; }
.kpi:hover{ transform:translateY(-2px); border-color:var(--border2); }
.kpi::after{ content:""; position:absolute; right:-30px; top:-30px; width:110px; height:110px; border-radius:50%; background:var(--accent); opacity:.13; filter:blur(8px); }
.kpi .ic{ width:38px; height:38px; border-radius:10px; display:grid; place-items:center; background:color-mix(in srgb,var(--accent) 18%,transparent); color:var(--accent); }
.kpi .lbl{ color:var(--muted); font-size:.82rem; font-weight:500; margin-top:.85rem; }
.kpi .val{ font-size:2rem; font-weight:800; letter-spacing:-.03em; margin-top:.1rem; line-height:1.1; }
.kpi .sub{ font-size:.76rem; color:var(--dim); margin-top:.3rem; }

.card{ background:var(--surface); border:1px solid var(--border); border-radius:16px; padding:1.15rem 1.25rem; margin-bottom:.9rem; }
.card h4{ margin:0 0 .8rem; font-size:.95rem; font-weight:700; display:flex; align-items:center; gap:.5rem; }
.card-title{ font-size:1rem; font-weight:700; margin:0 0 .2rem; }
.muted{ color:var(--muted); } .dim{ color:var(--dim); font-size:.8rem; }

.badge{ display:inline-flex; align-items:center; gap:.3rem; padding:.18rem .55rem; border-radius:999px; font-size:.7rem; font-weight:700;
  letter-spacing:.02em; border:1px solid; white-space:nowrap; }
.b-high{ color:#FDA4AF; background:rgba(244,63,94,.12); border-color:rgba(244,63,94,.35); }
.b-medium{ color:#FCD34D; background:rgba(245,158,11,.12); border-color:rgba(245,158,11,.35); }
.b-low{ color:#6EE7B7; background:rgba(16,185,129,.12); border-color:rgba(16,185,129,.35); }
.b-cat{ color:#C4B5FD; background:rgba(139,92,246,.12); border-color:rgba(139,92,246,.35); }
.b-ai{ color:#93C5FD; background:rgba(59,130,246,.14); border-color:rgba(59,130,246,.4); }
.b-demo{ color:#F0ABFC; background:rgba(217,70,239,.12); border-color:rgba(217,70,239,.35); }
.b-heur{ color:#FCD34D; background:rgba(245,158,11,.10); border-color:rgba(245,158,11,.3); }
.b-done{ color:#6EE7B7; background:rgba(16,185,129,.12); border-color:rgba(16,185,129,.35); }
.b-over{ color:#fff; background:rgba(244,63,94,.85); border-color:transparent; }
.b-soon{ color:#FDA4AF; background:rgba(244,63,94,.12); border-color:rgba(244,63,94,.35); }
.b-week{ color:#FCD34D; background:rgba(245,158,11,.12); border-color:rgba(245,158,11,.35); }
.b-later{ color:#A5B4FC; background:rgba(99,102,241,.12); border-color:rgba(99,102,241,.35); }
.b-none{ color:var(--muted); background:rgba(148,163,255,.06); border-color:var(--border2); }

.row{ display:flex; align-items:center; gap:.85rem; padding:.75rem 0; border-bottom:1px solid var(--border); }
.row:last-child{ border-bottom:none; }
.row .date{ min-width:52px; text-align:center; border-radius:11px; padding:.35rem .2rem; background:var(--surface2); border:1px solid var(--border); }
.row .date .m{ font-size:.62rem; color:var(--muted); text-transform:uppercase; font-weight:700; letter-spacing:.08em; }
.row .date .d{ font-size:1.15rem; font-weight:800; line-height:1.1; }
.row .body{ flex:1; min-width:0; }
.row .t{ font-weight:600; font-size:.9rem; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.row .s{ font-size:.76rem; color:var(--muted); margin-top:.15rem; }

.hero-result{ background:linear-gradient(135deg,rgba(139,92,246,.16),rgba(59,130,246,.10)); border:1px solid rgba(139,92,246,.3);
  border-radius:18px; padding:1.4rem 1.5rem; margin-bottom:1rem; }
.hero-result h2{ margin:.55rem 0 .5rem; font-size:1.45rem; font-weight:800; line-height:1.25; }
.hero-result p{ color:#C9CEE6; margin:0; line-height:1.6; }
.facts{ display:grid; grid-template-columns:repeat(auto-fit,minmax(180px,1fr)); gap:.75rem; margin-top:1.1rem; }
.fact{ background:rgba(10,15,31,.45); border:1px solid var(--border); border-radius:12px; padding:.7rem .85rem; }
.fact .k{ font-size:.68rem; text-transform:uppercase; letter-spacing:.1em; color:var(--muted); font-weight:700; }
.fact .v{ font-size:.92rem; font-weight:600; margin-top:.2rem; }
ul.clean{ list-style:none; padding:0; margin:0; }
ul.clean li{ position:relative; padding:.38rem 0 .38rem 1.4rem; font-size:.88rem; color:#D5D9EE; line-height:1.45; }
ul.clean li::before{ content:""; position:absolute; left:.2rem; top:.82rem; width:7px; height:7px; border-radius:2px; background:var(--grad); }
ul.check li::before{ content:"✓"; background:none; color:var(--green); top:.35rem; left:0; font-weight:800; width:auto; height:auto; }
.empty{ color:var(--dim); font-size:.85rem; font-style:italic; }
.timeline{ border-left:2px solid rgba(139,92,246,.35); margin-left:.4rem; padding-left:1rem; }
.timeline .ti{ position:relative; padding:.35rem 0; }
.timeline .ti::before{ content:""; position:absolute; left:-1.42rem; top:.75rem; width:10px; height:10px; border-radius:50%; background:#8B5CF6; box-shadow:0 0 0 4px rgba(139,92,246,.2); }
.timeline .ti.past::before{ background:var(--dim); box-shadow:none; }
.timeline .ti .td{ font-size:.75rem; color:var(--muted); font-weight:600; }
.timeline .ti .tl{ font-size:.88rem; font-weight:500; }
.warn{ background:rgba(245,158,11,.08); border:1px solid rgba(245,158,11,.3); border-radius:12px; padding:.7rem .9rem; font-size:.82rem; color:#FCD34D; margin-bottom:.8rem; }
.info{ background:rgba(59,130,246,.08); border:1px solid rgba(59,130,246,.3); border-radius:12px; padding:.75rem .95rem; font-size:.85rem; color:#BFDBFE; margin-bottom:1rem; }
.src{ background:var(--surface2); border:1px solid var(--border); border-left:3px solid #8B5CF6; border-radius:10px; padding:.6rem .8rem; margin:.4rem 0; font-size:.8rem; color:#C9CEE6; }
.src b{ color:#fff; }
.steps{ display:flex; gap:.6rem; flex-wrap:wrap; margin:.2rem 0 1.2rem; }
.step{ flex:1; min-width:150px; display:flex; gap:.6rem; align-items:center; background:var(--surface); border:1px solid var(--border); border-radius:12px; padding:.65rem .8rem; }
.step .n{ width:26px; height:26px; border-radius:8px; background:var(--grad); display:grid; place-items:center; font-weight:800; font-size:.78rem; color:#fff; flex-shrink:0; }
.step .x{ font-size:.8rem; color:var(--muted); line-height:1.25; } .step .x b{ color:var(--text); display:block; font-size:.85rem; }
div[class*="st-key-sug_"] button{ justify-content:flex-start; text-align:left; font-weight:500; font-size:.84rem; color:var(--muted); }
div[class*="st-key-sug_"] button div{ justify-content:flex-start !important; }
.task-meta{ font-size:.75rem; color:var(--muted); margin-top:-.4rem; margin-bottom:.4rem; padding-left:1.8rem; }
@media (max-width: 768px){ .n2a-header h1{ font-size:1.5rem; } .block-container{ padding-left:1rem; padding-right:1rem; } }
</style>
"""

ICONS = {
    "file": '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6M16 13H8M16 17H8M10 9H8"/>',
    "clock": '<circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/>',
    "alert": '<path d="M10.29 3.86 1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/><path d="M12 9v4M12 17h.01"/>',
    "check": '<path d="M9 11l3 3L22 4"/><path d="M21 12v7a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11"/>',
    "spark": '<path d="M12 3l1.9 5.8L20 10l-6.1 1.2L12 17l-1.9-5.8L4 10l6.1-1.2z"/><path d="M19 17l.8 2.2L22 20l-2.2.8L19 23l-.8-2.2L16 20l2.2-.8z"/>',
    "cal": '<rect x="3" y="4" width="18" height="18" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/>',
    "list": '<path d="M8 6h13M8 12h13M8 18h13M3 6h.01M3 12h.01M3 18h.01"/>',
    "pie": '<path d="M21.21 15.89A10 10 0 1 1 8 2.83"/><path d="M22 12A10 10 0 0 0 12 2v10z"/>',
    "bolt": '<path d="M13 2 3 14h9l-1 8 10-12h-9z"/>',
}


CAT_COLORS = {"Placement": "#338ced", "Examination": "#e76624", "Scholarship": "#00a888", "Fees": "#d28e05",
              "Event": "#e24d8b", "Workshop": "#0aac23", "Internship": "#9887ef", "Academic": "#eb6263",
              "Hostel": "#8C94B8", "General": "#5E6790"}


def icon(name: str, size: int = 18, color: str = "currentColor") -> str:
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" '
            f'stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</svg>')


def esc(s) -> str:
    return html.escape(str(s)) if s is not None else ""


def md(markup: str):
    """Render HTML via st.markdown, stripping indentation so markdown doesn't treat it as code."""
    st.markdown(re.sub(r"\n\s*", " ", markup), unsafe_allow_html=True)


def inject_css():
    st.markdown(CSS, unsafe_allow_html=True)


# ------------------------------------------------------------------ atoms
def priority_badge(p: str | None) -> str:
    p = p or "Medium"
    return f'<span class="badge b-{p.lower()}">{esc(p)}</span>'


def cat_badge(c: str | None) -> str:
    return f'<span class="badge b-cat">{esc(c or "General")}</span>'


def source_badge(src: str) -> str:
    return {"ai": '<span class="badge b-ai">✦ Live AI</span>',
            "demo": '<span class="badge b-demo">Demo data</span>',
            "heuristic": '<span class="badge b-heur">Rule-based</span>'}.get(src, "")


def days_left(deadline: str | None) -> int | None:
    d = parse_iso(deadline)
    return (d - date.today()).days if d else None


def due_badge(deadline: str | None, done: bool = False) -> str:
    if done:
        return '<span class="badge b-done">Completed</span>'
    n = days_left(deadline)
    if n is None:
        return '<span class="badge b-none">No deadline</span>'
    if n < 0:
        return f'<span class="badge b-over">Overdue {-n}d</span>'
    if n == 0:
        return '<span class="badge b-over">Due today</span>'
    if n <= 3:
        return f'<span class="badge b-soon">{n}d left</span>'
    if n <= 7:
        return f'<span class="badge b-week">{n}d left</span>'
    return f'<span class="badge b-later">{n}d left</span>'


def fmt_date(s: str | None, long: bool = False) -> str:
    d = parse_iso(s)
    if not d:
        return "—"
    return d.strftime("%a, %d %b %Y" if long else "%d %b %Y")


# ------------------------------------------------------------------ blocks
def header(eyebrow: str, title: str, subtitle: str, right: str = ""):
    md(f"""<div class="n2a-header"><div><div class="n2a-eyebrow">{esc(eyebrow)}</div><h1>{esc(title)}</h1>
        <p>{esc(subtitle)}</p></div><div>{right}</div></div>""")


def kpi(label: str, value, sub: str, ic: str, accent: str):
    md(f"""<div class="kpi" style="--accent:{accent}"><div class="ic">{icon(ic, 20)}</div>
        <div class="lbl">{esc(label)}</div><div class="val">{esc(value)}</div><div class="sub">{esc(sub)}</div></div>""")


def date_row(deadline: str | None, title: str, sub_html: str, right_html: str) -> str:
    d = parse_iso(deadline)
    box = (f'<div class="date"><div class="m">{d.strftime("%b")}</div><div class="d">{d.day}</div></div>' if d
           else '<div class="date"><div class="m">—</div><div class="d">·</div></div>')
    return (f'<div class="row">{box}<div class="body"><div class="t">{esc(title)}</div><div class="s">{sub_html}</div></div>'
            f'<div>{right_html}</div></div>')


def bullet_list(items: list[str], cls: str = "clean", empty: str = "Not mentioned in the notice") -> str:
    if not items:
        return f'<div class="empty">{esc(empty)}</div>'
    return f'<ul class="{cls}">' + "".join(f"<li>{esc(i)}</li>" for i in items) + "</ul>"


def render_analysis(a: dict, source: str, warnings: list[str] | None = None):
    """Full structured view of an analysed notice."""
    for w in warnings or []:
        md(f'<div class="warn">⚠ {esc(w)}</div>')
    dl = a.get("deadline")
    n = days_left(dl)
    countdown = "—" if n is None else ("Today" if n == 0 else (f"{n} days" if n > 0 else f"{-n} days ago"))
    md(f"""<div class="hero-result">
        <div style="display:flex;gap:.4rem;flex-wrap:wrap">{source_badge(source)}{cat_badge(a.get('category'))}{priority_badge(a.get('priority'))}{due_badge(dl)}</div>
        <h2>{esc(a.get('title'))}</h2><p>{esc(a.get('summary') or 'No summary available.')}</p>
        <div class="facts">
          <div class="fact"><div class="k">Deadline</div><div class="v">{fmt_date(dl, True)}</div></div>
          <div class="fact"><div class="k">Time left</div><div class="v">{countdown}</div></div>
          <div class="fact"><div class="k">Venue</div><div class="v">{esc(a.get('venue') or 'Not mentioned')}</div></div>
          <div class="fact"><div class="k">Action items</div><div class="v">{len(a.get('action_items') or [])} tasks</div></div>
        </div></div>""")

    c1, c2 = st.columns([1, 1], gap="medium")
    with c1:
        dates = sorted(a.get("important_dates") or [], key=lambda x: x["date"])
        if dates:
            today = date.today().isoformat()
            tl = "".join(f'<div class="ti {"past" if x["date"] < today else ""}"><div class="td">{fmt_date(x["date"], True)}</div>'
                         f'<div class="tl">{esc(x["label"])}</div></div>' for x in dates)
            tl = f'<div class="timeline">{tl}</div>'
        else:
            tl = '<div class="empty">No explicit dates in the notice</div>'
        md(f'<div class="card"><h4>{icon("cal", 16, "#A78BFA")} Important dates</h4>{tl}</div>')
        md(f'<div class="card"><h4>{icon("check", 16, "#34D399")} Action items</h4>{bullet_list(a.get("action_items"), "clean check", "No actions required")}</div>')
    with c2:
        md(f'<div class="card"><h4>{icon("list", 16, "#60A5FA")} Eligibility</h4>{bullet_list(a.get("eligibility"))}</div>')
        md(f'<div class="card"><h4>{icon("file", 16, "#F0ABFC")} Required documents</h4>{bullet_list(a.get("required_documents"), empty="No documents mentioned")}</div>')
        md(f'<div class="card"><h4>{icon("alert", 16, "#FBBF24")} Important instructions</h4>{bullet_list(a.get("instructions"), empty="No special instructions")}</div>')
