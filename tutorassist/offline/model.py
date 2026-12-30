"""The local model (optional): a language model run by Ollama on this computer.

It fills three gaps, and never writes to the roster or a document by itself:

* ``read_request()`` turns a request the rules couldn't read into the same plain actions they
  make. Topics and problem numbers are checked against the map and the page, and anything that
  changes a student's record is put to the tutor first (``core.handle``).
* ``writer()`` writes new problems when the lesson database has none left, or in a style it
  doesn't have. Each comes with a statement of its math that sympy checks (``mathcheck.verify``);
  one sympy can't check is solved a second time from scratch, and kept (and pointed out) only
  when both answers agree.
* ``write()`` answers in prose (a note to a parent, an explanation), marked as unchecked.

Only a server on this computer is ever used: student names must not leave it.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import threading
import time
import urllib.error
import urllib.request
from collections.abc import Callable, Iterator
from pathlib import Path
from urllib.parse import urlparse

GB = 1024 ** 3
# What the app offers to download: (tag, memory it wants in GB, what it's like). The size shown
# comes from Ollama's own registry at the moment it's asked for.
OFFERS = [
    ("gemma4:e4b-it-qat", 8, "Light: for a computer with 8 to 16 GB of memory"),
    ("gemma4:12b-it-qat", 16, "Balanced: leaves room for your other apps"),
    ("gemma4:26b-a4b-it-qat", 24, "Strongest that fits 24 GB: close other big apps while it works"),
]
REGISTRY = "https://registry.ollama.ai/v2/library/{name}/manifests/{tag}"
APP = Path("/Applications/Ollama.app/Contents/Resources/ollama")


class ModelError(RuntimeError):
    pass


class Stopped(ModelError):
    pass


# --------------------------------------------------------------------------- the server
def base() -> str:
    """Ollama's address. Anything that isn't this computer is ignored."""
    raw = (os.environ.get("OLLAMA_HOST") or "").strip()
    u = urlparse(raw if "//" in raw else f"http://{raw}") if raw else None
    host = (u.hostname or "") if u else ""
    port = (u.port if u else None) or 11434
    return f"http://{host if host in ('localhost', '::1') else '127.0.0.1'}:{port}".replace("//::1", "//[::1]")


_open = urllib.request.build_opener(urllib.request.ProxyHandler({})).open  # a proxy must never see these


def _call(path: str, body: dict | None = None, timeout: float = 5):
    req = urllib.request.Request(base() + path, data=json.dumps(body).encode() if body is not None else None,
                                 headers={"Content-Type": "application/json"}, method="POST" if body is not None else "GET")
    return _open(req, timeout=timeout)


def program() -> str | None:
    return shutil.which("ollama") or (str(APP) if APP.exists() else None)


def running() -> bool:
    try:
        with _call("/api/version", timeout=1.5) as r:
            return r.status == 200
    except (OSError, ValueError):
        return False


def start(wait: float = 15) -> bool:
    """Start Ollama when it's installed and not running. It keeps running after the app stops."""
    if running():
        return True
    exe = program()
    if not exe:
        return False
    try:
        subprocess.Popen([exe, "serve"], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    except OSError:
        return False
    end = time.time() + wait
    while time.time() < end:
        if running():
            return True
        time.sleep(.3)
    return False


def models() -> list[dict]:
    """What's downloaded: name, size in GB, and whether it reads pictures."""
    try:
        with _call("/api/tags") as r:
            got = json.load(r).get("models") or []
    except (OSError, ValueError):
        return []
    out = []
    for m in got:
        fam = " ".join((m.get("details") or {}).get("families") or [])
        if "bert" in fam or "embed" in m.get("name", ""):
            continue  # these don't write
        out.append({"name": m.get("name", ""), "gb": round((m.get("size") or 0) / 1e9, 1)})
    return sorted(out, key=lambda m: m["name"])


def memory_gb() -> int:
    try:
        return round(os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / GB)
    except (ValueError, OSError, AttributeError):
        return 0


def suggested(gb: int | None = None) -> str:
    """The offer that leaves this computer room to breathe."""
    gb = gb or memory_gb()
    return OFFERS[2][0] if gb >= 32 else OFFERS[1][0] if gb >= 16 else OFFERS[0][0]


def download_size(name: str) -> int | None:
    """Exact bytes, from Ollama's registry. None when it can't be reached."""
    n, _, tag = name.partition(":")
    try:
        req = urllib.request.Request(REGISTRY.format(name=n, tag=tag or "latest"), headers={"Accept": "application/vnd.docker.distribution.manifest.v2+json"})
        with urllib.request.urlopen(req, timeout=8) as r:
            m = json.load(r)
        return sum(x.get("size", 0) for x in [*(m.get("layers") or []), m.get("config") or {}]) or None
    except (OSError, ValueError, AttributeError):
        return None


class Download:
    """One model download at a time, in the background."""

    def __init__(self):
        self.name, self.done, self.total, self.error, self.state = "", 0, 0, "", ""
        self._stop = threading.Event()

    def public(self) -> dict:
        return {"name": self.name, "done": self.done, "total": self.total, "error": self.error, "state": self.state}

    def begin(self, name: str, finished: Callable[[str], None]) -> None:
        if self.state == "running":
            raise ModelError(f"{self.name} is downloading already.")
        self.__init__()
        self.name, self.state = name, "running"
        threading.Thread(target=self._run, args=(finished,), daemon=True).start()

    def stop(self) -> None:
        self._stop.set()

    def _run(self, finished) -> None:
        parts: dict[str, tuple[int, int]] = {}
        try:
            if not start():
                raise ModelError("Ollama isn't running.")
            with _call("/api/pull", {"model": self.name, "stream": True}, timeout=600) as r:
                for ln in r:
                    if self._stop.is_set():
                        self.state = "stopped"  # Ollama keeps what it has, so starting again resumes
                        return
                    ev = json.loads(ln)
                    if ev.get("error"):
                        raise ModelError(ev["error"])
                    if ev.get("digest") and ev.get("total"):
                        parts[ev["digest"]] = (ev.get("completed") or 0, ev["total"])
                        self.done, self.total = sum(a for a, _ in parts.values()), sum(b for _, b in parts.values())
            self.state = "done"
            finished(self.name)
        except (OSError, ValueError, ModelError) as e:
            self.state, self.error = "error", str(getattr(e, "reason", e)) or "The download stopped."


download = Download()


def status(chosen: str = "") -> dict:
    """What Settings shows."""
    on = running()
    have = models() if on else []
    gb = memory_gb()
    return {"installed": bool(program()) or on, "running": on, "models": have, "chosen": chosen, "ready": bool(chosen) and any(m["name"] == chosen for m in have),
            "memoryGb": gb, "download": download.public(),
            "offers": [{"name": n, "about": about, "suggested": n == suggested(gb), "have": any(m["name"] == n for m in have)} for n, need, about in OFFERS if gb >= need or n == OFFERS[0][0]]}


# --------------------------------------------------------------------------- talking to it
_TEX = ("frac|dfrac|tfrac|times|theta|to|text|tan|tau|triangle|neq|ne|nu|not|nabla|rho|right|rightarrow|Rightarrow|rangle|beta|begin|binom|bar|boxed|bullet|overline|"
        "underline|union|forall|vec|varphi|sqrt|sin|cos|sec|csc|cot|sum|int|lim|ln|log|pi|phi|alpha|gamma|delta|Delta|lambda|mu|sigma|omega|infty|le|leq|ge|geq|lt|gt|left|"
        "cdot|circ|pm|mp|div|approx|angle|cup|cap|in|quad|qquad|end|degree|mathbb|mathrm|displaystyle|ldots|cdots|dots|hat|parallel|perp|sim|cong|prime|partial|implies|limits")


def loads(raw: str) -> dict:
    """JSON from a model: fenced, with words around it, or with LaTeX's backslashes left single."""
    t = re.sub(r"<think>.*?</think>", "", raw, flags=re.S).strip()
    a, b = t.find("{"), t.rfind("}")
    if a < 0 or b < a:
        raise ValueError("no JSON")
    t = t[a: b + 1]
    fixed = re.sub(rf"(?<!\\)\\(?=(?:{_TEX})(?![a-z]))", r"\\\\", t)
    fixed = re.sub(r'(?<!\\)((?:\\\\)*)\\(?![\\"/bfnrtu])', r"\1\\\\", fixed)
    fixed = re.sub(r"(?<!\\)((?:\\\\)*)\\u(?![0-9a-fA-F]{4})", r"\1\\\\u", fixed)
    why = "bad JSON"
    for s in (fixed, t, re.sub(r",\s*([}\]])", r"\1", fixed)):
        try:
            got = json.loads(s, strict=False)
        except json.JSONDecodeError as e:  # the model is told where, so its second try can fix it
            if why == "bad JSON":
                why = f"bad JSON: {e.msg} right after {s[max(0, e.pos - 40): e.pos]!r}"
            continue
        if isinstance(got, dict):
            return got
    raise ValueError(why)


class Model:
    def __init__(self, name: str, *, stopped: Callable[[], bool] = lambda: False, say: Callable[[str], None] = lambda t: None):
        self.name, self.stopped, self.say = name, stopped, say
        self.seconds = 0.0
        self.deadline: float | None = None  # time.monotonic(), which stands still while a Mac sleeps
        self.tokens = 0
        self.can_think = True

    def sees(self) -> bool:
        """Can it read pictures?"""
        try:
            with _call("/api/show", {"model": self.name}) as r:
                return "vision" in (json.load(r).get("capabilities") or [])
        except (OSError, ValueError):
            return False

    def _stream(self, body: dict) -> Iterator[dict]:
        try:
            with _call("/api/chat", body, timeout=300) as r:
                for ln in r:
                    if self.stopped():
                        raise Stopped("Stopped.")
                    if self.deadline and time.monotonic() > self.deadline:
                        raise ModelError("It took too long.")
                    if ln.strip():
                        yield json.loads(ln)
        except urllib.error.HTTPError as e:
            try:
                msg = json.loads(e.read().decode()).get("error", "")
            except (ValueError, OSError):
                msg = ""
            raise ModelError(msg or f"Ollama answered with an error ({e.code}).") from e
        except (OSError, ValueError) as e:
            raise ModelError(f"The local model stopped answering ({getattr(e, 'reason', e)}).") from e

    def chat(self, system: str, user: str, *, schema: dict | None = None, temperature: float = 0, limit: int = 1500, images: list[str] | None = None) -> str:
        msg = {"role": "user", "content": user} | ({"images": images} if images else {})
        body = {"model": self.name, "messages": [{"role": "system", "content": system}, msg], "stream": True, "keep_alive": "15m",
                "options": {"temperature": temperature, "num_ctx": 6144, "num_predict": limit}}
        if schema:
            body["format"] = schema
        if self.can_think:
            body["think"] = False
        out = []
        try:
            for ev in self._stream(body):
                if ev.get("error"):
                    raise ModelError(ev["error"])
                out.append((ev.get("message") or {}).get("content") or "")
                if ev.get("done"):
                    self.tokens += ev.get("eval_count") or 0
                    self.seconds += (ev.get("eval_duration") or 0) / 1e9  # writing time only, as Ollama measures it
        except ModelError as e:
            if self.can_think and "think" in str(e).lower():  # a model without a thinking switch
                self.can_think = False
                return self.chat(system, user, schema=schema, temperature=temperature, limit=limit, images=images)
            raise
        return "".join(out).strip()

    def ask(self, system: str, user: str, schema: dict, **kw) -> dict:
        """JSON that has the schema's required keys. Asks once more when the first try isn't."""
        need = schema.get("required") or []
        err = ""
        for k in range(2):
            raw = self.chat(system, user + (f"\n\nYour last reply couldn't be used ({err}). Reply with only the JSON object." if err else ""),
                            schema=schema, **{**kw, "temperature": kw.get("temperature", 0) + .2 * k})
            try:
                got = loads(raw)
            except ValueError as e:
                err = str(e)
                continue
            if all(x in got for x in need):
                return got
            err = "missing " + ", ".join(x for x in need if x not in got)
        raise ModelError("The local model's answer couldn't be read.")


def connect(name: str, **kw) -> Model | None:
    """The chosen model, started if need be. None when it can't be used."""
    if not name or not start():
        return None
    return Model(name, **kw) if any(m["name"] == name for m in models()) else None
