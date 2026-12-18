"""SQLite persistence for notices and tasks."""
import json
import os
import sqlite3
from contextlib import contextmanager
from datetime import date, datetime

DB_PATH = os.getenv("N2A_DB_PATH", os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "notice2action.db"))

SCHEMA = """
CREATE TABLE IF NOT EXISTS notices (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    category TEXT,
    summary TEXT,
    deadline TEXT,
    priority TEXT,
    source TEXT NOT NULL,          -- 'demo' | 'ai' | 'heuristic'
    filename TEXT,
    raw_text TEXT,
    analysis_json TEXT,
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    notice_id INTEGER REFERENCES notices(id) ON DELETE CASCADE,
    title TEXT NOT NULL,
    deadline TEXT,
    priority TEXT,
    status TEXT NOT NULL DEFAULT 'pending',
    created_at TEXT NOT NULL,
    completed_at TEXT
);
"""


@contextmanager
def conn():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    c = sqlite3.connect(DB_PATH)
    c.row_factory = sqlite3.Row
    c.execute("PRAGMA foreign_keys = ON")
    try:
        yield c
        c.commit()
    finally:
        c.close()


def init_db():
    with conn() as c:
        c.executescript(SCHEMA)


def _now():
    return datetime.now().isoformat(timespec="seconds")


def add_notice(analysis: dict, source: str, raw_text: str, filename: str | None = None,
               created_at: str | None = None, create_tasks: bool = True) -> int:
    with conn() as c:
        cur = c.execute(
            "INSERT INTO notices (title, category, summary, deadline, priority, source, filename, raw_text, analysis_json, created_at)"
            " VALUES (?,?,?,?,?,?,?,?,?,?)",
            (analysis.get("title") or "Untitled notice", analysis.get("category"), analysis.get("summary"),
             analysis.get("deadline"), analysis.get("priority"), source, filename, raw_text,
             json.dumps(analysis), created_at or _now()),
        )
        nid = cur.lastrowid
        if create_tasks:
            for item in analysis.get("action_items") or []:
                c.execute(
                    "INSERT INTO tasks (notice_id, title, deadline, priority, status, created_at) VALUES (?,?,?,?,?,?)",
                    (nid, item, analysis.get("deadline"), analysis.get("priority"), "pending", _now()),
                )
        return nid


def _notice_row(r) -> dict:
    d = dict(r)
    d["analysis"] = json.loads(d.pop("analysis_json") or "{}")
    return d


def get_notices(source: str | None = None) -> list[dict]:
    q, args = "SELECT * FROM notices", ()
    if source:
        q, args = q + " WHERE source = ?", (source,)
    with conn() as c:
        return [_notice_row(r) for r in c.execute(q + " ORDER BY created_at DESC, id DESC", args)]


def get_notice(nid: int) -> dict | None:
    with conn() as c:
        r = c.execute("SELECT * FROM notices WHERE id = ?", (nid,)).fetchone()
        return _notice_row(r) if r else None


def delete_notice(nid: int):
    with conn() as c:
        c.execute("DELETE FROM tasks WHERE notice_id = ?", (nid,))
        c.execute("DELETE FROM notices WHERE id = ?", (nid,))


def get_tasks(status: str | None = None) -> list[dict]:
    q = ("SELECT t.*, n.title AS notice_title, n.category AS category, n.source AS source "
         "FROM tasks t LEFT JOIN notices n ON n.id = t.notice_id")
    args = ()
    if status:
        q += " WHERE t.status = ?"
        args = (status,)
    q += " ORDER BY t.status DESC, CASE WHEN t.deadline IS NULL THEN 1 ELSE 0 END, t.deadline, t.id"
    with conn() as c:
        return [dict(r) for r in c.execute(q, args)]


def add_task(title: str, deadline: str | None, priority: str, notice_id: int | None = None) -> int:
    with conn() as c:
        return c.execute(
            "INSERT INTO tasks (notice_id, title, deadline, priority, status, created_at) VALUES (?,?,?,?,?,?)",
            (notice_id, title, deadline, priority, "pending", _now()),
        ).lastrowid


def set_task_status(tid: int, done: bool):
    with conn() as c:
        c.execute("UPDATE tasks SET status = ?, completed_at = ? WHERE id = ?",
                  ("done" if done else "pending", _now() if done else None, tid))


def delete_task(tid: int):
    with conn() as c:
        c.execute("DELETE FROM tasks WHERE id = ?", (tid,))


def clear_source(source: str):
    with conn() as c:
        ids = [r[0] for r in c.execute("SELECT id FROM notices WHERE source = ?", (source,))]
        for nid in ids:
            c.execute("DELETE FROM tasks WHERE notice_id = ?", (nid,))
        c.execute("DELETE FROM notices WHERE source = ?", (source,))


def count_notices() -> int:
    with conn() as c:
        return c.execute("SELECT COUNT(*) FROM notices").fetchone()[0]


def parse_iso(s: str | None) -> date | None:
    if not s:
        return None
    try:
        return date.fromisoformat(s[:10])
    except ValueError:
        return None
