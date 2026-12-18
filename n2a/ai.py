"""LLM layer (Groq LLMs): notice analysis, grounded Q&A, vision OCR.

Also contains a clearly-labelled heuristic analyzer used only when no API key is configured.
"""
import base64
import json
import os
import re
from datetime import date

from dotenv import load_dotenv

load_dotenv()

CATEGORIES = ["Placement", "Internship", "Scholarship", "Examination", "Fees",
              "Event", "Workshop", "Academic", "Hostel", "General"]
PRIORITIES = ["High", "Medium", "Low"]

# Groq retired its Llama 3.x / Llama 4 chat models; these are the current production models.
TEXT_MODELS = ["openai/gpt-oss-120b", "qwen/qwen3.8-27b", "openai/gpt-oss-20b"]
VISION_MODELS = ["qwen/qwen3.8-27b"]
MAX_INPUT_CHARS = 14000


# ---------------------------------------------------------------- config
def _secret(name: str):
    val = os.getenv(name)
    if val:
        return val
    try:
        import streamlit as st
        return st.secrets.get(name)
    except Exception:
        return None


def api_key():
    return _secret("GROQ_API_KEY")


def is_configured() -> bool:
    k = api_key()
    return bool(k) and not k.startswith("your_")


def _models(kind: str) -> list[str]:
    override = _secret("GROQ_MODEL" if kind == "text" else "GROQ_VISION_MODEL")
    base = TEXT_MODELS if kind == "text" else VISION_MODELS
    return ([override] if override else []) + [m for m in base if m != override]


def text_model_name() -> str:
    return _models("text")[0]


def _client():
    from groq import Groq
    return Groq(api_key=api_key(), timeout=60, max_retries=2)


def _chat(messages, kind="text", json_mode=False, temperature=0.1, max_tokens=1800) -> str:
    """Call Groq, falling back to the next model if one is unavailable/decommissioned."""
    client = _client()
    last_err = None
    for model in _models(kind):
        try:
            kwargs = dict(model=model, messages=messages, temperature=temperature, max_tokens=max_tokens)
            if json_mode:
                kwargs["response_format"] = {"type": "json_object"}
            if model.startswith("openai/gpt-oss"):
                kwargs["reasoning_effort"] = "low"
                kwargs["max_tokens"] = max_tokens + 1500  # room for reasoning tokens
            elif model.startswith("qwen/"):
                kwargs["reasoning_format"] = "hidden"
            resp = client.chat.completions.create(**kwargs)
            out = resp.choices[0].message.content or ""
            return re.sub(r"[\u200b-\u200d\u2060\ufeff]", "", out)
        except Exception as e:  # noqa: BLE001
            msg = str(e).lower()
            last_err = e
            if any(s in msg for s in ("model", "decommission", "not found", "does not exist")) and "api key" not in msg:
                continue
            raise
    raise last_err


# ---------------------------------------------------------------- date helpers
MONTHS = ["january", "february", "march", "april", "may", "june", "july",
          "august", "september", "october", "november", "december"]
_MON_RE = r"(jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|june?|july?|aug(?:ust)?|sep(?:t(?:ember)?)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)"


def _mon_num(s: str) -> int:
    s = s.lower()[:3]
    return [m[:3] for m in MONTHS].index(s) + 1


def find_dates(text: str, today: date | None = None) -> list[tuple[date, int, int]]:
    """Find explicit dates in text. Returns (date, start, end). Day-first numeric format (India)."""
    today = today or date.today()
    found = []
    pats = [
        (rf"\b(\d{{1,2}})(?:st|nd|rd|th)?\s*(?:of\s+)?{_MON_RE}\b\.?,?\s*(\d{{4}})?", "dmy"),
        (rf"\b{_MON_RE}\.?\s+(\d{{1,2}})(?!\d)(?:st|nd|rd|th)?,?\s*(\d{{4}})?", "mdy"),
        (r"\b(\d{1,2})[/\-.](\d{1,2})[/\-.](\d{2,4})\b", "num"),
        (r"\b(\d{4})-(\d{2})-(\d{2})\b", "iso"),
    ]
    for pat, kind in pats:
        for m in re.finditer(pat, text, flags=re.I):
            try:
                if kind == "dmy":
                    d, mo, y = int(m.group(1)), _mon_num(m.group(2)), m.group(3)
                elif kind == "mdy":
                    mo, d, y = _mon_num(m.group(1)), int(m.group(2)), m.group(3)
                elif kind == "num":
                    d, mo, y = int(m.group(1)), int(m.group(2)), m.group(3)
                    if len(y) == 2:
                        y = "20" + y
                else:
                    y, mo, d = m.group(1), int(m.group(2)), int(m.group(3))
                if y:
                    dt = date(int(y), mo, d)
                else:  # no year: assume the next occurrence relative to today
                    dt = date(today.year, mo, d)
                    if (today - dt).days > 60:
                        dt = date(today.year + 1, mo, d)
                found.append((dt, m.start(), m.end()))
            except (ValueError, IndexError):
                continue
    found.sort(key=lambda x: (x[1], -x[2]))
    out, last_end = [], -1
    for f in found:  # drop overlapping matches
        if f[1] >= last_end:
            out.append(f)
            last_end = f[2]
    return out


def date_grounded(d: date, text: str) -> bool:
    """True if the given date is explicitly written somewhere in the source text."""
    return any(fd == d or (fd.day == d.day and fd.month == d.month) for fd, _, _ in find_dates(text))


# ---------------------------------------------------------------- validation
def _as_list(v) -> list[str]:
    if v is None:
        return []
    if isinstance(v, str):
        v = [v] if v.strip() else []
    out = []
    for x in v if isinstance(v, list) else []:
        if isinstance(x, dict):
            x = " — ".join(str(y) for y in x.values() if y)
        x = str(x).strip(" -•\n\t")
        if x and x.lower() not in ("null", "none", "n/a", "not mentioned", "not specified"):
            out.append(x[:300])
    return out


def _as_str(v) -> str | None:
    if v is None:
        return None
    v = str(v).strip()
    return None if not v or v.lower() in ("null", "none", "n/a", "not mentioned", "not specified") else v


def _as_date(v) -> date | None:
    v = _as_str(v)
    if not v:
        return None
    try:
        return date.fromisoformat(v[:10])
    except ValueError:
        f = find_dates(v)
        return f[0][0] if f else None


def validate_analysis(data: dict, source_text: str) -> tuple[dict, list[str]]:
    """Normalise LLM JSON to our schema and strip any date not present in the source text."""
    warnings = []
    if not isinstance(data, dict):
        raise ValueError("AI response was not a JSON object")

    cat = _as_str(data.get("category")) or "General"
    cat = next((c for c in CATEGORIES if c.lower() == cat.lower()), None) or \
        next((c for c in CATEGORIES if c.lower() in cat.lower()), "General")
    pri = (_as_str(data.get("priority")) or "Medium").capitalize()
    pri = pri if pri in PRIORITIES else "Medium"

    dates = []
    for item in data.get("important_dates") or []:
        if not isinstance(item, dict):
            continue
        d = _as_date(item.get("date"))
        label = _as_str(item.get("label") or item.get("event")) or "Date"
        if d is None:
            continue
        if not date_grounded(d, source_text):
            warnings.append(f"Removed date '{label}: {d}' — it does not appear in the notice text.")
            continue
        dates.append({"label": label[:120], "date": d.isoformat()})

    deadline = _as_date(data.get("deadline"))
    if deadline and not date_grounded(deadline, source_text):
        warnings.append(f"Removed deadline {deadline} — it does not appear in the notice text.")
        deadline = None

    out = {
        "title": (_as_str(data.get("title")) or "Untitled notice")[:140],
        "category": cat,
        "summary": _as_str(data.get("summary")) or "",
        "important_dates": dates,
        "deadline": deadline.isoformat() if deadline else None,
        "eligibility": _as_list(data.get("eligibility")),
        "required_documents": _as_list(data.get("required_documents")),
        "venue": _as_str(data.get("venue")),
        "instructions": _as_list(data.get("instructions") or data.get("important_instructions")),
        "action_items": _as_list(data.get("action_items"))[:8],
        "priority": pri,
    }
    return out, warnings


# ---------------------------------------------------------------- analysis
ANALYSIS_PROMPT = """You are an assistant that reads official college notices for students.
Today's date is {today}. Extract information ONLY from the notice text.

Return a single JSON object with exactly these keys:
{{
  "title": "short descriptive title of the notice",
  "category": one of {cats},
  "summary": "2-3 sentence plain-English summary of what the student needs to know",
  "important_dates": [{{"label": "what happens", "date": "YYYY-MM-DD"}}],
  "deadline": "YYYY-MM-DD of the main action deadline for students, or null",
  "eligibility": ["who can apply / criteria"],
  "required_documents": ["document"],
  "venue": "place, room or online link, or null",
  "instructions": ["important instruction"],
  "action_items": ["short imperative task a student must do, e.g. 'Register on the placement portal'"],
  "priority": "High" | "Medium" | "Low"
}}

STRICT RULES:
- Never invent information. If something is not stated, use null or an empty list.
- Only include dates that are explicitly written in the notice. If the year is missing, infer the nearest upcoming year.
- Priority: High if the deadline is within 7 days of today or the notice is mandatory/penalty-bearing; Low for optional/informational; else Medium.
- Action items must be concrete, max 6, each under 15 words.

NOTICE TEXT:
\"\"\"
{text}
\"\"\""""


def analyze_with_ai(text: str) -> tuple[dict, list[str]]:
    prompt = ANALYSIS_PROMPT.format(today=date.today().isoformat(), cats=json.dumps(CATEGORIES),
                                    text=text[:MAX_INPUT_CHARS])
    raw = _chat([{"role": "system", "content": "You output only valid JSON."},
                 {"role": "user", "content": prompt}], json_mode=True)
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        m = re.search(r"\{.*\}", raw, re.S)
        if not m:
            raise ValueError("The AI did not return valid JSON. Please try again.")
        data = json.loads(m.group(0))
    return validate_analysis(data, text)


_CAT_KEYWORDS = {
    "Placement": ["placement", "recruitment", "campus drive", "ctc", "package", "hiring", "recruiter"],
    "Internship": ["internship", "intern", "stipend", "summer training"],
    "Scholarship": ["scholarship", "fellowship", "financial aid", "fee waiver", "merit-cum-means"],
    "Examination": ["examination", "exam", "admit card", "hall ticket", "question paper", "invigilat", "backlog"],
    "Fees": ["fee", "fees", "payment", "late fine", "challan", "dues"],
    "Workshop": ["workshop", "seminar", "guest lecture", "webinar", "bootcamp"],
    "Event": ["fest", "hackathon", "competition", "event", "celebration", "cultural", "sports meet"],
    "Hostel": ["hostel", "mess", "warden"],
    "Academic": ["attendance", "syllabus", "timetable", "semester", "registration", "course"],
}


def unwrap(text: str) -> str:
    """Join hard-wrapped lines (common in PDFs) while keeping real line breaks."""
    out = []
    for line in text.split("\n"):
        prev = out[-1] if out else ""
        wrapped = prev and not re.search(r"[.:!?]\s*$", prev) and (len(prev) >= 70 or re.match(r"^[a-z0-9(]", line))
        if wrapped and line.strip():
            out[-1] = prev.rstrip() + " " + line.strip()
        else:
            out.append(line)
    return "\n".join(out)


_HEADER = re.compile(r"^(ref|no\.|date|dated|subject|sub|notice)\b|(department|cell|section|office|committee|administration|examinations)$", re.I)


def analyze_heuristic(text: str) -> tuple[dict, list[str]]:
    """Rule-based extraction used when no API key is configured. Clearly labelled in the UI."""
    body = unwrap(text)
    lines = [l.strip() for l in text.splitlines() if l.strip()]  # titles come from original lines
    low = body.lower()
    title = next((l for l in lines if 12 < len(l) < 120 and not l.isupper() and not _HEADER.search(l)), "Untitled notice")
    for l in lines:
        if re.match(r"^(subject|sub|re|notice)\s*[:\-]", l, re.I):
            title = re.sub(r"^(subject|sub|re|notice)\s*[:\-]\s*", "", l, flags=re.I)
            break
    scores = {c: sum(low.count(k) for k in kws) for c, kws in _CAT_KEYWORDS.items()}
    category = max(scores, key=scores.get) if max(scores.values()) else "General"

    sentences = [x.strip(" -•\t") for x in re.split(r"(?<=[.!?])\s+(?=[A-Z])|\n", body) if x.strip(" -•\t")]
    content = [x for x in sentences if len(x) > 35 and not _HEADER.search(x) and not x.isupper() and title not in x]

    dates, deadline, seen = [], None, set()
    for sent in sentences:
        for d, s0, e0 in find_dates(sent):
            if re.match(r"^(date|dated)\b", sent, re.I) or re.search(r"\b(date|dated)\s*[:\-]?\s*$", sent[:s0], re.I):
                label = "Notice issued"
            else:
                label = re.sub(r"\s+", " ", (sent[:s0] + sent[e0:])).strip(" ,.;:-–")
                label = re.sub(r"\b(on or before|latest by|before|by|on|from|till|until)\s*$", "", label, flags=re.I).strip(" ,.;:-–")
                label = (label[:90] + "…") if len(label) > 90 else label or "Date"
            if (d, label) in seen:
                continue
            seen.add((d, label))
            dates.append({"label": label[0].upper() + label[1:], "date": d.isoformat()})
            if deadline is None and re.search(r"(last date|deadline|on or before|latest by|before|\bby\b|till|until|\bdue\b)", sent[:s0], re.I):
                deadline = d.isoformat()
    if deadline is None:
        upcoming = sorted(x["date"] for x in dates if x["date"] >= date.today().isoformat() and x["label"] != "Notice issued")
        deadline = upcoming[0] if upcoming else None

    actions = [x for x in content if re.search(r"\b(must|should|are required to|submit|register|apply|pay|bring|report|fill|upload)\b", x, re.I)
               and len(x) < 220][:6]
    docs = []
    m = re.search(r"(?:documents?(?: required)?|required)\s*:\s*([^\n]+)", body, re.I)
    if m:
        docs = [d.strip(" -•\t.") for d in re.split(r";|,(?![^()]*\))", m.group(1)) if len(d.strip(" -•\t.")) > 2][:8]
    venue = None
    m = re.search(r"\bvenue\s*[:\-]\s*([^\n]+)", body, re.I) or re.search(r"\b(?:held|conducted) (?:at|in) (?:the )?([A-Z][^.\n]{3,80})", body)
    if m:
        venue = m.group(1).strip(" .")[:150]
    elig = []
    m = re.search(r"eligib\w*(?: criteria)?\s*[:\-]\s*([^\n]*)((?:\n\s*[-•].+)*)", body, re.I)
    if m:
        bullets = [b.strip(" -•\t") for b in m.group(2).splitlines() if b.strip(" -•\t")]
        elig = bullets or [e.strip(" .") for e in re.split(r";|\.\s", m.group(1)) if len(e.strip(" .")) > 3][:5]
    instructions = [x for x in content if re.search(r"\b(not be|not allowed|will be rejected|late fee|late fine|mandatory|debarred|cancelled)\b", x, re.I)
                    and x not in actions][:4]

    days = (date.fromisoformat(deadline) - date.today()).days if deadline else None
    priority = "High" if days is not None and days <= 7 else ("Medium" if deadline else "Low")
    summary = " ".join(content[:2])[:400]
    data = {"title": title, "category": category, "summary": summary, "important_dates": dates,
            "deadline": deadline, "eligibility": elig, "required_documents": docs, "venue": venue,
            "instructions": instructions, "action_items": actions, "priority": priority}
    return validate_analysis(data, text)


def analyze(text: str) -> tuple[dict, list[str], str]:
    """Returns (analysis, warnings, source) where source is 'ai' or 'heuristic'."""
    if is_configured():
        a, w = analyze_with_ai(text)
        return a, w, "ai"
    a, w = analyze_heuristic(text)
    return a, w, "heuristic"


# ---------------------------------------------------------------- grounded Q&A
QA_SYSTEM = """You are Notice2Action's assistant. Answer the student's question using ONLY the notice excerpts provided.
- Cite the excerpts you used like [S1], [S2].
- Be concise and practical (bullets are fine). Include exact dates, amounts and venues when present.
- If the excerpts do not contain the answer, reply exactly: "I couldn't find this in your uploaded notices." and nothing else.
- Never use outside knowledge or guess."""


def answer_question(question: str, contexts: list[dict], history: list[dict] | None = None) -> str:
    ctx = "\n\n".join(f"[S{i + 1}] Notice: {c['title']} (id {c['notice_id']})\n{c['text']}" for i, c in enumerate(contexts))
    msgs = [{"role": "system", "content": QA_SYSTEM}]
    for h in (history or [])[-4:]:
        msgs.append({"role": h["role"], "content": h["content"][:1500]})
    msgs.append({"role": "user", "content": f"Today is {date.today().isoformat()}.\n\nNOTICE EXCERPTS:\n{ctx}\n\nQUESTION: {question}"})
    return _chat(msgs, temperature=0.2, max_tokens=700)


# ---------------------------------------------------------------- vision OCR
def ocr_image(img_bytes: bytes, mime: str = "image/png") -> str:
    b64 = base64.b64encode(img_bytes).decode()
    msgs = [{"role": "user", "content": [
        {"type": "text", "text": "Transcribe ALL text in this college notice image exactly as written, preserving line breaks. Output only the transcribed text."},
        {"type": "image_url", "image_url": {"url": f"data:{mime};base64,{b64}"}},
    ]}]
    return _chat(msgs, kind="vision", temperature=0, max_tokens=2500)
