"""Run bookkeeping: queueing, live event fan-out, persistence, post-run tidy-up.

A *conversation* is a thread the tutor sees in the chat panel; each message the
tutor sends (or each Prep / Feedback button press) is a *run* inside it. Runs
in the same conversation resume the same Claude Code session, so follow-ups
("make problem 3 easier") keep their context. A new Prep always starts a new
conversation — the spec's no-chat-history rule means prep must work from
roster.json alone.

Only one run executes at a time per workspace (they all write roster.json);
later ones wait in a queue.
"""
from __future__ import annotations

import asyncio
import datetime as dt
import json
import re
import shutil
import threading
import time
import uuid
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

from . import calendar_ics, documents, guard, offline, roster, studio
from .config import WorkspaceConfig, write_json_atomic
from .engine import AgentProcess, RunSpec, claude_reachable, is_connection_error
from .offline import local, model
from .offline.actions import save_undo

STOPPED_WITH_APP = "The app stopped before this run finished."
LATEX_JUNK = {".aux", ".log", ".out", ".tex", ".fls", ".fdb_latexmk"}


@dataclass
class Run:
    id: str
    conversationId: str
    kind: str  # prep | feedback | chat
    prompt: str  # what the tutor typed / the button sent (shown in the chat)
    title: str
    status: str = "queued"  # queued | running | done | error | stopped
    createdAt: str = ""
    startedAt: str = ""
    endedAt: str = ""
    sessionId: str = ""
    costUsd: float | None = None
    summary: str = ""
    files: list[str] = field(default_factory=list)
    extraFiles: list[str] = field(default_factory=list)
    rosterChanges: list[dict] = field(default_factory=list)
    source: str = "app"  # app | schedule | cli
    attachments: list[str] = field(default_factory=list)
    engine: str = ""  # claude | offline (this computer), once the run has started
    needsClaude: bool = False  # offline: some or all of it is left for Claude
    choices: list[str] = field(default_factory=list)  # offline: answers to the question it asked
    canUndo: bool = False
    undone: bool = False
    # What the message was about, apart from its words: student, date, document, only (prep),
    # answers / notes (feedback), claudeOnly. Kept so it can be sent again.
    context: dict = field(default_factory=dict)

    def public(self) -> dict:
        return asdict(self)


class RunManager:
    def __init__(self, ws: Path):
        self.ws = ws
        self.dir = ws / ".tutor" / "runs"
        self.dir.mkdir(parents=True, exist_ok=True)
        self.lock = asyncio.Lock()
        self.runs: dict[str, Run] = {}
        self.events: dict[str, list[dict]] = {}
        self.subscribers: dict[str, list[asyncio.Queue]] = {}
        self.procs: dict[str, AgentProcess] = {}
        self.stops: dict[str, threading.Event] = {}  # offline runs in progress
        self.tasks: dict[str, asyncio.Task] = {}
        self.listeners: list[asyncio.Queue] = []  # app-wide notifications (run status changes)
        self.online: bool | None = None  # could Claude be reached, last time anyone looked
        self.notice: dict | None = None  # {"id", "text"}: a file was put back between runs; the UI shows it once
        self._load()

    # ------------------------------------------------------------------ persistence
    @property
    def _index_path(self) -> Path:
        return self.dir / "index.json"

    @property
    def _conv_path(self) -> Path:
        return self.ws / ".tutor" / "conversations.json"

    def _load(self) -> None:
        try:
            for raw in json.loads(self._index_path.read_text()):
                r = Run(**{k: v for k, v in raw.items() if k in Run.__dataclass_fields__})
                if r.status in ("queued", "running"):
                    r.status = "error"
                    r.summary = r.summary or STOPPED_WITH_APP
                self.runs[r.id] = r
        except (FileNotFoundError, json.JSONDecodeError):
            pass
        try:
            self.conversations: dict[str, dict] = {c["id"]: c for c in json.loads(self._conv_path.read_text())}
        except (FileNotFoundError, json.JSONDecodeError):
            self.conversations = {}

    def _save(self) -> None:
        runs = sorted(self.runs.values(), key=lambda r: r.createdAt)[-500:]
        write_json_atomic(self._index_path, [r.public() for r in runs])
        convs = sorted(self.conversations.values(), key=lambda c: c["updatedAt"])[-200:]
        write_json_atomic(self._conv_path, convs)

    def event_log(self, run_id: str) -> list[dict]:
        if run_id in self.events:
            return self.events[run_id]
        p = self.dir / f"{run_id}.jsonl"
        if not p.exists():
            return []
        return [json.loads(line) for line in p.read_text().splitlines() if line.strip()]

    # ------------------------------------------------------------------ pub/sub
    def subscribe(self, run_id: str) -> asyncio.Queue:
        q: asyncio.Queue = asyncio.Queue()
        self.subscribers.setdefault(run_id, []).append(q)
        return q

    def unsubscribe(self, run_id: str, q: asyncio.Queue) -> None:
        if q in self.subscribers.get(run_id, []):
            self.subscribers[run_id].remove(q)

    def listen(self) -> asyncio.Queue:
        q: asyncio.Queue = asyncio.Queue()
        self.listeners.append(q)
        return q

    def unlisten(self, q: asyncio.Queue) -> None:
        if q in self.listeners:
            self.listeners.remove(q)

    def _notify(self, run: Run) -> None:
        for q in list(self.listeners):
            q.put_nowait({"t": "run", "run": run.public()})

    def _emit(self, run: Run, ev: dict) -> None:
        log = self.events.setdefault(run.id, [])
        ev = {**ev, "ts": time.time(), "seq": len(log)}
        log.append(ev)
        with open(self.dir / f"{run.id}.jsonl", "a", encoding="utf-8") as fh:
            fh.write(json.dumps(ev, ensure_ascii=False) + "\n")
        for q in list(self.subscribers.get(run.id, [])):
            q.put_nowait(ev)

    # ------------------------------------------------------------------ public API
    def busy(self) -> bool:
        return any(r.status in ("queued", "running") for r in self.runs.values())

    def start(self, *, kind: str, prompt: str, agent_prompt: str | None = None, title: str = "",
              conversation_id: str | None = None, source: str = "app",
              attachments: list[str] | None = None, student: str | None = None,
              engine: str = "", context: dict | None = None) -> Run:
        """`engine` forces who does it ("claude" / "offline"); by default the settings and
        the connection decide when the run starts."""
        now = dt.datetime.now().astimezone().isoformat(timespec="seconds")
        if conversation_id and conversation_id in self.conversations:
            conv = self.conversations[conversation_id]
        else:
            conv = {"id": uuid.uuid4().hex[:12], "title": title or _title_from(prompt), "kind": kind,
                    "student": student, "sessionId": "", "createdAt": now, "updatedAt": now, "runIds": []}
            self.conversations[conv["id"]] = conv
        run = Run(id=uuid.uuid4().hex[:12], conversationId=conv["id"], kind=kind, prompt=prompt,
                  title=title or _title_from(prompt), createdAt=now, source=source,
                  attachments=attachments or [], engine=engine, context=context or {})
        conv["runIds"].append(run.id)
        conv["updatedAt"] = now
        self.runs[run.id] = run
        self.events[run.id] = []
        self._save()
        self._notify(run)
        self.tasks[run.id] = asyncio.create_task(self._execute(run, agent_prompt or prompt))
        return run

    async def cancel(self, run_id: str) -> None:
        run = self.runs.get(run_id)
        if not run:
            return
        if run.status == "queued":
            run.status = "stopped"
            task = self.tasks.get(run_id)
            if task:
                task.cancel()
            self._emit(run, {"t": "done", "status": "stopped"})
            self._save()
            self._notify(run)
        elif run_id in self.procs:
            await self.procs[run_id].cancel()
        elif run_id in self.stops:
            self.stops[run_id].set()

    def _recap(self, conv: dict, current_run_id: str, limit: int = 8) -> str:
        prior = [self.runs[r] for r in conv.get("runIds", []) if r != current_run_id and r in self.runs]
        lines = []
        for r in prior[-limit:]:
            lines.append(f"Tutor: {_clip(r.prompt, 1500)}")
            if r.summary:
                lines.append(f"You: {_clip(r.summary, 2500)}")
        if not lines:
            return ""
        return ("[Earlier in this conversation. The previous Claude session is no longer available, "
                "so here is what was said; any files it mentions are still in the workspace.]\n\n"
                + "\n\n".join(lines) + "\n\n[The tutor's new message follows.]\n\n")

    def _offline_recap(self, conv: dict, current_run_id: str) -> str:
        """What the app itself did in this conversation since Claude last took part: Claude's
        own session doesn't have it."""
        since: list[Run] = []
        for rid in conv.get("runIds", []):
            r = self.runs.get(rid)
            if r and rid != current_run_id:
                since = [] if r.engine == "claude" and r.sessionId else since + ([r] if r.engine == "offline" else [])
        if not since:
            return ""
        lines = []
        for r in since[-8:]:
            lines.append(f"Tutor: {_clip(r.prompt, 800)}\nApp: {_clip(r.summary, 1500)}" + ("\n(The tutor then undid this.)" if r.undone else ""))
        return ("[Since your last turn here, TutorAssist answered these messages by itself, without you. What it says it "
                "changed is already saved in roster.json, so don't repeat it: do only what is still left.]\n\n"
                + "\n\n".join(lines) + "\n\n[The tutor's new message follows.]\n\n")

    # ------------------------------------------------------------------ connection
    async def check_online(self) -> bool:
        """Look whether Claude can be reached now, and tell the open windows when that changed."""
        now = await asyncio.to_thread(claude_reachable)
        if now != self.online:
            self.online = now
            for q in list(self.listeners):
                q.put_nowait({"t": "changed", "what": "online"})
        return now

    async def _choose_engine(self, run: Run, cfg: WorkspaceConfig) -> str:
        if run.engine:
            return run.engine
        if cfg.engine == "offline":
            return "offline"
        return "claude" if await self.check_online() else "offline"

    # ------------------------------------------------------------------ damaged files (guard.py)
    async def heal(self) -> None:
        """Between runs: put back a file that can't be read, and keep a copy of the ones that can."""
        if self.lock.locked():  # a run is working: it looks after its own files
            return
        async with self.lock:
            texts = await asyncio.to_thread(guard.heal, self.ws)
            await asyncio.to_thread(guard.keep, self.ws)
        if texts:
            self.notice = {"id": uuid.uuid4().hex[:8], "text": "\n".join(texts)}
            for q in list(self.listeners):
                q.put_nowait({"t": "changed", "what": "roster.json"})

    def _watch(self, run: Run, known: frozenset[str], caught: set[str]) -> None:
        """After each of the agent's steps: note a file it just broke or fixed, and copy the good ones."""
        bad = {f.rel for f in guard.faults(self.ws, known)}
        for rel in sorted(bad - caught):
            self._emit(run, {"t": "guard", "state": "caught", "text": f"Caught a mistake in {rel}: Claude has to fix it"})
        for rel in sorted(caught - bad):
            self._emit(run, {"t": "guard", "state": "fixed", "text": f"Claude fixed {rel}"})
        caught.clear()
        caught.update(bad)
        guard.keep(self.ws, known)

    async def _send_back(self, run: Run, conv: dict, cfg: WorkspaceConfig, known: frozenset[str], caught: set[str]) -> bool:
        """The run ended with a damaged file: resume its session with the error until it's fixed.
        Returns False when the tutor stopped it."""
        for _ in range(guard.TRIES):
            found = guard.faults(self.ws, known)
            if not found:
                break
            self._watch(run, known, caught)
            self._emit(run, {"t": "status", "text": f"Asking Claude to fix {', '.join(f.rel for f in found)}…"})
            proc = AgentProcess(RunSpec(workspace=self.ws, prompt=guard.send_back(found), system_append=run_context(cfg, run.kind),
                                        resume_session=run.sessionId, model=cfg.model, full_shell=cfg.shellAccess == "full"))
            self.procs[run.id] = proc
            ok = False
            try:
                async for ev in proc.events():
                    if ev["t"] in ("init", "result") and ev.get("sessionId"):
                        run.sessionId = conv["sessionId"] = ev["sessionId"]
                    if ev["t"] == "result":
                        ok = bool(ev.get("ok"))
                        run.costUsd = ev.get("costUsd") or run.costUsd
                    elif ev["t"] in ("tool", "tool_result", "status"):  # its words stay out: the report is the first run's
                        self._emit(run, ev)
                    if ev["t"] == "tool_result":
                        self._watch(run, known, caught)
            except Exception as e:  # noqa: BLE001 — the last good copy is next
                self._emit(run, {"t": "status", "text": f"Claude couldn't be asked: {e}"})
            finally:
                self.procs.pop(run.id, None)
            self._watch(run, known, caught)
            if proc.cancelled:
                return False
            if not ok:  # no connection, a usage limit: asking again won't help
                break
        return True

    def _put_back(self, run: Run, conv: dict, known: frozenset[str]) -> list[str]:
        """The last step: whatever is still damaged goes back to its last good copy."""
        notes = [t for f in guard.faults(self.ws, known) if (t := guard.restore(self.ws, f))]
        for t in notes:
            self._emit(run, {"t": "guard", "state": "restored", "text": t})
        if notes:  # Claude's own session still believes its edit was saved
            conv["guardNote"] = " ".join(notes)
        guard.keep(self.ws, known)
        return notes

    # ------------------------------------------------------------------ this computer
    async def _run_offline(self, run: Run, conv: dict, cfg: WorkspaceConfig, tz: ZoneInfo, known: frozenset[str] = frozenset()) -> None:
        self._emit(run, {"t": "status", "text": "Working on this computer…"})
        c = run.context
        try:
            before = roster.load(self.ws)
        except roster.RosterError:
            before = {"students": []}
        reply = None
        pending = conv.pop("offlinePending", None)
        loop, stop = asyncio.get_running_loop(), threading.Event()
        self.stops[run.id] = stop

        def say(text: str) -> None:  # called from the worker thread
            loop.call_soon_threadsafe(self._emit, run, {"t": "status", "text": text})

        try:
            if c.get("claudeOnly"):
                reply = offline.Reply(f"{c['claudeOnly']} needs Claude, so it has to wait until you're online.", needs_claude=True)
            else:
                text = c.get("text", run.prompt)
                if run.kind == "feedback":
                    text = c.get("notes") or ""
                reply = await asyncio.to_thread(offline.handle, offline.Context(
                    ws=self.ws, text=text, now=dt.datetime.now(tz), kind=run.kind, student=c.get("student"), date=c.get("date"),
                    only=list(c.get("only") or []), pending=pending, attachments=bool(run.attachments),
                    typed=c.get("answers") or "", document=c.get("document") or None, last_doc=self._last_doc(conv, run.id),
                    pictures=[a for a in run.attachments if Path(a).suffix.lower() in local.PICTURES], history=self._said(conv, run.id),
                    model=(lambda: model.connect(cfg.localModel, stopped=stop.is_set, say=say)) if cfg.localModel else None,
                    say=say, stopped=stop.is_set))
        except Exception as e:  # noqa: BLE001 — a bad rule or file must end as a message, not a stuck run
            self._emit(run, {"t": "error", "text": f"The app hit an error: {e}"})
            run.status, run.summary = "error", f"The app hit an error: {e}"
        finally:
            self.stops.pop(run.id, None)
        if reply:
            if reply.answered:  # "Send to Claude" then sends the message that was asked about, not "2"
                run.context = {**run.context, "origin": pending.get("run", "")}
            if reply.pending:
                conv["offlinePending"] = {**reply.pending, "run": run.context.get("origin") or run.id}
            if reply.undo:
                save_undo(self.ws, run.id, reply.undo)
                run.canUndo = True
            if reply.undone:
                self._mark_undone(reply.undone)
            run.needsClaude, run.choices, run.files = reply.needs_claude, reply.choices, reply.files
            put_back = self._put_back(run, conv, known)
            try:
                after = roster.load(self.ws)
                run.rosterChanges = roster.diff_students(before, after)
                if reply.schedule_changed:
                    await asyncio.to_thread(calendar_ics.refresh, self.ws, cfg, list(after.get("students", [])))
                elif run.rosterChanges:
                    await asyncio.to_thread(calendar_ics.reannotate, self.ws, after.get("students", []), tz)
            except Exception:  # noqa: BLE001 — the next calendar refresh redoes it anyway
                pass
            run.status, run.summary = "stopped" if reply.stopped else "done", "\n\n".join([reply.text, *put_back])
            self._emit(run, {"t": "text", "text": reply.text})
            self._emit(run, {"t": "result", "ok": True, "text": reply.text})
            if run.files:
                self._emit(run, {"t": "files", "files": run.files, "extra": []})
            if run.rosterChanges:
                self._emit(run, {"t": "roster", "changes": run.rosterChanges})
        run.endedAt = dt.datetime.now().astimezone().isoformat(timespec="seconds")
        conv["updatedAt"] = run.endedAt
        self._save()
        self._emit(run, {"t": "done", "status": run.status})
        self._notify(run)
        self.events.pop(run.id, None)

    def _said(self, conv: dict, current: str) -> str:
        """The last few messages here, short: what "do that again" may point at."""
        prior = [self.runs[r] for r in conv.get("runIds", []) if r != current and r in self.runs]
        return "\n".join(f"Tutor: {_clip(r.prompt, 300)}\nApp: {_clip(r.summary, 400)}" for r in prior[-3:])

    def _last_doc(self, conv: dict, current: str) -> str | None:
        """The kind of document this conversation last made or changed: what "make it shorter" means."""
        for rid in reversed(conv.get("runIds", [])):
            r = self.runs.get(rid)
            if r and rid != current and r.files and not r.undone:
                kinds = [m.group(1) for f in r.files if (m := re.search(r"_(Guided|Eval|Homework)(?:_Answers)?\.pdf$", f))]
                if kinds:
                    return kinds[-1]
        return None

    def _mark_undone(self, run_id: str) -> None:
        r = self.runs.get(run_id)
        if r:
            r.canUndo, r.undone = False, True
            self._notify(r)

    async def undo(self, run_id: str) -> str:
        """Take back what an offline run changed (the Undo button)."""
        async with self.lock:
            text = await asyncio.to_thread(offline.undo, self.ws, run_id)
            cfg = WorkspaceConfig.load(self.ws)
            await asyncio.to_thread(calendar_ics.refresh, self.ws, cfg, guard.students(self.ws))
            self._mark_undone(run_id)
            self._save()
            return text

    # ------------------------------------------------------------------ execution
    async def _execute(self, run: Run, agent_prompt: str) -> None:
        try:
            async with self.lock:
                await self._execute_locked(run, agent_prompt)
        except asyncio.CancelledError:
            return

    async def _execute_locked(self, run: Run, agent_prompt: str) -> None:
        cfg = WorkspaceConfig.load(self.ws)
        tz = ZoneInfo(cfg.timezone or "UTC")
        conv = self.conversations[run.conversationId]
        run.status = "running"
        run.startedAt = dt.datetime.now().astimezone().isoformat(timespec="seconds")
        self._save()
        self._notify(run)
        self._emit(run, {"t": "status", "text": "Refreshing the calendar…"})

        # 0. Start from files that can be read, and keep a copy of them as they are now.
        for text in await asyncio.to_thread(guard.heal, self.ws):
            self._emit(run, {"t": "guard", "state": "restored", "text": text})
        known = guard.rule_faults(self.ws)
        guard.keep(self.ws, known, history=True)

        # 1. Fresh schedule.json for the agent.
        sched = await asyncio.to_thread(calendar_ics.refresh, self.ws, cfg, guard.students(self.ws))
        if sched.get("error"):
            self._emit(run, {"t": "status", "text": f"Calendar problem: {sched['error']}"})
        elif sched.get("savedAt"):
            self._emit(run, {"t": "status", "text": sched.get("warning", "")})

        run.engine = await self._choose_engine(run, cfg)
        if run.engine == "offline":
            await self._run_offline(run, conv, cfg, tz, known)
            return
        conv.pop("offlinePending", None)

        # 2. Snapshots for the post-run report.
        try:
            roster_before = roster.load(self.ws)
        except roster.RosterError:
            roster_before = {"students": []}
        material_before = _snapshot(self.ws / "material")
        work_before = _snapshot(self.ws / ".work" / "other")
        sources_before = _snapshot(self.ws / ".work" / "sources")
        for d in ("sources", "scratch", "inbox", "other"):
            (self.ws / ".work" / d).mkdir(parents=True, exist_ok=True)

        now = dt.datetime.now(tz)
        stamped = (f"[{now:%A %Y-%m-%d, %H:%M} {cfg.timezone} — sent from TutorAssist]\n\n"
                   + self._offline_recap(conv, run.id) + _guard_recap(conv.pop("guardNote", "")) + agent_prompt)
        resume = conv.get("sessionId") or None
        prompt_text = stamped
        self._emit(run, {"t": "status", "text": "Starting Claude…"})
        final: dict[str, Any] | None = None
        error_text = ""
        caught: set[str] = set()  # guarded files that are broken right now
        for _attempt in range(2):
            spec = RunSpec(
                workspace=self.ws,
                prompt=prompt_text,
                system_append=run_context(cfg, run.kind),
                resume_session=resume,
                model=cfg.model,
                full_shell=cfg.shellAccess == "full",
            )
            proc = AgentProcess(spec)
            self.procs[run.id] = proc
            final, error_text, lost = None, "", False
            started = False
            source_writes: dict[str, tuple[str, float]] = {}  # tool id → (source, start)
            try:
                async for ev in proc.events():
                    if resume and not started and ev["t"] in ("result", "error") and _session_missing(ev):
                        lost = True  # Claude Code no longer has this chat (e.g. the folder moved)
                        continue
                    if ev["t"] == "init" and ev.get("sessionId"):
                        started = True
                        run.sessionId = ev["sessionId"]
                        conv["sessionId"] = ev["sessionId"]
                        self._save()
                    elif ev["t"] == "result":
                        final = ev
                        if ev.get("sessionId"):
                            run.sessionId = conv["sessionId"] = ev["sessionId"]
                    elif ev["t"] == "error":
                        error_text = ev["text"]
                    self._emit(run, ev)
                    if ev["t"] == "tool" and str(ev.get("path", "")).endswith(".txt"):
                        rel = _ws_rel(self.ws, ev["path"])
                        if rel and rel.startswith(".work/sources/"):
                            source_writes[ev.get("id", "")] = (rel, time.time() - 1)
                    elif ev["t"] == "tool_result" and ev.get("id") in source_writes:
                        rel, since = source_writes.pop(ev["id"])
                        report = _hook_report(self.ws, rel, since)
                        if report:
                            self._emit(run, {"t": "build", **report})
                    if ev["t"] == "tool_result":
                        self._watch(run, known, caught)
            except Exception as e:  # noqa: BLE001 — surface anything unexpected in the chat
                error_text = f"The app hit an error while running Claude: {e}"
                self._emit(run, {"t": "error", "text": error_text})
            finally:
                self.procs.pop(run.id, None)
            if not (lost and not started and not proc.cancelled):
                break
            # Carry the conversation into a fresh Claude session, with a recap from the
            # app's own record of it.
            conv["sessionId"] = ""
            resume = None
            prompt_text = self._recap(conv, run.id) + stamped
            self._emit(run, {"t": "status", "text": "Picking this conversation back up in a new Claude session…"})

        # 2b. A file this run left damaged goes back to Claude, and if that fails, back to its last good copy.
        stopped = proc.cancelled
        if final and final.get("costUsd") is not None:
            run.costUsd = final["costUsd"]
        if final and run.sessionId and not stopped and not is_connection_error(final.get("text") or ""):
            stopped = not await self._send_back(run, conv, cfg, known, caught)
        put_back = self._put_back(run, conv, known)

        # 3. Post-run: build any source the agent saved whose PDFs aren't current (the hook
        #    normally built them already). material/ keeps only the five session PDFs per
        #    student: LaTeX by-products this run left are deleted, anything else is moved to
        #    .work/ (still shown in the app). Then report the files and roster changes.
        for rel, m in _snapshot(self.ws / ".work" / "sources").items():
            src = self.ws / ".work" / rel
            if sources_before.get(rel) == m or not studio.needs_build(self.ws, src):
                continue
            res = await asyncio.to_thread(studio.build_source, self.ws, src)
            self._emit(run, {"t": "build", "ok": res.ok, "text": res.message(), "final": True})
        changed = [p for p, m in _snapshot(self.ws / "material").items() if material_before.get(p) != m]
        for rel in changed:  # incl. odd names like X.pdf.tex from a bad -o
            if Path(rel).suffix in LATEX_JUNK:
                (self.ws / rel).unlink(missing_ok=True)
        await asyncio.to_thread(documents.tidy, self.ws)
        after = _snapshot(self.ws / "material")
        run.files = sorted(p for p, m in after.items() if material_before.get(p) != m)
        run.extraFiles = sorted(
            ".work/other/" + p.split("/", 1)[1] for p, m in _snapshot(self.ws / ".work" / "other").items()
            if work_before.get(p) != m)
        try:
            after_roster = roster.load(self.ws)
            run.rosterChanges = roster.diff_students(roster_before, after_roster)
            if run.rosterChanges:
                problems = roster.validate(after_roster)
                if problems:
                    self._emit(run, {"t": "error", "text": "roster.json doesn't match its schema after this run: "
                                     + "; ".join(problems[:4]) + " — ask the agent to fix it."})
                try:  # the session subjects on the desk follow the roster's subjects and days
                    await asyncio.to_thread(calendar_ics.reannotate, self.ws, after_roster.get("students", []),
                                            ZoneInfo(cfg.timezone or "UTC"))
                except Exception:  # noqa: BLE001 — the next calendar refresh redoes it anyway
                    pass
        except roster.RosterError as e:
            run.rosterChanges = []
            self._emit(run, {"t": "error", "text": f"roster.json is no longer valid JSON after this run: {e}"})
        if run.files or run.extraFiles:
            self._emit(run, {"t": "files", "files": run.files, "extra": run.extraFiles})
        if run.rosterChanges:
            self._emit(run, {"t": "roster", "changes": run.rosterChanges})

        if stopped:
            run.status = "stopped"
        elif final and final.get("ok"):
            run.status = "done"
        else:
            run.status = "error"
        run.summary = "\n\n".join(x for x in [(final or {}).get("text") or error_text, *put_back] if x)
        run.endedAt = dt.datetime.now().astimezone().isoformat(timespec="seconds")
        conv["updatedAt"] = run.endedAt
        self._emit(run, {"t": "done", "status": run.status})
        self._save()
        self._notify(run)
        self.events.pop(run.id, None)


def run_context(cfg: WorkspaceConfig, kind: str) -> str:
    return (
        "# Run context (from TutorAssist)\n"
        f"- Tutor: {cfg.tutorName or 'the tutor'}\n"
        f"- Tutor's timezone: {cfg.timezone}\n"
        "- Today's date and the current time are stamped at the top of each message — use the "
        "latest stamp as \"today\".\n"
        f"- This conversation started as a **{kind}** run. Follow CLAUDE.md "
        "(\"Running inside TutorAssist\" covers headless runs and the final report).\n"
    )


def _guard_recap(note: str) -> str:
    return (f"[Since your last turn: {note} Your own notes of what you saved there are out of date, so read the file again "
            "before you use or change it, and tell the tutor if something needs to be recorded again.]\n\n") if note else ""


def _ws_rel(ws: Path, path: str) -> str:
    try:
        return str(Path(path).resolve().relative_to(ws.resolve()))
    except (ValueError, OSError):
        return ""


def _hook_report(ws: Path, source_rel: str, since: float) -> dict | None:
    from .studio.hook import report_path

    try:
        data = json.loads(report_path(ws, source_rel).read_text())
    except (OSError, json.JSONDecodeError):
        return None
    if data.get("at", 0) < since:
        return None
    return {"ok": bool(data.get("ok")), "text": str(data.get("text", ""))}


def _session_missing(ev: dict) -> bool:
    """Claude Code's answer to --resume with a session it doesn't have (for this folder)."""
    text = " ".join([ev.get("text") or "", *(ev.get("errors") or [])])
    return "No conversation found" in text


def _clip(text: str, n: int) -> str:
    text = (text or "").strip()
    return text if len(text) <= n else text[: n - 1] + "…"


def _title_from(prompt: str) -> str:
    line = " ".join(prompt.strip().split())
    return line[:60] + ("…" if len(line) > 60 else "")


def _snapshot(root: Path) -> dict[str, float]:
    if not root.exists():
        return {}
    base = root.parent
    return {str(p.relative_to(base)): p.stat().st_mtime for p in root.rglob("*") if p.is_file()}


def clear_scratch(ws: Path) -> None:
    s = ws / ".work" / "scratch"
    if s.exists():
        shutil.rmtree(s, ignore_errors=True)
    s.mkdir(parents=True, exist_ok=True)
