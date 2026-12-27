"""Calendar → schedule.json.

Reads the tutor's calendar through its private iCal (ICS) link — Google
Calendar's "Secret address in iCal format", an iCloud public-calendar link, or
an Outlook "ICS" publish link all work — expands recurring events for today
plus the look-ahead window, merges sessions the tutor added by hand in the app,
and writes ``schedule.json`` for the agent.

The agent never talks to the calendar itself: this module is the only reader,
which keeps runs deterministic and means no Google Cloud project or OAuth
client is needed.

Every feed that downloads and parses is also saved whole in ``.tutor/calendar.ics``.
When the calendar can't be reached (no internet, or a server problem), the schedule is
worked out from that saved copy, so recurring sessions keep showing up on any later day
and nothing the tutor had is lost. ``schedule.json`` then says so: ``savedAt`` (when the
copy was made) and a ``warning`` for the desk.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import os
import re
import urllib.error
import urllib.request
import uuid
from pathlib import Path
from zoneinfo import ZoneInfo

from . import maps
from .config import WorkspaceConfig, write_json_atomic

USER_AGENT = "TutorAssist/0.2 (+calendar sync)"


class CalendarError(RuntimeError):
    pass


class CalendarOffline(CalendarError):
    """The calendar's server couldn't be reached at all: most likely no internet."""


def schedule_path(ws: Path) -> Path:
    return ws / "schedule.json"


def manual_path(ws: Path) -> Path:
    return ws / ".tutor" / "manual_sessions.json"


def saved_path(ws: Path) -> Path:
    """The last calendar feed that worked, exactly as downloaded (private: it stays here)."""
    return ws / ".tutor" / "calendar.ics"


# --------------------------------------------------------------------------- fetch + parse
def normalize_url(url: str) -> str:
    url = url.strip()
    if url.lower().startswith("webcal://"):
        url = "https://" + url[len("webcal://"):]
    return url


def fetch_ics(url: str, timeout: float = 20.0) -> bytes:
    url = normalize_url(url)
    if not url.lower().startswith(("https://", "http://")):
        raise CalendarError("The calendar link should start with https:// (or webcal://).")
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:  # noqa: S310 — user-supplied feed URL is the point
            data = resp.read()
    except urllib.error.HTTPError as e:  # the server answered: a wrong or reset link, or its own trouble
        raise CalendarError(f"Couldn't download the calendar: {e}") from e
    except OSError as e:  # no DNS, no route, refused, timed out
        raise CalendarOffline("Couldn't reach your calendar. Check your internet connection.") from e
    except Exception as e:  # noqa: BLE001
        raise CalendarError(f"Couldn't download the calendar: {e}") from e
    if b"BEGIN:VCALENDAR" not in data[:2048]:
        raise CalendarError(
            "That link didn't return a calendar file. For Google Calendar, use the "
            "'Secret address in iCal format' (it ends in .ics), not the calendar's web page."
        )
    return data


def parse_events(ics: bytes, tz: ZoneInfo, start: dt.datetime, end: dt.datetime) -> list[dict]:
    import icalendar
    import recurring_ical_events

    try:
        cal = icalendar.Calendar.from_ical(ics)
    except Exception as e:  # noqa: BLE001
        raise CalendarError(f"Couldn't read the calendar file: {e}") from e

    out = []
    for ev in recurring_ical_events.of(cal).between(start, end):
        if str(ev.get("STATUS", "")).upper() == "CANCELLED":
            continue
        summary = str(ev.get("SUMMARY", "")).strip()
        s = ev.get("DTSTART").dt
        e_prop = ev.get("DTEND")
        if e_prop is not None:
            e = e_prop.dt
        elif ev.get("DURATION") is not None:
            e = s + ev.get("DURATION").dt
        else:
            e = s
        item: dict = {"summary": summary, "source": "calendar"}
        if isinstance(s, dt.datetime):
            s = s.replace(tzinfo=tz) if s.tzinfo is None else s.astimezone(tz)
            e = e.replace(tzinfo=tz) if isinstance(e, dt.datetime) and e.tzinfo is None else e
            if isinstance(e, dt.datetime):
                e = e.astimezone(tz)
            item["start"] = {"dateTime": s.isoformat()}
            item["end"] = {"dateTime": e.isoformat()} if isinstance(e, dt.datetime) else {"date": e.isoformat()}
        else:  # all-day
            item["start"] = {"date": s.isoformat()}
            item["end"] = {"date": e.isoformat()}
        uid = str(ev.get("UID", "")) or uuid.uuid4().hex
        item["id"] = f"{uid}@{item['start'].get('dateTime') or item['start'].get('date')}"
        out.append(item)
    return out


# --------------------------------------------------------------------------- saved copy
def _feed_id(url: str) -> str:
    return hashlib.sha256(normalize_url(url).encode()).hexdigest()[:16]


def save_feed(ws: Path, url: str, ics: bytes, now: dt.datetime) -> None:
    """Keep a feed that parsed, with when it was saved and which link it came from (as a
    hash: the link itself is a secret)."""
    p = saved_path(ws)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_name(f".{p.name}.tmp-{os.getpid()}")
    with open(os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "wb") as fh:
        fh.write(ics)
    os.replace(tmp, p)
    write_json_atomic(p.with_suffix(".json"), {"savedAt": now.isoformat(timespec="seconds"), "feed": _feed_id(url)})


def load_feed(ws: Path, url: str) -> tuple[bytes, dt.datetime] | None:
    """The saved copy of this link's feed and when it was saved, if there is one."""
    p = saved_path(ws)
    try:
        meta = json.loads(p.with_suffix(".json").read_text())
        if meta.get("feed") != _feed_id(url):
            return None  # the tutor connected a different calendar since
        return p.read_bytes(), dt.datetime.fromisoformat(meta["savedAt"])
    except (OSError, ValueError, KeyError, TypeError):
        return None


def _events_from_saved(ws: Path, url: str, tz: ZoneInfo, start: dt.datetime, end: dt.datetime,
                       previous: dict) -> tuple[list[dict], dt.datetime] | None:
    """Calendar events for a window without the network: from the saved feed, or from the
    last schedule.json when no feed was ever saved (the first run after an update)."""
    saved = load_feed(ws, url)
    if saved:
        try:
            return parse_events(saved[0], tz, start, end), saved[1]
        except CalendarError:
            pass
    if saved_path(ws).with_suffix(".json").exists() or previous.get("source") != "ics" or previous.get("error"):
        return None
    try:
        when = dt.datetime.fromisoformat(previous.get("savedAt") or previous["refreshedAt"])
        kept = [{k: v for k, v in e.items() if k not in ("student", "minutes", "subjects", "subjectsBy")}
                for e in previous.get("events", [])
                if e.get("source") == "calendar" and start <= event_start(e, tz) < end]
    except (KeyError, ValueError, TypeError):
        return None
    return kept, when


def _when(t: dt.datetime, now: dt.datetime) -> str:
    """'at 6:15 PM' today, otherwise 'Sat, Dec 26, at 6:15 PM'."""
    t = t.astimezone(now.tzinfo)
    clock = f"{t.hour % 12 or 12}:{t:%M %p}"
    return f"at {clock}" if t.date() == now.date() else f"{t:%a, %b} {t.day}, at {clock}"


# --------------------------------------------------------------------------- matching
def match_student(summary: str, names: list[str]) -> str | None:
    """Whole-word, case-insensitive match of exactly one roster name in a title."""
    s = summary.strip().lower()
    exact = [n for n in names if n.strip().lower() == s]
    if len(exact) == 1:
        return exact[0]
    hits = [n for n in names if n.strip() and re.search(rf"(?<!\w){re.escape(n.strip())}(?!\w)", summary, re.I)]
    # Prefer the longest name when one is contained in another ("Ana" vs "Ana Lee").
    hits.sort(key=len, reverse=True)
    if len(hits) == 1 or (len(hits) > 1 and all(h.lower() in hits[0].lower() for h in hits[1:])):
        return hits[0]
    return None


def event_start(ev: dict, tz: ZoneInfo) -> dt.datetime:
    st = ev["start"]
    if "dateTime" in st:
        return dt.datetime.fromisoformat(st["dateTime"]).astimezone(tz)
    return dt.datetime.combine(dt.date.fromisoformat(st["date"]), dt.time(0, 0), tz)


def event_minutes(ev: dict) -> int | None:
    if "dateTime" not in ev["start"] or "dateTime" not in ev.get("end", {}):
        return None
    a = dt.datetime.fromisoformat(ev["start"]["dateTime"])
    b = dt.datetime.fromisoformat(ev["end"]["dateTime"])
    return int((b - a).total_seconds() // 60)


# --------------------------------------------------------------------------- manual sessions
def load_manual(ws: Path) -> list[dict]:
    try:
        return json.loads(manual_path(ws).read_text())
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def save_manual(ws: Path, items: list[dict]) -> None:
    write_json_atomic(manual_path(ws), items)


def add_manual(ws: Path, student: str, date: str, start: str, end: str, subjects: list[str] | None = None) -> dict:
    dt.date.fromisoformat(date)
    for t in (start, end):
        if not re.fullmatch(r"\d{1,2}:\d{2}", t):
            raise ValueError("times must be HH:MM")
    item = {"id": uuid.uuid4().hex[:10], "student": student.strip(), "date": date, "start": start, "end": end}
    subjects = [str(x).strip() for x in subjects or [] if str(x).strip()]
    if subjects:
        item["subjects"] = subjects  # which of the student's subjects this session teaches
    items = load_manual(ws)
    items.append(item)
    save_manual(ws, items)
    return item


def remove_manual(ws: Path, item_id: str) -> None:
    save_manual(ws, [i for i in load_manual(ws) if i.get("id") != item_id])


def manual_events(ws: Path, tz: ZoneInfo, start: dt.date, end: dt.date) -> list[dict]:
    out = []
    for m in load_manual(ws):
        try:
            d = dt.date.fromisoformat(m["date"])
        except (KeyError, ValueError):
            continue
        if not (start <= d <= end):
            continue
        sh, sm = map(int, m["start"].split(":"))
        eh, em = map(int, m["end"].split(":"))
        s = dt.datetime.combine(d, dt.time(sh, sm), tz)
        e = dt.datetime.combine(d, dt.time(eh, em), tz)
        if e <= s:
            e += dt.timedelta(days=1)
        ev = {
            "id": f"manual:{m['id']}", "summary": m["student"], "student": m["student"],
            "source": "manual", "start": {"dateTime": s.isoformat()}, "end": {"dateTime": e.isoformat()},
        }
        if m.get("subjects"):
            ev["chosenSubjects"] = list(m["subjects"])
        out.append(ev)
    return out


SUBJECT_NOTES = {
    "chosen": "picked when the session was added",
    "title": "named in the calendar title",
    "day": "taught on this weekday",
    "no-day": "no subject is set for this weekday, so all of them",
    "together": "taught together",
}


def annotate_subjects(ws: Path, events: list[dict], students: list[dict], tz: ZoneInfo) -> None:
    """For students with several subjects, record which ones each session teaches."""
    multi = {s.get("name", "").strip().lower(): s for s in students if isinstance(s, dict) and s.get("subjects")}
    if not multi:
        for ev in events:
            ev.pop("chosenSubjects", None)
        return
    cat = maps.load(ws)
    for ev in events:
        chosen = ev.pop("chosenSubjects", None)
        st = multi.get((ev.get("student") or "").strip().lower())
        if not st:
            continue
        subs, how = maps.session_subjects(cat, st, ev.get("summary", ""), event_start(ev, tz).weekday(), chosen)
        if subs:
            ev["subjects"] = subs
            ev["subjectsBy"] = how


# --------------------------------------------------------------------------- refresh
def reannotate(ws: Path, students: list[dict], tz: ZoneInfo) -> None:
    """Redo the session subjects in schedule.json after the roster changed — no calendar fetch."""
    p = schedule_path(ws)
    try:
        doc = json.loads(p.read_text())
    except (FileNotFoundError, json.JSONDecodeError):
        return
    chosen = {f"manual:{m.get('id')}": m.get("subjects") for m in load_manual(ws) if m.get("subjects")}
    events = doc.get("events", [])
    for ev in events:
        ev.pop("subjects", None)
        ev.pop("subjectsBy", None)
        if ev.get("id") in chosen:
            ev["chosenSubjects"] = list(chosen[ev["id"]])
    annotate_subjects(ws, events, students, tz)
    write_json_atomic(p, doc)


def refresh(ws: Path, cfg: WorkspaceConfig, roster_names: list, now: dt.datetime | None = None,
            fetcher=fetch_ics) -> dict:
    """Rebuild schedule.json. Never raises: problems are recorded in the file.

    `roster_names` is the roster's student names, or the student dicts themselves —
    those also let each session of a student with several subjects say which it teaches.
    """
    students = [x for x in roster_names if isinstance(x, dict)]
    roster_names = [x.get("name", "") if isinstance(x, dict) else x for x in roster_names]
    tz = ZoneInfo(cfg.timezone or "UTC")
    now = (now or dt.datetime.now(tz)).astimezone(tz)
    today = now.date()
    last = today + dt.timedelta(days=max(1, cfg.calendar.lookaheadDays))
    win_start = dt.datetime.combine(today, dt.time(0, 0), tz)
    win_end = dt.datetime.combine(last + dt.timedelta(days=1), dt.time(0, 0), tz)

    previous = {}
    try:
        previous = json.loads(schedule_path(ws).read_text())
    except (FileNotFoundError, json.JSONDecodeError):
        pass

    doc: dict = {
        "_comment": "Written by TutorAssist from the tutor's calendar before every run. Read-only for the agent.",
        "fetchedAt": today.isoformat(),
        "refreshedAt": now.isoformat(timespec="seconds"),
        "timezone": cfg.timezone,
        "window": {"from": today.isoformat(), "to": last.isoformat()},
        "source": "ics" if cfg.calendar.icsUrl else "manual-only",
        "events": [],
    }

    cal_events: list[dict] = []
    url = cfg.calendar.icsUrl
    if url:
        try:
            ics = fetcher(url)
            cal_events = parse_events(ics, tz, win_start, win_end)
            try:
                save_feed(ws, url, ics, now)
            except OSError:
                pass  # a full or read-only disk: today's schedule still works
        except CalendarError as e:
            kept = _events_from_saved(ws, url, tz, win_start, win_end, previous)
            if kept is None:
                doc["error"] = str(e)
            else:
                cal_events, saved_at = kept
                doc["savedAt"] = saved_at.isoformat(timespec="seconds")
                why = "Can't reach your calendar right now." if isinstance(e, CalendarOffline) else f"{str(e).rstrip('.')}."
                doc["warning"] = f"{why} Showing the copy saved {_when(saved_at, now)}."
        flt = cfg.calendar.filter.strip().lower()
        if flt:
            cal_events = [e for e in cal_events if flt in e["summary"].lower()]

    events = cal_events + manual_events(ws, tz, today, last)
    for ev in events:
        if "student" not in ev:
            hit = match_student(ev["summary"], roster_names)
            if hit:
                ev["student"] = hit
        mins = event_minutes(ev)
        if mins is not None:
            ev["minutes"] = mins
    events.sort(key=lambda e: event_start(e, tz))
    try:
        annotate_subjects(ws, events, students, tz)
    except Exception as e:  # noqa: BLE001 — a bad map file must not stop the calendar
        doc["warning"] = (doc.get("warning", "") + f" Couldn't work out session subjects: {e}").strip()
    doc["events"] = events
    write_json_atomic(schedule_path(ws), doc)
    return doc


def load_schedule(ws: Path) -> dict:
    try:
        return json.loads(schedule_path(ws).read_text())
    except (FileNotFoundError, json.JSONDecodeError):
        return {"events": []}


def sessions_on(schedule: dict, day: dt.date, tz: ZoneInfo) -> list[dict]:
    return [e for e in schedule.get("events", []) if event_start(e, tz).date() == day]
