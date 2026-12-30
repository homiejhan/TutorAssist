"""roster.json (schemaVersion 4) — load, validate, edit.

The agent reads and writes this file during runs; the web UI edits it between
runs. Validation mirrors the schema in CLAUDE.md: eleven per-student fields. Three
(coverNextSession / strengths / weaknesses) are the student's teaching context;
two point at the subject maps: ``maps`` (map ids, first = main; empty = picked
from the subject) and ``covered`` (map topic ids already taught — a set, never
a log: no dates, no scores, no order of teaching).

A student taught several subjects has ``subjects`` instead of ``subject`` /
``maps`` / ``coverNextSession``: a list of at least two entries, each with its own
``subject``, ``maps``, ``coverNextSession`` and ``days`` (weekdays it's taught on;
none on any subject = taught together). One subject is always stored flat.
"""
from __future__ import annotations

import datetime as dt
import json
from pathlib import Path
from typing import Any

from .config import write_json_atomic

STUDENT_FIELDS = ["name", "subject", "hw", "status", "coverNextSession", "strengths", "weaknesses", "textbook",
                  "maps", "covered", "subjects"]
LIST_FIELDS = ("coverNextSession", "strengths", "weaknesses")
ID_FIELDS = ("maps", "covered")  # lists of ids; omitted when empty
STATUSES = ("active", "paused")
SUBJECT_FIELDS = ["subject", "days", "maps", "coverNextSession"]  # one entry of `subjects`
WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


class RosterError(ValueError):
    pass


def roster_path(ws: Path) -> Path:
    return ws / "roster.json"


def load(ws: Path) -> dict:
    p = roster_path(ws)
    if not p.exists():
        return {"schemaVersion": 4, "lastUpdated": "", "students": []}
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        raise RosterError(f"roster.json is not valid JSON (line {e.lineno}): {e.msg}") from e
    except (OSError, UnicodeDecodeError) as e:
        raise RosterError(f"roster.json can't be read: {e}") from e
    if not isinstance(data, dict):
        raise RosterError("roster.json must hold one JSON object")
    data.setdefault("students", [])
    return data


def save(ws: Path, data: dict, today: dt.date | None = None) -> None:
    errors = validate(data)
    if errors:
        raise RosterError("; ".join(errors))
    data["lastUpdated"] = (today or dt.date.today()).isoformat()
    write_json_atomic(roster_path(ws), data)


def _strings(items: Any) -> list[str]:
    if isinstance(items, str):
        items = items.splitlines()
    return [str(x).strip() for x in items or [] if str(x).strip()]


def _ids(items: Any) -> list[str]:
    out: list[str] = []
    for x in items or []:
        x = str(x).strip()
        if x and x not in out:
            out.append(x)
    return out


def normalize_subject(raw: dict[str, Any]) -> dict:
    """One `subjects` entry in schema shape. `maps` is kept only when the caller sent it."""
    e: dict[str, Any] = {"subject": str(raw.get("subject", "")).strip()}
    days = [d for d in WEEKDAYS if d in (raw.get("days") or [])]
    if days:
        e["days"] = days
    if "maps" in raw and _ids(raw.get("maps")):
        e["maps"] = _ids(raw.get("maps"))
    e["coverNextSession"] = _strings(raw.get("coverNextSession"))
    return e


def normalize_student(raw: dict[str, Any]) -> dict:
    """Coerce a student dict from the UI into schema shape (drops unknown keys).

    `subjects` with two or more entries is kept as the list; with one entry it is
    folded back into the flat `subject` / `maps` / `coverNextSession` fields.
    """
    s: dict[str, Any] = {
        "name": str(raw.get("name", "")).strip(),
        "subject": str(raw.get("subject", "")).strip(),
        "hw": bool(raw.get("hw", False)),
        "status": raw.get("status") if raw.get("status") in STATUSES else "active",
    }
    for f in LIST_FIELDS:
        s[f] = _strings(raw.get(f))
    tb = str(raw.get("textbook") or "").strip()
    if tb:
        s["textbook"] = tb
    for f in ID_FIELDS:
        ids = _ids(raw.get(f))
        if ids:
            s[f] = ids
    subs: list[dict] = []
    for e in raw.get("subjects") or []:
        if isinstance(e, dict):
            e = normalize_subject(e)
            if e["subject"] and e["subject"].lower() not in {x["subject"].lower() for x in subs}:
                subs.append(e)
    if len(subs) >= 2:
        s.pop("subject")
        s.pop("coverNextSession")
        s.pop("maps", None)
        # keep the field order of the schema: subjects sit where subject was
        out = {"name": s.pop("name"), "subjects": subs}
        out.update(s)
        return out
    if len(subs) == 1:
        s["subject"] = subs[0]["subject"]
        s["coverNextSession"] = subs[0]["coverNextSession"]
        if subs[0].get("maps"):
            s["maps"] = subs[0]["maps"]
        elif "maps" in (raw.get("subjects") or [{}])[0]:
            s.pop("maps", None)
    return s


def validate(data: dict) -> list[str]:
    errs: list[str] = []
    students = data.get("students")
    if not isinstance(students, list):
        return ["`students` must be a list"]
    seen: set[str] = set()
    for i, s in enumerate(students):
        if not isinstance(s, dict):
            errs.append(f"student #{i + 1} must be an object")
            continue
        label = s.get("name") or f"student #{i + 1}"
        if not str(s.get("name", "")).strip():
            errs.append(f"{label}: name is required")
        key = str(s.get("name", "")).strip().lower()
        if key in seen:
            errs.append(f"{label}: duplicate name (names must be unique — they're matched against calendar titles)")
        seen.add(key)
        extra = set(s) - set(STUDENT_FIELDS)
        if extra:
            errs.append(f"{label}: unknown field(s) {sorted(extra)} — the schema allows only {STUDENT_FIELDS}")
        for f in LIST_FIELDS + ID_FIELDS:
            if f in s and not (isinstance(s[f], list) and all(isinstance(x, str) for x in s[f])):
                errs.append(f"{label}: {f} must be a list of strings")
        if s.get("status") not in STATUSES:
            errs.append(f"{label}: status must be 'active' or 'paused'")
        if "subjects" in s:
            errs += _validate_subjects(label, s)
    return errs


def _validate_subjects(label: str, s: dict) -> list[str]:
    subs = s["subjects"]
    if not isinstance(subs, list) or not all(isinstance(e, dict) for e in subs):
        return [f"{label}: subjects must be a list of objects"]
    errs: list[str] = []
    if len(subs) < 2:
        errs.append(f"{label}: subjects needs two or more entries (one subject goes in `subject`)")
    for f in ("subject", "maps"):
        if s.get(f):
            errs.append(f"{label}: has `subjects`, so `{f}` belongs inside each subject, not at the top level")
    if s.get("coverNextSession"):
        errs.append(f"{label}: has `subjects`, so each subject keeps its own coverNextSession (the top-level one must go)")
    seen: set[str] = set()
    for e in subs:
        name = str(e.get("subject", "")).strip()
        if not name:
            errs.append(f"{label}: every entry of subjects needs a subject")
        elif name.lower() in seen:
            errs.append(f"{label}: subject {name!r} is listed twice")
        seen.add(name.lower())
        extra = set(e) - set(SUBJECT_FIELDS)
        if extra:
            errs.append(f"{label} ({name}): unknown field(s) {sorted(extra)} — a subject has only {SUBJECT_FIELDS}")
        for f in ("maps", "coverNextSession", "days"):
            if f in e and not (isinstance(e[f], list) and all(isinstance(x, str) for x in e[f])):
                errs.append(f"{label} ({name}): {f} must be a list of strings")
        bad = [d for d in e.get("days") or [] if d not in WEEKDAYS]
        if bad:
            errs.append(f"{label} ({name}): days must be among {WEEKDAYS} (got {bad})")
    return errs


def upsert_student(ws: Path, student: dict, original_name: str | None = None) -> dict:
    data = load(ws)
    s = normalize_student(student)
    if not s["name"]:
        raise RosterError("name is required")
    target = (original_name or s["name"]).strip().lower()
    for i, existing in enumerate(data["students"]):
        if existing.get("name", "").strip().lower() == target:
            if "covered" not in student and existing.get("covered"):  # an editor that doesn't send it keeps it
                s["covered"] = existing["covered"]
            _keep_maps(student, existing, s)
            data["students"][i] = s
            break
    else:
        data["students"].append(s)
    save(ws, data)
    return s


def _entries(st: dict) -> list[dict]:
    """A stored student's subjects as entries (one subject = its flat fields)."""
    if st.get("subjects"):
        return st["subjects"]
    return [{"subject": st.get("subject", ""), "maps": st.get("maps") or []}]


def _keep_maps(sent: dict, existing: dict, s: dict) -> None:
    """The student editor doesn't send map choices (the map checklist saves those):
    carry each subject's maps over from the stored student, matching by subject name —
    including when a second subject is added or one is removed."""
    def sent_maps(e: dict) -> bool:
        return "maps" in e
    old = {str(e.get("subject", "")).strip().lower(): e.get("maps") or [] for e in _entries(existing)}
    if s.get("subjects"):
        raw = [e for e in sent.get("subjects") or [] if isinstance(e, dict)]
        for e in s["subjects"]:
            src = next((r for r in raw if str(r.get("subject", "")).strip().lower() == e["subject"].lower()), {})
            if not sent_maps(src) and old.get(e["subject"].lower()):
                e["maps"] = old[e["subject"].lower()]
                e_order = {k: e[k] for k in SUBJECT_FIELDS if k in e}
                e.clear(); e.update(e_order)
    else:
        raw = (sent.get("subjects") or [None])[0]
        explicit = "maps" in sent if raw is None else (isinstance(raw, dict) and sent_maps(raw))
        if explicit:
            return
        if not existing.get("subjects"):  # one subject before and after: keep its maps even if renamed
            if existing.get("maps"):
                s["maps"] = existing["maps"]
        elif old.get(s.get("subject", "").lower()):  # down to one of several: that subject's maps
            s["maps"] = old[s["subject"].lower()]


def set_subject_maps(ws: Path, name: str, subject: str | None, ids: list[str]) -> dict:
    """Replace one subject's maps (the map checklist). `subject` None = a one-subject student."""
    data = load(ws)
    for s in data["students"]:
        if s.get("name", "").strip().lower() != name.strip().lower():
            continue
        if not s.get("subjects"):
            if subject and subject.strip().lower() != str(s.get("subject", "")).strip().lower():
                raise RosterError(f"{s['name']} has no subject {subject!r}")
            target = s
        else:
            if not subject:
                raise RosterError(f"{s['name']} has several subjects — say which one these maps are for")
            target = next((e for e in s["subjects"] if str(e.get("subject", "")).strip().lower() == subject.strip().lower()), None)
            if target is None:
                raise RosterError(f"{s['name']} has no subject {subject!r}")
        clean = _ids(ids)
        if clean:
            target["maps"] = clean
        else:
            target.pop("maps", None)
        if target is not s:
            order = {k: target[k] for k in SUBJECT_FIELDS if k in target}
            target.clear(); target.update(order)
        save(ws, data)
        return s
    raise RosterError(f"no student named {name!r}")


def set_ids(ws: Path, name: str, field: str, ids: list[str]) -> dict:
    """Replace a student's `maps` or `covered` list (the map checklist saves through this)."""
    if field not in ID_FIELDS:
        raise RosterError(f"can't set {field}")
    data = load(ws)
    for s in data["students"]:
        if s.get("name", "").strip().lower() == name.strip().lower():
            clean: list[str] = []
            for x in ids:
                x = str(x).strip()
                if x and x not in clean:
                    clean.append(x)
            if clean:
                s[field] = clean
            else:
                s.pop(field, None)
            save(ws, data)
            return s
    raise RosterError(f"no student named {name!r}")


def delete_student(ws: Path, name: str) -> None:
    data = load(ws)
    before = len(data["students"])
    data["students"] = [s for s in data["students"] if s.get("name", "").strip().lower() != name.strip().lower()]
    if len(data["students"]) == before:
        raise RosterError(f"no student named {name!r}")
    save(ws, data)


def diff_students(before: dict, after: dict) -> list[dict]:
    """Per-student summary of what a run changed, for the run report."""
    b = {s.get("name", ""): s for s in before.get("students", [])}
    a = {s.get("name", ""): s for s in after.get("students", [])}
    out = []
    for name in sorted(set(a) | set(b)):
        if name not in b:
            out.append({"name": name, "change": "added", "fields": []})
        elif name not in a:
            out.append({"name": name, "change": "removed", "fields": []})
        else:
            fields = [f for f in STUDENT_FIELDS if b[name].get(f) != a[name].get(f)]
            if fields:
                out.append({"name": name, "change": "updated", "fields": fields})
    return out
