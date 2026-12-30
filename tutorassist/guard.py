"""The safety net under the JSON files the agent edits by hand: roster.json, books.json and
the tutor's own maps.

One stray quote in roster.json hides every student, because the whole file stops being
readable. So every edit is checked, and a bad one goes through three steps:

1. **Caught at once.** ``studio/hook.py`` runs ``check()`` on each save and blocks with the
   exact spot and the likely cause, so the agent fixes it on its next step.
2. **Sent back.** If a run still ends with a bad file (an edit made some other way, say),
   ``runs.py`` resumes the same session with ``send_back()``, up to ``TRIES`` times.
3. **Put back.** If that doesn't work either (offline, usage limit, stopped), ``restore()``
   returns the last good copy and keeps the broken file, so nothing is lost for good.

Copies live in ``.tutor/backups/``: ``good/`` (the last readable version of each file),
``history/`` (roster.json as it was before each run that followed a change) and ``broken/``.
The offline engine and the web UI write through ``roster.save()``, which checks first and
can't leave a broken file; they still get steps 2-3's check for free.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import time
from dataclasses import dataclass
from pathlib import Path

from . import roster

ALWAYS = ("roster.json", "books.json")  # also a fault when they've gone missing
TRIES = 2  # how often a run is sent back before the last good copy is used
KEEP_HISTORY, KEEP_BROKEN = 30, 20


@dataclass(frozen=True)
class Fault:
    rel: str
    text: str  # what's wrong, in one line
    spot: str = ""  # the text around it, with the place marked
    hint: str = ""  # the likely cause and how to write it
    unreadable: bool = True  # False: it reads, but breaks the roster's rules


# --------------------------------------------------------------------------- which files
def files(ws: Path) -> list[str]:
    return [*ALWAYS, *sorted(f"maps/custom/{p.name}" for p in (ws / "maps" / "custom").glob("*.json") if not p.name.startswith("."))]


def guarded(ws: Path, path: str | Path) -> str | None:
    """The workspace-relative name when ``path`` is one of the guarded files."""
    p = Path(path)
    try:
        rel = (p if p.is_absolute() else ws / p).resolve().relative_to(ws.resolve()).as_posix()
    except (ValueError, OSError):
        return None
    return rel if rel in ALWAYS or (rel.startswith("maps/custom/") and rel.endswith(".json")) else None


def _dir(ws: Path, kind: str) -> Path:
    return ws / ".tutor" / "backups" / kind


def _good(ws: Path, rel: str) -> Path:
    return _dir(ws, "good") / rel


# --------------------------------------------------------------------------- checking
def _spot(text: str, pos: int) -> str:
    a, b = max(0, pos - 80), min(len(text), pos + 60)
    return (("…" if a else "") + text[a:pos] + " <<HERE>> " + text[pos:b] + ("…" if b < len(text) else "")).replace("\n", " ")


def _hint(text: str, e: json.JSONDecodeError) -> str:
    before = text[: e.pos].rstrip()[-1:]
    after = text[e.pos: e.pos + 1]
    if e.msg.startswith("Invalid \\escape"):
        return "A backslash inside a text value must be doubled: \\\\frac, not \\frac."
    if e.msg.startswith("Invalid control character"):
        return "A text value must stay on one line. Write a line break inside it as \\n."
    if e.msg.startswith("Extra data"):
        return "There is text after the end of the data, usually one closing bracket too many."
    if before == '"' and after not in ('"', "{", "[", "}", "]", ""):
        return ("A straight double quote inside a text value ended the value early. Write every quote inside a value "
                "as \\\" or use curly quotes (“ ”), the opening and the closing one.")
    return "A comma, quote or bracket is missing or extra here."


def check(ws: Path, rel: str) -> Fault | None:
    """What's wrong with one guarded file, or None."""
    p = ws / rel
    try:
        raw = p.read_bytes()
    except FileNotFoundError:
        return Fault(rel, f"{rel} is missing.") if rel in ALWAYS and _good(ws, rel).exists() else None
    except OSError as e:
        return Fault(rel, f"{rel} can't be opened: {e.strerror or e}.")
    return _check(rel, raw)


def _check(rel: str, raw: bytes) -> Fault | None:
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as e:
        return Fault(rel, f"{rel} isn't valid UTF-8 text (byte {e.start}).", hint="Save the file as UTF-8.")
    try:
        data = json.loads(text)
    except json.JSONDecodeError as e:
        return Fault(rel, f"{rel} isn't valid JSON (line {e.lineno}, column {e.colno}): {e.msg}.", _spot(text, e.pos), _hint(text, e))
    if not isinstance(data, dict):
        return Fault(rel, f"{rel} must hold one JSON object ({{ … }}).")
    if rel == "roster.json":
        bad = roster.validate(data)
        if bad:
            return Fault(rel, f"{rel} breaks the roster's rules: " + "; ".join(bad[:4]) + ".", unreadable=False)
    if rel == "books.json" and not (isinstance(data.get("books", []), list) and all(isinstance(b, dict) for b in data.get("books", []))):
        return Fault(rel, f"{rel}: `books` must be a list of objects.")
    return None


def rule_faults(ws: Path) -> frozenset[str]:
    """Rule problems a readable file already has, so a run isn't blamed for them."""
    return frozenset(f.text for rel in files(ws) if (f := check(ws, rel)) and not f.unreadable)


def faults(ws: Path, known: frozenset[str] = frozenset()) -> list[Fault]:
    """Everything wrong right now, apart from the rule problems in ``known``."""
    return [f for rel in files(ws) if (f := check(ws, rel)) and (f.unreadable or f.text not in known)]


def explain(found: list[Fault]) -> str:
    """The faults for the agent: where, why, and what to do."""
    out = []
    for f in found:
        out.append(f.text + (f"\nThe spot: {f.spot}" if f.spot else "") + (f"\nLikely cause: {f.hint}" if f.hint else ""))
    return "\n\n".join(out) + (
        "\n\nThe app can't show or save anything from this file until it's right, so fix it now, before anything else. "
        "Edit only the broken spot, keep what you meant to save, and leave the rest of the file alone.")


def send_back(found: list[Fault]) -> str:
    """The message that resumes a run which ended with a bad file."""
    return ("[Automatic check from TutorAssist, not a message from the tutor.]\n\nYour last turn left a file broken.\n\n" + explain(found)
            + "\n\nMake no other changes. Reply with one short line; the tutor already has your report.")


# --------------------------------------------------------------------------- copies
_seen: dict[tuple[str, str], tuple] = {}  # (workspace, file) → the version last looked at by keep()


def _write(p: Path, raw: bytes) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_name(f".{p.name}.tmp-{os.getpid()}")
    tmp.write_bytes(raw)
    os.replace(tmp, p)


def _prune(d: Path, n: int) -> None:
    for p in sorted(d.glob("*.json"))[:-n]:
        p.unlink(missing_ok=True)


def keep(ws: Path, known: frozenset[str] | None = None, history: bool = False) -> None:
    """Copy every file that's fine to ``good/``. ``known`` (during a run) lists the rule
    problems that were there before it; None takes any readable file."""
    for rel in files(ws):
        p = ws / rel
        try:
            st = p.stat()
            sig = (st.st_mtime_ns, st.st_size, known)
            if _seen.get((str(ws), rel)) == sig and _good(ws, rel).exists() and not history:
                continue
            raw = p.read_bytes()
            f = _check(rel, raw)
            if f and (f.unreadable or (known is not None and f.text not in known)):
                continue
            good = _good(ws, rel)
            if not good.exists() or good.read_bytes() != raw:
                _write(good, raw)
                os.utime(good, ns=(st.st_mtime_ns, st.st_mtime_ns))  # "the copy from 1:48 PM" means the file's own time
            _seen[(str(ws), rel)] = sig
            if history and rel == "roster.json":
                d = _dir(ws, "history")
                last = max(d.glob("*.json"), default=None) if d.is_dir() else None
                if last is None or last.read_bytes() != raw:
                    _write(d / f"roster-{dt.datetime.now():%Y%m%d-%H%M%S}.json", raw)
                    _prune(d, KEEP_HISTORY)
        except OSError:
            continue  # a full disk must not stop a run
    custom = _dir(ws, "good") / "maps" / "custom"
    for p in custom.glob("*.json") if custom.is_dir() else []:  # a map the tutor removed stays removed
        if not (ws / "maps" / "custom" / p.name).exists():
            p.unlink(missing_ok=True)


def last_good(ws: Path, rel: str) -> dict | None:
    try:
        return json.loads(_good(ws, rel).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def restore(ws: Path, f: Fault) -> str:
    """Put the last good copy back and set the broken file aside. Returns what to tell the
    tutor, or "" when there is no good copy (the file is then left as it is)."""
    good = _good(ws, f.rel)
    try:
        raw, when = good.read_bytes(), dt.datetime.fromtimestamp(good.stat().st_mtime)
        g = _check(f.rel, raw)
        if g and g.unreadable:
            return ""
        aside = ""
        p = ws / f.rel
        if p.exists():
            d = _dir(ws, "broken")
            to = d / f"{p.stem}-{dt.datetime.now():%Y%m%d-%H%M%S-%f}.json"
            _write(to, p.read_bytes())
            _prune(d, KEEP_BROKEN)
            aside = f" The damaged version is saved as {to.relative_to(ws).as_posix()}."
        _write(p, raw)
        os.utime(p)
    except OSError:
        return ""
    clock = f"{when:%I:%M %p}".lstrip("0")
    day = "" if when.date() == dt.date.today() else f" on {when:%b} {when.day}"
    return (f"{f.rel} was damaged, so TutorAssist put back the last good copy, from {clock}{day}. "
            f"Anything written to it after that is not saved.{aside}")


def heal(ws: Path, wait: float = .4) -> list[str]:
    """Between runs: put back any file that can't be read. Looks twice, because a file that
    is being saved in an editor is broken for a moment."""
    if not any(f.unreadable for f in faults(ws)):
        return []
    time.sleep(wait)
    return [t for f in faults(ws) if f.unreadable and (t := restore(ws, f))]


def load_roster(ws: Path) -> dict:
    """The roster for showing: the last good copy (with ``error``) while the file is broken."""
    try:
        return roster.load(ws)
    except roster.RosterError as e:
        return {"students": [], **(last_good(ws, "roster.json") or {}), "error": str(e)}


def students(ws: Path) -> list[dict]:
    return list(load_roster(ws).get("students", []))
