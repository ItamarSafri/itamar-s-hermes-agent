"""Opt-in, profile-local notebook. No hooks, model calls, or transcript writes."""

from contextlib import closing
import hashlib
import json
import logging
import os
from pathlib import Path
import re
import sqlite3
import unicodedata

from persistence import MessageId, PersistenceError, SessionId
from persistence.conversation.messages import RowVisibility, TranscriptRead, TranscriptView
from persistence_assembly import open_persistence_reader

_LOG = logging.getLogger(__name__)
_LOCAL = {"cli", "desktop", "gui", "local", "tui", "webapp"}
_KINDS = {"idea", "question", "example", "claim"}
_USAGE = (
    "/insight save [idea|question|example|claim] [--source ROW] NOTE\n"
    "/insight sources   ·   /insight list   ·   /insight show ID\n"
    "/insight edit ID NOTE   ·   /insight remove ID"
)
_SCHEMA = """
CREATE TABLE IF NOT EXISTS insights (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    kind TEXT NOT NULL,
    note TEXT NOT NULL,
    session_id TEXT NOT NULL,
    message_row INTEGER NOT NULL,
    fingerprint TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (kind, note, session_id, message_row, fingerprint)
)
"""


def _preview(text, limit):
    clean = "".join(c for c in text if c in "\n\t" or unicodedata.category(c) not in {"Cc", "Cf"})
    return clean if len(clean) <= limit else clean[:limit].rstrip() + "…"


def _eligible(row):
    return (
        row.role in {"user", "assistant"}
        and row.visibility is not RowVisibility.REWOUND
        and not row.compressed_summary
        and not row.observed
        and not row.tool_calls
        and isinstance(row.content, str)
        and bool(row.content.strip())
    )


def _fingerprint(row):
    identity = [row.role, row.timestamp, row.message_uid, row.content]
    return hashlib.sha256(json.dumps(identity, ensure_ascii=False).encode()).hexdigest()


def _row(messages, sid, number):
    rows = messages.read_around(SessionId(sid), MessageId(number), window=0).window
    return next((r for r in rows if int(r.id) == number and _eligible(r)), None)


def _recent(messages, sid):
    return [
        row
        for row in reversed(
            messages.read_transcript(
                SessionId(sid), TranscriptRead(view=TranscriptView.DISPLAY, latest=True, limit=100)
            )
        )
        if _eligible(row)
    ]


def _number(value):
    return int(value) if re.fullmatch(r"[1-9][0-9]{0,17}", value) else None


def _open(state_dir: Path):
    state_dir.mkdir(parents=True, mode=0o700, exist_ok=True)
    path = state_dir / "insights.sqlite3"
    try:
        fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError:
        pass
    else:
        os.close(fd)
    return sqlite3.connect(path, timeout=2)


def _save(state_dir, sid, args):
    kind = "idea"
    first, _, rest = args.partition(" ")
    if first in _KINDS:
        kind, args = first, rest.lstrip()
    number = None
    if args == "--source" or args.startswith("--source "):
        raw, _, args = args[len("--source"):].strip().partition(" ")
        number = _number(raw)
        if number is None:
            return "Choose a source row from /insight sources."
    note = args.strip()
    if not note or len(note) > 1600:
        return "Write a note of 1–1,600 characters. See /insight help."
    with open_persistence_reader(state_dir.parent.parent, patience_s=2) as store:
        row = _row(store.messages, sid, number) if number is not None else next(
            iter(_recent(store.messages, sid)), None
        )
    if row is None:
        return "No eligible saved message in this chat. Complete a turn, then try /insight sources."
    with closing(_open(state_dir)) as db, db:
        db.execute(_SCHEMA)
        values = (kind, note, sid, int(row.id), _fingerprint(row))
        db.execute(
            "INSERT INTO insights (kind,note,session_id,message_row,fingerprint) "
            "VALUES (?,?,?,?,?) ON CONFLICT DO NOTHING",
            values,
        )
        (key,) = db.execute(
            "SELECT id FROM insights WHERE kind=? AND note=? AND session_id=? "
            "AND message_row=? AND fingerprint=?",
            values,
        ).fetchone()
    return f"Saved {kind} #{key}, linked to message {int(row.id)}. Use /insight show {key} to revisit it."


def _manage(state_dir, operation, arg):
    raw_id, _, note = arg.partition(" ")
    key = _number(raw_id)
    note = note.strip()
    if operation != "list" and (key is None or (operation != "edit" and note)):
        return _USAGE
    if operation == "edit" and not 1 <= len(note) <= 1600:
        return "Write a replacement note of 1–1,600 characters."
    if not (state_dir / "insights.sqlite3").exists():
        return "No saved insights yet."
    with closing(_open(state_dir)) as db, db:
        db.execute(_SCHEMA)
        if operation == "list":
            rows = db.execute("SELECT id,kind,note FROM insights ORDER BY id DESC LIMIT 10").fetchall()
            return "\n".join(
                f"#{i} [{kind}] {_preview(' '.join(text.split()), 130)}" for i, kind, text in rows
            ) or "No saved insights yet."
        if operation == "remove":
            count = db.execute("DELETE FROM insights WHERE id=?", (key,)).rowcount
            return f"Removed insight #{key}." if count else "Insight not found in this profile."
        if operation == "edit":
            try:
                count = db.execute("UPDATE insights SET note=? WHERE id=?", (note, key)).rowcount
            except sqlite3.IntegrityError:
                return "An identical insight already exists for that message."
            return f"Updated insight #{key}." if count else "Insight not found in this profile."
        record = db.execute(
            "SELECT kind,note,session_id,message_row,fingerprint FROM insights WHERE id=?", (key,)
        ).fetchone()
    if record is None:
        return "Insight not found in this profile."
    kind, note, sid, number, fingerprint = record
    out = f"#{key} [{kind}] {_preview(note, 1600)}"
    try:
        with open_persistence_reader(state_dir.parent.parent, patience_s=2) as store:
            row = _row(store.messages, sid, number)
    except FileNotFoundError:
        row = None
    if row is None or _fingerprint(row) != fingerprint:
        return out + "\nSource message is no longer available. The note is unchanged."
    return out + f"\n\nSource: session {sid}, message {number} ({row.role})\n{_preview(row.content, 800)}"


def register(ctx):
    def insight(raw_args, *, session_id="", platform="", source=None):
        # User-facing notebook, never exposed as a model tool or to a messaging channel.
        if source is not None or platform not in _LOCAL:
            return "The insight notebook is available only in the Webapp or local Hermes chat."
        operation, _, args = raw_args.strip().partition(" ")
        args = args.strip()
        if operation in {"save", "sources"} and not session_id:
            return "Open a chat with a saved turn first."
        try:
            state_dir = Path(ctx.state.data_dir)
            if operation == "save":
                return _save(state_dir, session_id, args)
            if operation == "sources":
                with open_persistence_reader(state_dir.parent.parent, patience_s=2) as store:
                    rows = _recent(store.messages, session_id)[:5]
                return "\n".join(
                    f"{int(row.id)} ({row.role}): {_preview(' '.join(row.content.split()), 100)}"
                    for row in rows
                ) or "No eligible saved message in this chat."
            if operation in {"list", "show", "edit", "remove"}:
                return _manage(state_dir, operation, args)
            return _USAGE
        except FileNotFoundError:
            return "No saved transcript is available yet. Complete a chat turn and try again."
        except (OSError, PersistenceError, sqlite3.Error):
            _LOG.warning("Blog insight storage operation failed", exc_info=True)
            return "Could not read or save the insight. Try again; your chat was not changed."

    ctx.register_command(
        "insight", handler=insight,
        description="Save a personal insight with its source, or revisit saved insights",
        args_hint="save|sources|list|show|edit|remove",
    )
