"""Background jobs while the server runs: calendar refresh and the daily auto-prep."""
from __future__ import annotations

import asyncio
import datetime as dt
import json
import logging
from pathlib import Path
from zoneinfo import ZoneInfo

from . import calendar_ics, guard
from .config import WorkspaceConfig, write_json_atomic
from .engine import claude_reachable, is_connection_error
from .runs import STOPPED_WITH_APP, RunManager, clear_scratch

log = logging.getLogger("tutorassist.scheduler")
CALENDAR_EVERY = dt.timedelta(minutes=15)
# If the computer was asleep at prep time, still run when it wakes — up to this late.
CATCH_UP = dt.timedelta(hours=10)
# A run that lost its connection is tried again after these waits, at most MAX_TRIES runs a
# day. (With no connection at all nothing starts, so waiting for internet costs no tries.)
RETRY_AFTER = [dt.timedelta(minutes=m) for m in (2, 10, 30, 60)]
MAX_TRIES = 5
LATE = dt.timedelta(minutes=10)  # starting this long after the set time counts as late
# Still no connection this close to a session: this computer makes its worksheet itself.
LOCAL_BEFORE = dt.timedelta(minutes=60)


def _state_path(ws: Path) -> Path:
    return ws / ".tutor" / "state.json"


def load_state(ws: Path) -> dict:
    try:
        return json.loads(_state_path(ws).read_text())
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def save_state(ws: Path, st: dict) -> None:
    write_json_atomic(_state_path(ws), st)


def roster_names(ws: Path) -> list[dict]:
    """The roster's students (calendar_ics.refresh takes them for names and subjects)."""
    return guard.students(ws)


def prep_prompt(day: dt.date, today: dt.date, only: list[str] | None = None) -> str:
    p = "prep today" if day == today else f"prep {day.isoformat()}"
    if only:
        p += " — only for: " + ", ".join(only)
    return p


def _scheduled_at(cfg: WorkspaceConfig, now: dt.datetime) -> dt.datetime | None:
    try:
        hh, mm = (int(x) for x in cfg.autoPrep.time.split(":"))
        return now.replace(hour=hh, minute=mm, second=0, microsecond=0)
    except ValueError:
        return None


def due_auto_prep(cfg: WorkspaceConfig, state: dict, now: dt.datetime) -> bool:
    """Is today's prep still to do? ``lastAutoPrep`` is only set once the day is settled, so
    a morning without internet stays due until it works (or the catch-up window ends)."""
    ap = cfg.autoPrep
    if not ap.enabled or now.weekday() not in ap.days:
        return False
    if state.get("lastAutoPrep") == now.date().isoformat():
        return False
    at = _scheduled_at(cfg, now)
    return at is not None and at <= now <= at + CATCH_UP


def prepped(ws: Path, student: str, day: dt.date) -> bool:
    """Does this student's session already have its worksheet and eval?"""
    d, folder = day.isoformat(), ws / "material" / day.isoformat()
    return all((folder / f"{student}_{d}_{t}.pdf").exists() for t in ("Guided", "Eval"))


async def auto_prep_tick(ws: Path, runs: RunManager, cfg: WorkspaceConfig, now: dt.datetime,
                         reachable=claude_reachable, refresh=calendar_ics.refresh) -> str:
    """One look at the daily prep. Returns what happened (for the log and the tests):
    ``not-due``, ``busy``, ``offline``, ``backoff``, ``calendar``, ``none``, ``started``,
    ``local``, ``done`` or ``gave-up``.

    ``state["autoPrep"]`` tracks today's attempts: ``{"date", "tries", "runId", "nextTry",
    "waiting", "local"}``. The day is settled (``lastAutoPrep``) when a run ends in anything
    other than a connection problem, when there is nothing to prep, or after MAX_TRIES runs.
    With no connection the day waits for Claude, except that a session about to start
    (LOCAL_BEFORE), or whatever is left when the catch-up window closes, is prepped on this
    computer; ``local`` lists the students done that way.
    """
    state = load_state(ws)
    today = now.date()

    def settle(result: str) -> str:
        state["lastAutoPrep"] = today.isoformat()
        state.pop("autoPrep", None)
        save_state(ws, state)
        return result

    def hold(**changes) -> None:
        new = {**ap, **changes}
        if new != state.get("autoPrep"):
            state["autoPrep"] = new
            save_state(ws, state)

    if not due_auto_prep(cfg, state, now):
        if state.pop("autoPrep", None) is not None:  # the window ended while still waiting
            save_state(ws, state)
        return "not-due"
    if runs.busy():
        return "busy"
    ap = state.get("autoPrep") or {}
    if ap.get("date") != today.isoformat():
        ap = {"date": today.isoformat(), "tries": 0}

    if ap.get("runId"):  # how did the last attempt end?
        run = runs.runs.get(ap["runId"])
        if run is None or run.status != "error" or not (
                is_connection_error(run.summary) or run.summary == STOPPED_WITH_APP):
            return settle("done")
        if ap["tries"] >= MAX_TRIES:
            return settle("gave-up")
        wait = RETRY_AFTER[min(ap["tries"], len(RETRY_AFTER)) - 1]
        hold(runId="", nextTry=(now + wait).isoformat(timespec="seconds"), waiting="retry")
        ap = state["autoPrep"]
    if ap.get("nextTry") and now < dt.datetime.fromisoformat(ap["nextTry"]):
        return "backoff"

    tz = now.tzinfo
    local = cfg.engine == "offline"  # this computer only: no connection needed
    if not local and not await asyncio.to_thread(reachable):
        # Only say it's waiting when the saved schedule has someone to prep.
        saved = calendar_ics.sessions_on(calendar_ics.load_schedule(ws), today, tz)
        left = [e for e in saved if e.get("student") and not prepped(ws, e["student"], today)]
        at = _scheduled_at(cfg, now)
        closing = at is not None and now >= at + CATCH_UP - LATE  # the last look of the day: evening sessions too
        soon = list(dict.fromkeys(e["student"] for e in left if e["student"] not in ap.get("local", [])
                                  and (closing or now >= calendar_ics.event_start(e, tz) - LOCAL_BEFORE)))
        if soon:
            runs.start(kind="prep", prompt=prep_prompt(today, today, soon), title=f"Daily prep: {', '.join(soon)}",
                       source="schedule", engine="offline", context={"date": today.isoformat(), "only": soon})
            hold(local=[*ap.get("local", []), *soon], waiting="offline" if len({e["student"] for e in left}) > len(soon) else "")
            return "local"
        hold(waiting="offline" if left or not saved and not cfg.autoPrep.onlyWhenSessions else "")
        return "offline"

    sched = await asyncio.to_thread(refresh, ws, cfg, roster_names(ws))
    todays = calendar_ics.sessions_on(sched, today, tz)
    if sched.get("error") and not todays:
        # The calendar can't say whether there are sessions, so don't write the day off.
        hold(waiting="", nextTry=(now + RETRY_AFTER[0]).isoformat(timespec="seconds"))
        return "calendar"
    if not todays and cfg.autoPrep.onlyWhenSessions:
        return settle("none")

    # A late or repeated start only makes what's still missing: the tutor may have prepped
    # someone by hand meanwhile, or the last attempt may have finished some students.
    only = None
    at = _scheduled_at(cfg, now)
    if todays and (ap["tries"] or ap.get("local") or (at and now - at > LATE)):
        names = list(dict.fromkeys(e["student"] for e in todays if e.get("student")))
        only = [n for n in names if not prepped(ws, n, today)]
        if names and not only:
            return settle("done")
        if len(only) == len(names):
            only = None
    names = ", ".join(only or dict.fromkeys(e.get("student") or e["summary"] for e in todays)) or "no sessions found"
    run = runs.start(kind="prep", prompt=prep_prompt(today, today, only), title=f"Daily prep: {names}",
                     source="schedule", engine="offline" if local else "claude",
                     context={"date": today.isoformat(), "only": only or []})
    hold(runId=run.id, tries=ap["tries"] + 1, waiting="", nextTry="")
    return "started"


async def loop(ws: Path, runs: RunManager, stop: asyncio.Event) -> None:
    last_cal: dt.datetime | None = None
    last_result = ""
    while not stop.is_set():
        try:
            cfg = WorkspaceConfig.load(ws)
            tz = ZoneInfo(cfg.timezone or "UTC")
            now = dt.datetime.now(tz)
            state = load_state(ws)

            if not runs.busy():  # a file that broke between runs is put back before anything uses it
                await runs.heal()

            if state.get("scratchCleared") != now.date().isoformat() and not runs.busy():
                clear_scratch(ws)
                state["scratchCleared"] = now.date().isoformat()
                save_state(ws, state)

            if last_cal is None or now - last_cal >= CALENDAR_EVERY:
                if not runs.busy():
                    await asyncio.to_thread(calendar_ics.refresh, ws, cfg, roster_names(ws))
                last_cal = now

            if runs.listeners:  # someone has the app open: keep its online / offline sign right
                await runs.check_online()

            result = await auto_prep_tick(ws, runs, cfg, now)
            if result != last_result and result not in ("not-due", "busy"):
                log.info("auto-prep for %s: %s", now.date(), result)
            last_result = result
        except Exception:  # noqa: BLE001 — a bad config must never kill the loop
            log.exception("scheduler tick failed")
        try:
            await asyncio.wait_for(stop.wait(), timeout=30)
        except asyncio.TimeoutError:
            pass
