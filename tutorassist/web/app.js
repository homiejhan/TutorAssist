/* TutorAssist — front end (no build step). */
"use strict";

const TOKEN = document.querySelector('meta[name="tutor-token"]').content;
const S = {
  state: null,            // /api/state
  view: "desk",
  convId: null,           // conversation shown in the thread
  conv: null,             // {conversation, runs:[{run, events}]}
  models: {},             // runId -> view model for live rendering
  streams: {},            // runId -> EventSource
  attachments: [],        // inbox paths queued in the composer
  student: null,          // name selected in Students
  draft: null,            // unsaved student edits
  dirty: false,
  matSel: null,
  focus: null,            // {student, date}: the student/session open on the desk
  docs: null,             // /api/students/{name}/documents for the focused student
  viewer: null,           // {title, pdf, source, mode, full}
  peek: null,             // {runId, prompt, open}: the reply shown over a full-screen document
  layout: { side: true, top: true },  // desk sidebar and header shown (kept in localStorage)
  library: null,
  oq: "",
  maps: { list: null, sel: null, view: null, q: "" },  // the Maps tab
  smap: null,             // /api/students/{name}/maps for the student open in Students
  smapFilter: "all",
  smapOpen: {},           // which units are open, so a repaint leaves them alone
  smapKept: new Set(),    // topics ticked under the current filter: they stay listed until it changes
  smapEdits: 0,           // counts ticks, so an older answer from the server never undoes a newer one
  smapWant: new Map(),    // student → covered ids still to be saved
  smapSaving: false,
};

/* ------------------------------------------------------------------ utils */
const $ = (sel, root = document) => root.querySelector(sel);
const $$ = (sel, root = document) => [...root.querySelectorAll(sel)];

function h(tag, attrs = {}, ...kids) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs || {})) {
    if (v === undefined || v === null || v === false) continue;
    if (k === "class") el.className = v;
    else if (k === "html") el.innerHTML = v;
    else if (k.startsWith("on")) el.addEventListener(k.slice(2), v);
    else if (k === "dataset") Object.assign(el.dataset, v);
    else el.setAttribute(k, v === true ? "" : v);
  }
  for (const kid of kids.flat(Infinity)) {
    if (kid === null || kid === undefined || kid === false) continue;
    el.append(kid instanceof Node ? kid : document.createTextNode(String(kid)));
  }
  return el;
}

/* replaceChildren that skips null/false (h() children already do). */
function fill(el, ...kids) {
  el.replaceChildren(...kids.flat(Infinity).filter((k) => k !== null && k !== undefined && k !== false));
  return el;
}

const ICONS = {
  x: "M6 6l12 12M18 6L6 18",
  more: "M5 12h.01M12 12h.01M19 12h.01",
  download: "M12 4v11M7 10.5l5 5 5-5M5 20h14",
  doc: "M7 3.5h7l4 4v13H7zM14 3.5v4h4",
};
function icon(name) {
  const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
  svg.setAttribute("viewBox", "0 0 24 24");
  svg.setAttribute("aria-hidden", "true");
  const path = document.createElementNS("http://www.w3.org/2000/svg", "path");
  path.setAttribute("d", ICONS[name]);
  if (name === "more") { path.setAttribute("stroke-width", "3"); }
  svg.append(path);
  return svg;
}

/* A small ⋯ menu anchored to its button; closes on outside click or Escape. */
function menuButton(items, label = "More") {
  const wrap = h("span", { style: "position:relative;display:inline-flex" });
  const btn = h("button", { class: "icon-btn", title: label, "aria-label": label, "aria-haspopup": "menu", "aria-expanded": "false" }, icon("more"));
  let menu = null;
  const close = () => { if (!menu) return; menu.remove(); menu = null; btn.setAttribute("aria-expanded", "false"); document.removeEventListener("click", outside, true); };
  const outside = (e) => { if (!wrap.contains(e.target)) close(); };
  btn.addEventListener("click", () => {
    if (menu) return close();
    menu = h("div", { class: "menu", role: "menu", onkeydown: (e) => { if (e.key === "Escape") { close(); btn.focus(); } } },
      items.filter(Boolean).map((it) => h("button", { role: "menuitem", class: it.danger ? "danger" : "", onclick: () => { close(); it.run(); } }, it.label)));
    wrap.append(menu);
    btn.setAttribute("aria-expanded", "true");
    menu.querySelector("button")?.focus();
    setTimeout(() => document.addEventListener("click", outside, true));
  });
  wrap.append(btn);
  return wrap;
}

async function api(method, path, body) {
  const opts = { method, headers: { "x-tutor-token": TOKEN } };
  if (body !== undefined) {
    opts.headers["content-type"] = "application/json";
    opts.body = JSON.stringify(body);
  }
  const r = await fetch(path, opts);
  const data = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(data.detail || `${r.status} ${r.statusText}`);
  return data;
}

async function upload(path, files) {
  const fd = new FormData();
  for (const f of files) fd.append("files", f, f.name);
  const r = await fetch(path, { method: "POST", headers: { "x-tutor-token": TOKEN }, body: fd });
  const data = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(data.detail || `Upload failed (${r.status})`);
  return data;
}

let toastTimer;
function toast(msg, err = false) {
  const t = $("#toast");
  t.textContent = msg;
  t.className = "toast" + (err ? " err" : "");
  t.hidden = false;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => (t.hidden = true), err ? 6000 : 3200);
}

const fail = (e) => toast(e.message || String(e), true);

function md(text, { breaks = true } = {}) {
  text = text || "";
  const html = DOMPurify.sanitize(marked.parse(text, { breaks }));
  const div = h("div", { class: "md", html });
  // Markdown renumbers ordered lists 1, 2, 3…; keep the numbers the author wrote
  // (open questions are referred to by number, e.g. "item 12").
  const numbers = [];
  const walk = (tokens) => {
    for (const t of tokens || []) {
      if (t.type === "list" && t.ordered) numbers.push(t.items.map((it) => parseInt(it.raw, 10)));
      if (t.type === "list") t.items.forEach((it) => walk(it.tokens));
      else if (t.tokens) walk(t.tokens);
    }
  };
  try { walk(marked.lexer(text)); } catch { /* numbering is cosmetic */ }
  div.querySelectorAll('a[href^="/api/lessons/"]').forEach((a) => { a.target = "_blank"; a.rel = "noopener"; a.classList.add("cite", "lesson"); });
  div.querySelectorAll("ol").forEach((ol, i) => {
    const nums = numbers[i] || [];
    [...ol.children].forEach((li, j) => { if (Number.isFinite(nums[j])) li.value = nums[j]; });
  });
  linkifyPaths(div);
  return div;
}

const PATH_RE = /((?:material|inbox|uploads|reference)\/[^\s`'"<>()\[\]]+\.(?:pdf|txt|png|jpe?g|md))/g;
function fileUrl(path) {
  return "/files/" + path.split("/").map(encodeURIComponent).join("/");
}
function linkifyPaths(root) {
  const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
  const nodes = [];
  while (walker.nextNode()) {
    const n = walker.currentNode;
    if (n.parentElement.closest("a, pre")) continue;
    PATH_RE.lastIndex = 0;
    if (PATH_RE.test(n.nodeValue)) nodes.push(n);
  }
  for (const n of nodes) {
    const frag = document.createDocumentFragment();
    let last = 0;
    n.nodeValue.replace(PATH_RE, (m, p, idx) => {
      frag.append(n.nodeValue.slice(last, idx));
      frag.append(h("a", { href: fileUrl(p), onclick: (e) => { e.preventDefault(); p.endsWith(".pdf") ? openDoc(p) : openViewer({ title: p.split("/").pop(), file: p }); } }, p));
      last = idx + m.length;
    });
    frag.append(n.nodeValue.slice(last));
    n.replaceWith(frag);
  }
}

const tz = () => S.state?.config?.timezone || Intl.DateTimeFormat().resolvedOptions().timeZone;
function todayISO() {
  return new Intl.DateTimeFormat("en-CA", { timeZone: tz() }).format(new Date());
}
function parseDate(iso) {
  const [y, m, d] = iso.split("-").map(Number);
  return new Date(y, m - 1, d);
}
function dayName(iso) {
  const t = todayISO();
  const diff = Math.round((parseDate(iso) - parseDate(t)) / 86400000);
  if (diff === 0) return "Today";
  if (diff === 1) return "Tomorrow";
  if (diff === -1) return "Yesterday";
  return parseDate(iso).toLocaleDateString(undefined, { weekday: "long" });
}
function shortDate(iso) {
  return parseDate(iso).toLocaleDateString(undefined, { month: "short", day: "numeric" });
}
function clock(hhmm) {
  if (!hhmm) return { t: "all day", ap: "" };
  let [hh, mm] = hhmm.split(":").map(Number);
  const ap = hh >= 12 ? "pm" : "am";
  hh = hh % 12 || 12;
  return { t: mm ? `${hh}:${String(mm).padStart(2, "0")}` : String(hh), ap };
}
function ago(iso) {
  if (!iso) return "";
  const s = (Date.now() - new Date(iso)) / 1000;
  if (s < 60) return "just now";
  if (s < 3600) return `${Math.floor(s / 60)}m ago`;
  if (s < 86400) return `${Math.floor(s / 3600)}h ago`;
  return new Date(iso).toLocaleDateString(undefined, { month: "short", day: "numeric" });
}
function minutes(m) {
  if (!m && m !== 0) return "";
  const hrs = Math.floor(m / 60), mins = m % 60;
  return hrs ? `${hrs} h${mins ? ` ${mins} min` : ""}` : `${mins} min`;
}
const FIELD_NAMES = { coverNextSession: "cover next", subjects: "subjects", strengths: "strengths", weaknesses: "weaknesses",
  subject: "subject", hw: "homework", status: "status", textbook: "textbook", name: "name" };

function students() {
  return S.state?.roster?.students || [];
}

/* ------------------------------------------------------------------ state + live updates */
async function loadState() {
  S.state = await api("GET", "/api/state");
  renderChrome();
  renderSchedule();
  renderConvs();
  if (S.wasLocal !== undefined && S.wasLocal !== local()) {  // went offline or came back: what can be offered changed
    if (!S.conv) renderThread();
    for (const m of Object.values(S.models || {})) if (m.run.engine === "offline") paintAgent(m);
  }
  S.wasLocal = local();
  if (S.view === "students") refreshStudents();
  if (S.state.setupNeeded && !$("#overlay .setup")) openSetup();
}

let refreshTimer;
function softRefresh() {
  clearTimeout(refreshTimer);
  refreshTimer = setTimeout(() => loadState().catch(() => {}), 250);
}

function connectEvents() {
  const es = new EventSource("/api/events");
  es.onmessage = (m) => {
    const ev = JSON.parse(m.data);
    if (ev.t === "run") {
      softRefresh();
      if (S.view === "maps" && !["queued", "running"].includes(ev.run.status)) loadMaps();
      if (S.focus && !["queued", "running"].includes(ev.run.status)) { loadDocs(); reloadIfChanged(ev.run); }
      if (ev.run.conversationId === S.convId) {
        const known = S.conv?.runs?.some((r) => r.run.id === ev.run.id);
        if (!known) openConversation(S.convId, false);
        else if (!S.streams[ev.run.id] && ["queued", "running"].includes(ev.run.status)) streamRun(ev.run.id);
      }
    } else if (ev.t === "changed") {
      if (ev.what === "roster.json") {
        softRefresh();
      } else if (["schedule.json", "prep", "online"].includes(ev.what)) softRefresh();
      else if (ev.what === "open-questions.md") loadQuestions();
      else if (ev.what === "books.json" && S.view === "library") loadLibrary();
    }
  };
}

/* A file was put back while nothing was running: say so until it's been read. */
function renderNotice() {
  const n = S.state.notice, box = $("#notice");
  let seen = "";
  try { seen = localStorage.getItem("ta.notice") || ""; } catch { /* private window */ }
  box.hidden = !n || n.id === seen;
  if (box.hidden) return;
  fill(box, h("span", {}, n.text), h("button", { class: "link", onclick: () => {
    try { localStorage.setItem("ta.notice", n.id); } catch { /* private window */ }
    box.hidden = true;
  } }, "OK"));
}

function renderChrome() {
  renderNotice();
  const busy = S.state.busy;
  $("#busy").hidden = !busy;
  const pill = $("#offline-pill"), always = S.state.config.engine === "offline";
  pill.hidden = !local();
  pill.textContent = always ? "This computer only" : "Offline";
  pill.title = always ? "Claude is turned off in Settings" : "No connection to Claude. Check-offs, what's next, lessons and the schedule still work.";
}

/* Is this computer doing the work (offline, or set to never use Claude)? */
function local() {
  return S.state?.online === false || S.state?.config?.engine === "offline";
}

/* ------------------------------------------------------------------ views */
function moveNavHl() {
  const hl = $(".nav-hl");
  const b = $(".tabs button.active");
  if (!hl || !b || b.hidden) { if (hl) hl.classList.remove("on"); return; }
  hl.style.left = `${b.offsetLeft + 6}px`;
  hl.style.width = `${b.offsetWidth - 12}px`;
  hl.classList.add("on");
}

function show(view) {
  S.view = view;
  if (view === "questions") $("#tab-questions").hidden = false;
  $$(".tabs button").forEach((b) => b.classList.toggle("active", b.dataset.view === view));
  moveNavHl();
  $$(".view").forEach((v) => v.classList.toggle("active", v.dataset.view === view));
  if (view === "students") renderStudents();
  if (view === "maps") loadMaps();
  if (view === "materials") loadMaterials();
  if (view === "library") loadLibrary();
  if (view === "questions") loadQuestions();
  if (view === "settings") renderSettings();
  history.replaceState(null, "", "#" + view);
}

/* ------------------------------------------------------------------ schedule */
function renderSchedule() {
  const sch = S.state.schedule;
  const note = $("#cal-note");
  note.hidden = true;
  note.className = "cal-note";
  if (sch.error) {
    note.hidden = false;
    note.textContent = `Calendar: ${sch.error}`;
  } else if (!S.state.config.calendar.icsUrl) {
    note.hidden = false;
    note.className = "cal-note warn";
    fill(note, "No calendar yet. ", h("button", { class: "link", onclick: () => show("settings") }, "Connect one"));
  } else if (sch.warning) {
    note.hidden = false;
    note.className = "cal-note warn";
    note.textContent = sch.warning;
  }
  const waiting = { offline: "Today's prep is waiting for internet. An hour before each session, this computer makes its worksheet without Claude.",
    retry: "Today's prep lost its connection. It'll try again soon." }[sch.prepWaiting];
  if (waiting) {
    if (note.hidden) { note.hidden = false; note.className = "cal-note warn"; note.textContent = ""; }
    note.append(note.textContent ? " " : "", waiting);
  }
  const today = todayISO();
  const days = [...sch.days];
  if (!days.some((d) => d.date === today)) days.unshift({ date: today, events: [] });
  const nowHM = new Intl.DateTimeFormat("en-GB", { timeZone: tz(), hour: "2-digit", minute: "2-digit", hour12: false }).format(new Date());
  let nextMarked = false;
  const list = $("#days");
  fill(list, 
    ...days.filter((d) => d.date >= today).map((d) =>
      h("li", { class: "day" },
        h("div", { class: "day-label" }, h("strong", {}, dayName(d.date)), h("span", {}, shortDate(d.date))),
        d.events.length
          ? d.events.map((ev) => {
              const c = clock(ev.time);
              const past = d.date === today && ev.time && endHM(ev) <= nowHM;
              let next = false;
              if (!past && !nextMarked) { next = true; nextMarked = true; }
              const who = ev.student || ev.summary;
              const meta = ev.known ? [minutes(ev.minutes), (ev.subjects || []).join(" + ")].filter(Boolean).join(" · ") : "Not on your roster";
              const selected = S.focus && ev.known && S.focus.student === ev.student && S.focus.date === d.date;
              const open = () => selectStudent(ev.student, d.date);
              return h("div", {
                class: "session" + (past ? " past" : "") + (next ? " next" : "") + (ev.known ? " pick" : "") + (selected ? " selected" : ""),
                role: ev.known ? "button" : undefined, tabindex: ev.known ? "0" : undefined,
                "aria-label": ev.known ? `Open ${ev.student}'s ${dayName(d.date).toLowerCase()} session` : undefined,
                onclick: ev.known ? (e) => { if (!e.target.closest(".x")) open(); } : undefined,
                onkeydown: ev.known ? (e) => { if ((e.key === "Enter" || e.key === " ") && e.target === e.currentTarget) { e.preventDefault(); open(); } } : undefined,
              },
                h("div", { class: "time" }, h("span", { class: "hl" }, c.t, h("span", { class: "ampm" }, c.ap))),
                h("div", {},
                  h("div", { class: "who" }, who),
                  h("div", { class: "meta" + (ev.known ? "" : " unmatched") }, meta)),
                ev.source === "manual"
                  ? h("button", { class: "icon-btn x", title: "Remove this session", "aria-label": `Remove ${who}'s session`, onclick: () => removeManual(ev.id) }, icon("x"))
                  : h("span", {}));
            })
          : h("div", { class: "day-empty" }, "No sessions"))));
  renderSideStudents();
}

function renderSideStudents() {
  const list = [...students()].sort((a, b) => (a.status === "paused") - (b.status === "paused") || a.name.localeCompare(b.name));
  fill($("#side-students"), list.map((st) => h("li", {},
    h("button", { class: (S.focus?.student === st.name ? "on" : "") + (st.status === "paused" ? " paused" : ""),
      "aria-pressed": S.focus?.student === st.name ? "true" : "false",
      onclick: () => (S.focus?.student === st.name ? clearFocus() : selectStudent(st.name)) }, st.name))),
    list.length ? null : h("li", { class: "side-empty" }, "No students yet"));
}

function endHM(ev) {
  const iso = ev.end?.dateTime;
  if (!iso) return "99:99";
  return new Intl.DateTimeFormat("en-GB", { timeZone: tz(), hour: "2-digit", minute: "2-digit", hour12: false }).format(new Date(iso));
}

async function removeManual(id) {
  try {
    const sched = await api("DELETE", `/api/schedule/manual/${encodeURIComponent(id.replace(/^manual:/, ""))}`);
    S.state.schedule = sched;
    renderSchedule();
  } catch (e) { fail(e); }
}

/* ------------------------------------------------------------------ runs */
async function startPrep(date, only = []) {
  const today = todayISO();
  if (!only.length && date === today) {
    const todays = S.state.schedule.days.find((d) => d.date === today);
    if (!todays || !todays.events.length) {
      toast("No sessions today. Pick a student to prep a single session.");
      return;
    }
  }
  try {
    const r = await api("POST", "/api/runs", { kind: "prep", date, students: only });
    show("desk");
    await openConversation(r.conversation.id);
    softRefresh();
  } catch (e) { fail(e); }
}

async function sendChat(text) {
  const body = { kind: "chat", text, attachments: S.attachments };
  if (S.convId) body.conversationId = S.convId;
  if (S.focus) { body.student = S.focus.student; body.date = S.focus.date; }
  // The document on screen, so "make problem 3 easier" means that sheet.
  const open = S.viewer && (S.viewer.pdf || S.viewer.source);
  if (S.focus && open) body.document = open;
  const r = await api("POST", "/api/runs", body);
  S.attachments = [];
  renderAttachments();
  await openConversation(r.conversation.id);
  softRefresh();
  return r;
}

/* ------------------------------------------------------------------ conversations + thread */
function renderConvs() {
  const all = S.state.conversations;
  const convs = S.focus ? all.filter((c) => c.student === S.focus.student) : all;
  $("#convs-title").textContent = S.focus ? `About ${S.focus.student}` : "Conversations";
  const runs = S.state.runs;
  fill($("#convs"), 
    ...convs.map((c) => {
      const last = runs[c.runIds[c.runIds.length - 1]];
      const st = last?.status || "done";
      return h("li", {},
        h("button", { class: c.id === S.convId ? "active" : "", onclick: () => openConversation(c.id) },
          h("span", { class: "ct" }, h("span", { class: "dot " + st }), c.title),
          h("span", { class: "cw" }, ago(c.updatedAt))));
    }),
    convs.length ? null : h("li", { class: "side-empty" }, "Nothing yet"));
  $("#composer-input").placeholder = S.focus ? `Ask about ${S.focus.student}…` : "Ask anything…";
}

async function openConversation(id, scroll = true) {
  const meta = S.state?.conversations?.find((c) => c.id === id);
  if (meta?.student && meta.student !== S.focus?.student && students().some((x) => x.name === meta.student)) {
    S.focus = { student: meta.student, date: null };
    saveFocus();
    loadDocs();
  }
  S.convId = id;
  for (const es of Object.values(S.streams)) es.close();
  S.streams = {};
  S.models = {};
  try {
    S.conv = await api("GET", `/api/conversations/${id}`);
  } catch (e) {
    S.convId = null; S.conv = null; renderThread(); return fail(e);
  }
  renderConvs();
  renderThread();
  for (const { run } of S.conv.runs) {
    if (["queued", "running"].includes(run.status)) streamRun(run.id);
  }
  if (scroll) scrollThread(true);
}

function newConversation(focusInput = true) {
  S.convId = null;
  S.conv = null;
  for (const es of Object.values(S.streams)) es.close();
  S.streams = {};
  renderConvs();
  renderThread();
  if (focusInput) $("#composer-input").focus();
}

function renderThread() {
  const th = $("#thread");
  if (!S.conv && S.focus) {
    const ask = local() ? ["What's next?", "Make homework on today's topics", "Check off today's topics", "Help"]
      : ["Make the eval shorter", "Swap problem 3 for an easier one", "What should we cover next?"];
    fill(th, h("div", { class: "welcome" },
      h("h2", {}, `Ask about ${S.focus.student}`),
      h("p", {}, (() => {
        const w = when(S.focus.date || todayISO());
        return `Changes apply to ${["today", "tomorrow", "yesterday"].includes(w) ? `${w}'s session` : `the session ${w}`}.`;
      })()),
      h("div", { class: "chips" }, ask.map((q) => h("button", { class: "chip", onclick: () => prefill(q) }, q)))));
    return;
  }
  if (!S.conv) {
    const name = S.state?.config?.tutorName;
    const hour = Number(new Intl.DateTimeFormat("en-GB", { timeZone: tz(), hour: "2-digit", hour12: false }).format(new Date()));
    const part = hour < 12 ? "Good morning" : hour < 18 ? "Good afternoon" : "Good evening";
    const today = S.state?.schedule?.days?.find((d) => d.date === todayISO());
    const nowHM = new Intl.DateTimeFormat("en-GB", { timeZone: tz(), hour: "2-digit", minute: "2-digit", hour12: false }).format(new Date());
    const known = today ? today.events.filter((e) => e.known) : [];
    const upcoming = known.filter((e) => !e.time || endHM(e) > nowHM);
    fill(th, h("div", { class: "welcome" },
      h("h1", {}, name ? `${part}, ${name.split(" ")[0]}.` : `${part}.`),
      h("p", {}, !known.length ? "No sessions today."
        : upcoming.length ? `${upcoming.length} session${upcoming.length === 1 ? "" : "s"} still to go today.`
        : "That's all of today's sessions."),
      upcoming.length ? h("div", { class: "chips" }, upcoming.map((e) => {
        const c = clock(e.time);
        return h("button", { class: "chip", onclick: () => selectStudent(e.student, todayISO()) },
          h("span", { class: "ct" }, `${c.t} ${c.ap}`), e.student);
      })) : null));
    return;
  }
  fill(th, ...S.conv.runs.flatMap(({ run, events }) => {
    const model = buildModel(run, events);
    S.models[run.id] = model;
    return [userMsg(run), (model.el = h("div", { class: "msg agent", id: "run-" + run.id }))];
  }));
  for (const { run } of S.conv.runs) paintAgent(S.models[run.id]);
}

function userMsg(run) {
  let text = run.prompt.replace(/\n\nAttached files \(read them\):[\s\S]*$/, "");
  return h("div", { class: "msg user" },
    h("div", { class: "bubble" }, text,
      run.attachments?.length ? h("div", { class: "att" }, `${run.attachments.length} attachment${run.attachments.length > 1 ? "s" : ""}: ${run.attachments.map((a) => a.split("/").pop()).join(", ")}`) : null));
}

function buildModel(run, events) {
  const m = { run, texts: [], buffer: "", tools: [], todos: null, files: run.files || [], roster: run.rosterChanges || [],
    result: null, errors: [], notices: [], status: "", lastSeq: -1, el: null };
  for (const ev of events) applyEvent(m, ev);
  return m;
}

function applyEvent(m, ev) {
  if (ev.seq !== undefined) {
    if (ev.seq <= m.lastSeq) return;
    m.lastSeq = ev.seq;
  }
  switch (ev.t) {
    case "status": m.status = ev.text; break;
    case "init": m.status = "Reading CLAUDE.md and the roster…"; break;
    case "delta": m.buffer += ev.text; break;
    case "text":
      if (!ev.sub) { m.texts.push(ev.text); m.buffer = ""; }
      break;
    case "tool": m.tools.push({ ...ev, ok: null }); m.status = ""; break;
    case "tool_result": {
      const t = m.tools.find((x) => x.id === ev.id);
      if (t) t.ok = ev.ok;
      break;
    }
    case "todos": m.todos = ev.items; break;
    case "build": {
      const first = (ev.text || "").split("\n")[0];
      m.tools.push({ id: "build-" + (ev.seq ?? m.tools.length), summary: first.replace(/^Built /, "Built PDF: "), ok: !!ev.ok });
      if (!ev.ok && ev.final) m.errors.push(ev.text);
      break;
    }
    case "files": m.files = ev.files; m.extra = ev.extra || []; break;
    case "roster": m.roster = ev.changes; break;
    case "result": m.result = ev; break;
    case "error": m.errors.push(ev.text); break;
    case "guard": // a damaged roster.json / books.json / map: caught, fixed, or put back
      if (ev.state === "restored") m.notices.push(ev.text);
      else m.tools.push({ id: "guard-" + (ev.seq ?? m.tools.length), summary: ev.text, ok: ev.state === "fixed" });
      break;
    case "done": m.run = { ...m.run, status: ev.status }; break;
  }
}

function paintAgent(m) {
  if (!m.el) return;
  const run = m.run;
  const running = ["queued", "running"].includes(run.status);
  const stateText = { queued: "Waiting for the previous run", running: "Working", done: "Done", error: "Didn't finish", stopped: "Stopped" }[run.status] || run.status;
  const named = {
    prep: { running: "Prepping", done: "Prep done" },
    feedback: { running: "Logging feedback", done: "Feedback logged" },
  }[run.kind] || {};
  const here = run.engine === "offline";
  const asking = here && !running && isLastRun(run) && run.choices?.length;
  const label = here && run.status === "done" ? (asking ? "One question" : run.needsClaude && !run.canUndo && !run.undone && run.kind === "chat" ? "Needs Claude" : "Done on this computer")
    : named[run.status] || (run.kind === "prep" && !running ? `Prep: ${stateText.toLowerCase()}` : stateText);
  const head = h("div", { class: "agent-head" },
    h("span", { class: "state " + run.status }, running ? h("span", { class: "pulse" }) : null, label),
    running
      ? h("button", { class: "link danger", onclick: () => api("POST", `/api/runs/${run.id}/cancel`).catch(fail) }, "Stop")
      : h("span", { class: "cost" }, here ? "" : duration(run)));

  // Narration (all text blocks but the last) and tools form the activity log.
  const finalText = agentText(m);
  const steps = [];
  m.tools.forEach((t) => steps.push(t));
  let activity = null;
  if (steps.length || (running && m.status)) {
    const items = steps.map((t) => h("li", { class: (t.ok === false ? "fail" : "") + (t.sub ? " sub" : "") },
      h("span", { class: "mark" }, t.ok === null ? "·" : t.ok ? "✓" : "✗"), h("span", {}, t.summary)));
    activity = h("details", { class: "activity", open: running ? true : undefined },
      h("summary", {}, running ? `${steps.length} step${steps.length === 1 ? "" : "s"} so far` : `${steps.length} step${steps.length === 1 ? "" : "s"}`),
      h("ol", {}, items),
      running && m.status ? h("div", { class: "now" }, m.status) : null);
    if (running) requestAnimationFrame(() => { const ol = activity.querySelector("ol"); if (ol) ol.scrollTop = ol.scrollHeight; });
  }
  const todos = m.todos && m.todos.length
    ? h("ul", { class: "todos" }, m.todos.map((t) => h("li", { class: t.status },
        h("span", { class: "box" }, t.status === "completed" ? "☑" : "☐"), t.text)))
    : null;
  const body = finalText ? md(asking ? finalText.split("\n\n1. ")[0] : finalText) : null; // the choices are buttons below
  if (body && running && !m.result) body.classList.add("streaming");

  const pdfs = (m.files || []).filter((f) => f.endsWith(".pdf"));
  const extra = m.extra || m.run.extraFiles || [];
  const files = (pdfs.length || extra.length) ? h("div", { class: "files" },
    pdfs.map((f) => fileChip(f)),
    extra.length ? h("span", { class: "muted small" }, "Other files: ",
      extra.map((f, i) => [i ? ", " : "", h("a", { href: fileUrl(f), onclick: (e) => { e.preventDefault(); openViewer({ title: f.split("/").pop(), file: f }); } }, f.split("/").pop())])) : null) : null;
  const roster = m.roster?.length ? h("div", { class: "roster-note" }, h("strong", {}, "Updated "),
    m.roster.map((c) => `${c.name} (${c.change === "updated" ? c.fields.map((f) => FIELD_NAMES[f] || f).join(", ") : c.change})`).join("; ")) : null;
  const errs = problems(m);
  fill(m.el, head, todos, activity, body, files, here ? null : roster, errs, here && !running ? offlineActions(run) : null);
  if (S.peek?.runId === run.id) paintPeek();
}

/* Errors under a reply. A file that was put back is said even when the run was stopped. */
function problems(m) {
  const lines = [...m.notices, ...(m.run.status === "stopped" ? [] : m.errors)];
  return lines.length ? h("div", { class: "msg-error" }, lines.join("\n")) : null;
}

/* Under a reply this computer gave: answers to pick, Undo, and sending the rest to Claude. */
function offlineActions(run) {
  const several = run.choices?.length > 1 && run.summary.includes("“all”");
  const numbers = several && /^\d+$/.test(run.choices[0]); // problem numbers to mark right
  const picks = isLastRun(run) && run.choices?.length ? h("div", { class: "chips picks" },
    run.choices.map((c, i) => h("button", { class: "chip", onclick: () => sendText(c) }, several && !numbers ? h("span", { class: "ct" }, i + 1) : null, /^\d+$/.test(c) ? `Number ${c}` : c)),
    several ? h("button", { class: "chip", onclick: () => sendText("All of them") }, "All of them") : null,
    several ? h("span", { class: "muted hint" }, `or type “${numbers ? run.choices.slice(0, 2).join(" and ") : "1 and 3"}”`) : null) : null;
  const act = async (path, then) => { try { await then(await api("POST", `/api/runs/${run.id}/${path}`)); } catch (e) { fail(e); } };
  const btns = [
    run.canUndo ? h("button", { class: "link", onclick: () => act("undo", async (r) => {
      toast(r.text); await openConversation(run.conversationId, false); softRefresh(); if (S.focus) loadDocs(); }) }, "Undo") : null,
    run.undone ? h("span", { class: "muted" }, "Undone") : null,
    run.needsClaude ? (local() ? h("span", { class: "muted" }, S.state.config.engine === "offline" ? "Claude is off in Settings" : "Send it to Claude once you're online")
      : h("button", { class: "link", onclick: () => act("claude", async (r) => { await openConversation(r.conversation.id); softRefresh(); }) }, "Send to Claude")) : null,
  ].filter(Boolean);
  return picks || btns.length ? h("div", { class: "offline-acts" }, picks, btns.length ? h("div", { class: "acts" }, btns) : null) : null;
}

function isLastRun(run) {
  return S.conv?.runs?.[S.conv.runs.length - 1]?.run.id === run.id;
}

/* Send a short answer as if it were typed. */
async function sendText(text) {
  try { await sendChat(text); } catch (e) { fail(e); }
}

/* The reply so far: the final answer once there is one, else the latest text. */
function agentText(m) {
  const running = ["queued", "running"].includes(m.run.status);
  const last = m.texts[m.texts.length - 1];
  return m.result?.text || (running ? m.buffer || last : last) || "";
}

function duration(run) {
  if (!run.startedAt || !run.endedAt) return "";
  const s = (new Date(run.endedAt) - new Date(run.startedAt)) / 1000;
  return s < 90 ? `${Math.round(s)} s` : `${Math.round(s / 60)} min`;
}

function docInfo(path) {
  const name = path.split("/").pop();
  const m = name.match(/^(.+)_(\d{4}-\d{2}-\d{2})_(Guided|Eval|Eval_Answers|Homework|Homework_Answers)\.pdf$/);
  if (!m) return null;
  return { student: m[1], date: m[2], type: m[3], source: `.work/sources/${m[2]}/${m[1]}_${m[3]}.txt` };
}

const TYPE_LABEL = { Guided: "Guided worksheet", Eval: "Eval", Eval_Answers: "Eval answers", Homework: "Homework", Homework_Answers: "Homework answers" };

function fileChip(path) {
  const d = docInfo(path);
  const label = d ? [h("strong", {}, d.student), " ", TYPE_LABEL[d.type]] : path.split("/").pop();
  return h("a", { class: "file-chip", href: fileUrl(path), title: path, onclick: (e) => {
    e.preventDefault();
    openDoc(path);
  } }, h("span", { class: "kind" }, "PDF"), label);
}

/* Open a session PDF in the viewer, with its Worksheet Studio source when there is one. */
async function openDoc(path) {
  const d = docInfo(path);
  let source = null;
  if (d) {
    // one Eval / Homework source makes both the student copy and the answers
    const tries = [d.source];
    if (d.type.endsWith("_Answers")) tries.push(d.source.replace(/_Answers\.txt$/, ".txt"));
    for (const t of tries) {
      const r = await fetch(fileUrl(t), { method: "HEAD" }).catch(() => null);
      if (r && r.ok) { source = t; break; }
    }
  }
  openViewer({ title: d ? `${d.student}: ${TYPE_LABEL[d.type]} (${shortDate(d.date)})` : path.split("/").pop(), pdf: path, source });
}

function streamRun(runId) {
  if (S.streams[runId]) return;
  const m = S.models[runId];
  const es = new EventSource(`/api/runs/${runId}/stream?after=${m ? m.lastSeq : -1}`);
  S.streams[runId] = es;
  let pending = false;
  es.onmessage = (msg) => {
    const ev = JSON.parse(msg.data);
    const model = S.models[runId];
    if (!model) return;
    const nearBottom = isNearBottom();
    applyEvent(model, ev);
    if (!pending) {
      pending = true;
      requestAnimationFrame(() => {
        pending = false;
        paintAgent(model);
        if (nearBottom) scrollThread(true);
      });
    }
    if (ev.t === "done") {
      es.close();
      delete S.streams[runId];
      api("GET", `/api/runs/${runId}`).then((r) => {
        model.run = r.run;
        model.files = r.run.files;
        model.roster = r.run.rosterChanges;
        paintAgent(model);
        if (r.run.engine === "offline") scrollThread(true); // it answers at once: show all of it
        reloadIfChanged(r.run);
      }).catch(() => {});
      softRefresh();
    }
  };
  es.onerror = () => {
    // The browser reconnects automatically; on reconnect resume after the last event we saw.
    es.close();
    delete S.streams[runId];
    setTimeout(() => { if (S.models[runId] && ["queued", "running"].includes(S.models[runId].run.status)) streamRun(runId); }, 2000);
  };
}

function isNearBottom() {
  const th = $("#thread");
  return th.scrollHeight - th.scrollTop - th.clientHeight < 120;
}
function scrollThread(force) {
  const th = $("#thread");
  if (force || isNearBottom()) th.scrollTop = th.scrollHeight;
}


/* ------------------------------------------------------------------ selected student (desk) */
function when(date) {
  if (!date) return "";
  const n = dayName(date);
  if (["Today", "Tomorrow", "Yesterday"].includes(n)) return n.toLowerCase();
  return "on " + parseDate(date).toLocaleDateString(undefined, { weekday: "short", month: "short", day: "numeric" });
}
function chipLabel(date) {
  const n = dayName(date);
  return ["Today", "Tomorrow", "Yesterday"].includes(n) ? n : shortDate(date);
}

function saveFocus() {
  try { localStorage.setItem("ta.focus", JSON.stringify(S.focus)); } catch { /* private mode etc. */ }
}
function restoreFocus() {
  try {
    const f = JSON.parse(localStorage.getItem("ta.focus") || "null");
    if (f && students().some((x) => x.name === f.student)) return f;
  } catch { /* ignore */ }
  return null;
}

/* Put a suggestion in the composer for the tutor to send (or edit first). */
function prefill(text) {
  const ta = $("#composer-input");
  ta.value = text;
  ta.dispatchEvent(new Event("input"));
  ta.focus();
}

let focusEntered = null;  // the student whose panel already played its entrance
function selectStudent(name, date = null) {
  if (S.focus?.student !== name) { S.viewer = null; S.docs = null; paintViewer(); }
  S.focus = { student: name, date };
  saveFocus();
  if (S.view !== "desk") show("desk");
  renderSchedule();
  paintFocus();
  const conv = S.state.conversations.find((c) => c.student === name);
  if (conv) { if (conv.id !== S.convId) openConversation(conv.id); else { renderConvs(); } }
  else newConversation(false);
  loadDocs();
}

function clearFocus() {
  S.focus = null; S.docs = null; S.viewer = null; focusEntered = null;
  saveFocus();
  paintFocus(); paintViewer(); renderSchedule(); renderConvs();
  if (!S.conv) renderThread();
}

async function loadDocs() {
  if (!S.focus) return;
  const name = S.focus.student;
  let d;
  try { d = await api("GET", `/api/students/${encodeURIComponent(name)}/documents`); } catch { return; }
  if (S.focus?.student !== name) return;
  S.docs = d;
  if (!S.focus.date) {
    // Today's session if there is one, else the next one coming up, else the latest with documents.
    const t = todayISO(), ss = d.sessions;
    const pick = ss.find((x) => x.date === t) || [...ss].reverse().find((x) => x.date > t) || ss.find((x) => x.date < t);
    S.focus.date = pick?.date || t;
    saveFocus();
    renderSchedule(); renderConvs();
    if (!S.conv) renderThread();
  }
  paintFocus();
}

function emptySession(date) {
  return { date, session: null, other: [],
    docs: Object.entries(TYPE_LABEL).map(([type, label]) => ({ type, label, pdf: null, source: null })) };
}

function paintFocus() {
  const box = $("#focus");
  if (!S.focus) { box.hidden = true; return; }
  box.hidden = false;
  const st = students().find((x) => x.name === S.focus.student) || { name: S.focus.student };
  const sessions = S.docs?.student === S.focus.student ? [...S.docs.sessions] : [];
  if (S.focus.date && !sessions.some((x) => x.date === S.focus.date)) {
    sessions.push(emptySession(S.focus.date));
    sessions.sort((a, b) => b.date.localeCompare(a.date));
  }
  const cur = sessions.find((x) => x.date === S.focus.date) || emptySession(S.focus.date || todayISO());
  const date = cur.date;

  $("#focus-name").textContent = st.name;
  const bits = [cur.session?.subjects?.length ? cur.session.subjects.join(" + ") : subjectLabel(st)];
  if (cur.session?.time) {
    const c = clock(cur.session.time);
    bits.push(`${when(date)} at ${c.t} ${c.ap}` + (cur.session.minutes ? `, ${minutes(cur.session.minutes)}` : ""));
  }
  $("#focus-meta").textContent = bits.filter(Boolean).join(" — ");

  const hasPrep = cur.docs.some((x) => ["Guided", "Eval", "Eval_Answers"].includes(x.type) && x.pdf);
  const prep = async () => {
    if (hasPrep && !confirm(`Redo prep for ${st.name} ${when(date)}? The new documents replace the current ones.`)) return;
    startPrep(date, [st.name]);
  };
  const upcoming = date >= todayISO();
  fill($("#focus-actions"),
    !hasPrep && upcoming ? h("button", { class: "btn small primary", onclick: prep }, "Prep") : null,
    menuButton([
      hasPrep || !upcoming ? { label: hasPrep ? "Redo prep" : "Prep this session", run: prep } : null,
      { label: "Edit student", run: () => { show("students"); pickRosterStudent(st.name); } },
    ]),
    h("button", { class: "icon-btn", onclick: clearFocus, title: "Close", "aria-label": "Close student" }, icon("x")));

  fill($("#focus-dates"), sessions.slice(0, 12).map((x) => {
    const n = x.docs.filter((d) => d.pdf).length;
    return h("button", { class: "date-chip", role: "tab", "aria-selected": x.date === date ? "true" : "false",
      onclick: () => { S.focus.date = x.date; saveFocus(); paintFocus(); renderSchedule(); renderConvs(); if (!S.conv) renderThread(); } },
      chipLabel(x.date), n ? h("span", { class: "n" }, n) : null);
  }));

  // The entrance plays once per student you open, not on every repaint. The class stays
  // on briefly so the tiles that arrive with the first document load fan in too.
  if (focusEntered !== st.name) {
    focusEntered = st.name;
    box.classList.add("enter");
    clearTimeout(paintFocus.t);
    paintFocus.t = setTimeout(() => box.classList.remove("enter"), 1000);
  }
  fill($("#doc-tiles"), cur.docs.map((d, i) => {
    const title = `${st.name}: ${d.label} (${shortDate(date)})`;
    if (d.pdf) {
      return h("div", { class: "tile-wrap", style: `--i:${i}` },
        h("button", { class: "tile made" + (S.viewer?.pdf === d.pdf ? " on" : ""), title: `Open ${d.label}`,
          onclick: () => { openViewer({ title, pdf: d.pdf, source: d.source }); } },
          h("span", { class: "glyph" }, icon("doc")), h("span", { class: "tt" }, d.label)),
        h("a", { class: "icon-btn tile-dl", href: fileUrl(d.pdf) + "?download=1", download: d.pdf.split("/").pop(),
          title: `Download ${d.label}`, "aria-label": `Download ${d.label}` }, icon("download")));
    }
    const isHw = d.type.startsWith("Homework");
    let hint;
    if (d.source) hint = "Text only. Open to build";
    else if (!isHw && date < todayISO()) hint = "Not made";
    else if (!isHw) hint = "Not prepped yet";
    else if (st.hw) hint = "After feedback";
    else hint = "No homework";
    const open = d.source ? () => openViewer({ title, pdf: null, source: d.source, mode: "source" }) : undefined;
    return h("div", { class: "tile-wrap", style: `--i:${i}` }, h(open ? "button" : "div", { class: "tile missing" + (open ? " can" : ""), onclick: open, title: `${d.label}: ${hint}` },
      h("span", { class: "glyph" }, icon("doc")), h("span", { class: "tt" }, d.label), h("span", { class: "ts" }, hint)));
  }));

  fill($("#doc-other"), cur.other.length ? [
    h("span", {}, "Other files:"),
    cur.other.map((o) => h("button", { class: "link", onclick: () => openViewer({ title: o.name, file: o.path }) }, o.name))] : null);
}

/* ------------------------------------------------------------------ document viewer */
function openViewer(v) {
  if (!leaveEditor()) return;
  S.viewer = { ...v, mode: v.mode || (v.pdf ? "pdf" : "file"), full: !!S.viewer?.full };
  paintViewer();
  paintFocus();
}

/* Full screen moves the same viewer element on top of everything (CSS only), so the
   PDF isn't reloaded and keeps its scroll position. */
function setFull(on) {
  if (!S.viewer) return;
  S.viewer.full = on;
  paintViewerChrome();
  if (on) {
    paintPeek();
    setTimeout(() => $("#fs-input").focus(), 60);
  } else {
    $("#viewer-expand").focus({ preventScroll: true });
  }
}

/* After a run, show the new version of the open document if the run rewrote it. */
function reloadIfChanged(run) {
  const v = S.viewer;
  if (!v || !run || v.reloadedFor === run.id) return;
  const files = run.files || [];
  if (!(v.pdf && files.includes(v.pdf)) && !(v.source && files.includes(v.source))) return;
  v.reloadedFor = run.id;
  v.changedBy = run.id;
  v.bust = Date.now();
  const frame = $("#viewer-body iframe");
  if (v.mode === "source") {
    if (v.draft === undefined || v.draft === v.saved) { v.draft = undefined; v.saved = undefined; paintViewer(); }
  } else if (frame) {
    frame.src = fileUrl(v.pdf) + `?v=${v.bust}`;
  }
  paintPeek();
}
function closeViewer() {
  if (!leaveEditor()) return;
  S.viewer = null;
  paintViewer();
  paintFocus();
}
/* The source editor holds unsaved text in S.viewer.draft; ask before throwing it away. */
function leaveEditor() {
  const v = S.viewer;
  if (!v || v.draft === undefined || v.draft === v.saved) return true;
  return confirm("Discard your unsaved changes to this worksheet's text?");
}
const isSource = (path) => /^\.work\/sources\/\d{4}-\d{2}-\d{2}\/[^/]+\.txt$/.test(path || "");

function sourceEditor(v) {
  const status = h("span", { class: "src-status" }, "Rebuilding doesn't use Claude.");
  const ta = h("textarea", { class: "src-text", spellcheck: "false", disabled: true }, "");
  const save = h("button", { class: "btn small primary", disabled: true }, "Save & rebuild PDF");
  const revert = h("button", { class: "btn small", disabled: true }, "Undo changes");
  const sync = () => {
    const dirty = v.draft !== v.saved;
    save.disabled = !dirty && !!v.pdf;
    revert.disabled = !dirty;
    if (!v.pdf && !dirty) save.textContent = "Build PDF";
    else save.textContent = "Save & rebuild PDF";
  };
  ta.addEventListener("input", () => { v.draft = ta.value; sync(); });
  revert.addEventListener("click", () => { v.draft = v.saved; ta.value = v.saved; sync(); });
  save.addEventListener("click", async () => {
    save.disabled = true;
    status.className = "src-status";
    status.textContent = "Building…";
    try {
      const r = await api("PUT", "/api/sources", { path: v.source, text: v.draft });
      v.saved = v.draft;
      status.className = "src-status " + (r.ok ? "ok" : "bad");
      status.textContent = r.message.replace(/\nFix the \.txt and save it again.*$/m, "");
      v.bust = Date.now();
      if (r.outputs?.length && !v.pdf) v.pdf = r.outputs[0].pdf;
      if (S.focus) loadDocs();
    } catch (e) {
      status.className = "src-status bad";
      status.textContent = e.message;
    }
    sync();
  });
  const load = v.draft !== undefined ? Promise.resolve(v.draft)
    : fetch(fileUrl(v.source)).then((r) => (r.ok ? r.text() : Promise.reject(new Error(r.statusText))))
        .then((t) => { v.saved = t; v.draft = t; return t; });
  load.then((t) => { ta.value = t; ta.disabled = false; sync(); })
    .catch((e) => { status.textContent = `Couldn't load the text (${e.message}).`; });
  return h("div", { class: "src-editor" }, ta, h("div", { class: "src-bar" }, save, revert, status));
}
function paintViewerChrome() {
  const v = S.viewer;
  const full = !!v?.full;
  const box = $("#viewer");
  box.classList.toggle("full", full);
  box.classList.toggle("src", !!v && v.mode === "source");
  document.body.classList.toggle("doc-full", full);
  $("#viewer-expand").hidden = full;
  $("#viewer-exit").hidden = !full;
  $("#viewer-close").hidden = full;
  if (!full) $("#fs-reply").hidden = true;
}

function paintViewer() {
  const box = $("#viewer");
  const v = S.viewer;
  if (!v) { box.hidden = true; fill($("#viewer-body")); paintViewerChrome(); return; }
  box.hidden = false;
  paintViewerChrome();
  $("#viewer-title").textContent = v.title;
  fill($("#viewer-seg"), v.pdf && v.source
    ? [["pdf", "PDF"], ["source", isSource(v.source) ? "Edit text" : "Text"]].map(([k, label]) => h("button", { "aria-pressed": v.mode === k ? "true" : "false",
        onclick: () => { v.mode = k; paintViewer(); } }, label))
    : null);
  const path = v.mode === "source" ? v.source : (v.pdf || v.file);
  const dl = $("#viewer-download");
  dl.href = fileUrl(path) + "?download=1";
  dl.setAttribute("download", path.split("/").pop());
  const body = $("#viewer-body");
  if (v.mode === "source" && isSource(v.source)) {
    fill(body, sourceEditor(v));
  } else if (path.toLowerCase().endsWith(".pdf")) {
    fill(body, h("iframe", { src: fileUrl(path) + (v.bust ? `?v=${v.bust}` : ""), title: v.title }));
  } else if (/\.(png|jpe?g|gif|webp|heic)$/i.test(path)) {
    fill(body, h("div", { style: "flex:1;overflow:auto;padding:12px" }, h("img", { src: fileUrl(path), alt: v.title, style: "max-width:100%" })));
  } else {
    const pre = h("pre", {}, "Loading…");
    fill(body, pre);
    fetch(fileUrl(path)).then((r) => (r.ok ? r.text() : Promise.reject(new Error(r.statusText))))
      .then((t) => { pre.textContent = t; }).catch((e) => { pre.textContent = `Couldn't load this file (${e.message}).`; });
  }
}

/* ------------------------------------------------------------------ full-screen prompt + reply */
function paintPeek() {
  const box = $("#fs-reply");
  const p = S.peek;
  const m = p && S.models[p.runId];
  if (!p || !p.open || !S.viewer?.full) { box.hidden = true; return; }
  box.hidden = false;
  const run = m?.run || { id: p.runId, status: "queued" };
  const running = ["queued", "running"].includes(run.status);
  const label = { queued: "Waiting", running: "Working", done: "Done", error: "Didn't finish", stopped: "Stopped" }[run.status] || run.status;
  const text = m ? agentText(m) : "";
  const step = m?.status || (m?.tools?.length ? m.tools[m.tools.length - 1].summary : "") || "Reading your message…";
  const reply = text ? md(text) : null;
  if (reply && running && !m.result) reply.classList.add("streaming");
  const bodyEl = box.querySelector(".fs-reply-body");
  const stick = !bodyEl || bodyEl.scrollHeight - bodyEl.scrollTop - bodyEl.clientHeight < 40;
  const body = h("div", { class: "fs-reply-body" },
    h("p", { class: "fs-q", title: p.prompt }, p.prompt),
    reply || (running ? h("p", { class: "fs-wait" }, step) : null),
    S.viewer?.changedBy === run.id ? h("p", { class: "fs-note" }, "Updated the sheet you're looking at.") : null,
    m ? problems(m) : null);
  fill(box,
    h("div", { class: "fs-reply-head" },
      h("span", { class: "state " + run.status }, running ? h("span", { class: "pulse" }) : null, label),
      running ? h("button", { class: "link danger", onclick: () => api("POST", `/api/runs/${run.id}/cancel`).catch(fail) }, "Stop") : null,
      h("button", { class: "icon-btn", title: "Hide reply", "aria-label": "Hide reply", onclick: () => { p.open = false; paintPeek(); } }, icon("x"))),
    body);
  if (stick) body.scrollTop = body.scrollHeight;
}

function wireFullScreen() {
  const ta = $("#fs-input");
  const send = $("#fs-send");
  const grow = () => {
    ta.style.height = "auto"; ta.style.height = Math.min(ta.scrollHeight, 120) + "px";
    send.disabled = !ta.value.trim();
  };
  ta.addEventListener("input", grow);
  ta.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && !e.shiftKey && !e.isComposing) { e.preventDefault(); $("#fs-ask").requestSubmit(); }
  });
  $("#fs-ask").addEventListener("submit", async (e) => {
    e.preventDefault();
    const text = ta.value.trim();
    if (!text) return;
    send.disabled = true;
    try {
      const r = await sendChat(text);
      ta.value = "";
      S.peek = { runId: r.run.id, prompt: text, open: true };
      paintPeek();
    } catch (err) { fail(err); } finally { grow(); }
  });
  $("#viewer-expand").addEventListener("click", () => setFull(true));
  $("#viewer-exit").addEventListener("click", () => setFull(false));
}

/* ------------------------------------------------------------------ layout: hide the header or the desk sidebar */
function loadLayout() {
  try { Object.assign(S.layout, JSON.parse(localStorage.getItem("ta.layout") || "{}")); } catch { /* defaults */ }
}
function setLayout(part, on) {
  S.layout[part] = on;
  try { localStorage.setItem("ta.layout", JSON.stringify(S.layout)); } catch { /* not kept */ }
  applyLayout();
  // Hand focus to whatever brings it back, so the keyboard isn't left on a hidden button.
  const next = { side: on ? "#btn-side" : "#pull-side", top: on ? "#btn-top" : "#pull-top" }[part];
  setTimeout(() => $(next)?.focus({ preventScroll: true }), on ? 340 : 0);
}
function applyLayout() {
  const { side, top } = S.layout;
  document.body.classList.toggle("side-off", !side);
  document.body.classList.toggle("top-off", !top);
  $("#pull-side").hidden = side;
  $("#pull-top").hidden = top;
  if (top) setTimeout(moveNavHl, 340);
}

/* ------------------------------------------------------------------ composer */
function renderAttachments() {
  fill($("#attachments"), ...S.attachments.map((p, i) =>
    h("span", { class: "att-chip" }, p.split("/").pop(),
      h("button", { type: "button", "aria-label": "Remove", onclick: () => { S.attachments.splice(i, 1); renderAttachments(); } }, "×"))));
  const ta = $("#composer-input");
  $("#composer-send").disabled = !ta.value.trim() && !S.attachments.length;
}

function wireComposer() {
  const ta = $("#composer-input");
  const grow = () => {
    ta.style.height = "auto"; ta.style.height = Math.min(ta.scrollHeight, 200) + "px";
    $("#composer-send").disabled = !ta.value.trim() && !S.attachments.length;
  };
  ta.addEventListener("input", grow);
  ta.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && !e.shiftKey && !e.isComposing) { e.preventDefault(); $("#composer").requestSubmit(); }
  });
  $("#composer").addEventListener("submit", async (e) => {
    e.preventDefault();
    const text = ta.value.trim();
    if (!text && !S.attachments.length) return;
    $("#composer-send").disabled = true;
    try {
      await sendChat(text);
      ta.value = "";
    } catch (err) { fail(err); } finally { grow(); }
  });
  $("#attach-input").addEventListener("change", async (e) => {
    const files = [...e.target.files];
    e.target.value = "";
    if (!files.length) return;
    try {
      const r = await upload("/api/inbox", files);
      S.attachments.push(...r.paths);
      renderAttachments();
    } catch (err) { fail(err); }
  });
}

/* ------------------------------------------------------------------ dialogs */
function openDialog(content, cls = "") {
  const ov = $("#overlay");
  const dlg = h("div", { class: "dialog " + cls, role: "dialog", "aria-modal": "true" }, content);
  fill(ov, dlg);
  ov.hidden = false;
  const first = dlg.querySelector("input, select, textarea, button");
  if (first) setTimeout(() => first.focus(), 30);
  return dlg;
}
function closeDialog() {
  $("#overlay").hidden = true;
  fill($("#overlay"), );
}

function studentSelect(selected, { activeOnly = true, allowEmpty = false } = {}) {
  const list = students().filter((s) => !activeOnly || s.status !== "paused" || s.name === selected);
  return h("select", {},
    allowEmpty ? h("option", { value: "" }, "Choose…") : null,
    list.map((s) => h("option", { value: s.name, selected: s.name === selected ? true : undefined }, s.name)));
}

function dropzone(onFiles, label, accept = "image/*,application/pdf") {
  const input = h("input", { type: "file", multiple: true, accept, hidden: true });
  const dz = h("div", { class: "dropzone", tabindex: "0", role: "button" }, label);
  dz.addEventListener("click", () => input.click());
  dz.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); input.click(); } });
  dz.addEventListener("dragover", (e) => { e.preventDefault(); dz.classList.add("over"); });
  dz.addEventListener("dragleave", () => dz.classList.remove("over"));
  dz.addEventListener("drop", (e) => { e.preventDefault(); dz.classList.remove("over"); onFiles([...e.dataTransfer.files]); });
  input.addEventListener("change", () => { onFiles([...input.files]); input.value = ""; });
  return h("div", {}, dz, input);
}

function openFeedback(student, date) {
  if (!students().length) { toast("Add a student first (Students tab)."); return; }
  const sel = studentSelect(student, { allowEmpty: !student });
  const dateIn = h("input", { type: "date", value: date || todayISO() });
  const answers = h("textarea", { class: "plain", rows: 6, placeholder: "1. x = 4\n2. B\n3. (skipped)\n…" });
  const notes = h("textarea", { class: "plain", rows: 3, placeholder: "What clicked, what didn't…" });
  // Or tap the ones they missed: the quickest way when the paper is in front of you.
  const tapBox = h("div", { class: "taps" });
  const paintTaps = async () => {
    let n = 0;
    try { n = sel.value ? (await api("GET", `/api/students/${encodeURIComponent(sel.value)}/eval?date=${dateIn.value}`)).questions : 0; } catch { /* no eval that day */ }
    if (!n) { fill(tapBox); return; }
    const off = new Set();
    const chips = Array.from({ length: n }, (_, i) => h("button", { type: "button", class: "chip tap", "aria-pressed": "false", onclick: (e) => {
      const on = !off.has(i + 1);
      off[on ? "add" : "delete"](i + 1);
      e.currentTarget.setAttribute("aria-pressed", on);
      all.setAttribute("aria-pressed", "false");
      answers.value = off.size ? `Missed ${[...off].sort((a, b) => a - b).join(", ")}` : "";
    } }, i + 1));
    const all = h("button", { type: "button", class: "chip tap ok", "aria-pressed": "false", onclick: () => {
      const on = all.getAttribute("aria-pressed") !== "true";
      off.clear();
      chips.forEach((c) => c.setAttribute("aria-pressed", "false"));
      all.setAttribute("aria-pressed", on);
      answers.value = on ? "All correct" : "";
    } }, "All correct");
    fill(tapBox, h("span", { class: "muted small" }, "Or tap what they missed:"), chips, all);
  };
  const files = [];
  const fileList = h("div", { class: "attachments", style: "margin-left:0;margin-top:8px" });
  const paint = () => fill(fileList, ...files.map((p, i) => h("span", { class: "att-chip" }, p.split("/").pop(),
    h("button", { type: "button", onclick: () => { files.splice(i, 1); paint(); } }, "×"))));
  const dz = dropzone(async (fs) => {
    try { const r = await upload("/api/inbox", fs); files.push(...r.paths); paint(); } catch (e) { fail(e); }
  }, "Add photos of their work");
  const send = h("button", { class: "btn primary", onclick: async () => {
    if (!sel.value) return toast("Choose a student.", true);
    if (!answers.value.trim() && !notes.value.trim() && !files.length) return toast("Add eval answers, notes, or photos.", true);
    send.disabled = true;
    try {
      const r = await api("POST", "/api/runs", { kind: "feedback", student: sel.value, date: dateIn.value,
        answers: answers.value, notes: notes.value, attachments: files });
      closeDialog();
      show("desk");
      await openConversation(r.conversation.id);
      softRefresh();
    } catch (e) { fail(e); send.disabled = false; }
  } }, "Log feedback");
  openDialog([
    h("h2", {}, "Log feedback"),
    h("p", { class: "sub" }, "Grades the eval, updates the student, and makes homework."),
    h("div", { class: "fields" },
      h("div", { class: "field" }, h("label", {}, "Student"), sel),
      h("div", { class: "field" }, h("label", {}, "Session"), dateIn),
      h("div", { class: "field full" }, h("label", {}, "Eval answers"), answers, tapBox),
      h("div", { class: "field full" }, h("label", {}, "Notes"), notes),
      h("div", { class: "field full" }, dz, fileList)),
    h("div", { class: "dialog-actions" }, h("button", { class: "btn", onclick: closeDialog }, "Cancel"), send),
  ]);
  sel.addEventListener("change", paintTaps);
  dateIn.addEventListener("change", paintTaps);
  paintTaps();
}

function openAddSession() {
  const names = students().map((s) => s.name);
  const who = h("input", { type: "text", list: "dl-students", placeholder: "Student name" });
  const dl = h("datalist", { id: "dl-students" }, names.map((n) => h("option", { value: n })));
  const date = h("input", { type: "date", value: todayISO() });
  const start = h("input", { type: "time", value: "16:00" });
  const end = h("input", { type: "time", value: "17:00" });
  const subjBox = h("div", { class: "field full", hidden: true });
  let picked = new Set();
  const paintSubj = () => {
    const st = students().find((x) => x.name.toLowerCase() === who.value.trim().toLowerCase());
    const subs = st?.subjects?.length ? st.subjects.map((e) => e.subject) : [];
    subjBox.hidden = !subs.length;
    picked = new Set([...picked].filter((x) => subs.includes(x)));
    fill(subjBox, h("span", { class: "lbl" }, "Teaches"),
      h("div", { class: "checks" }, subs.map((n) => h("label", { class: "toggle" },
        h("input", { type: "checkbox", checked: picked.has(n) ? true : undefined, onchange: (e) => { e.target.checked ? picked.add(n) : picked.delete(n); } }), n))),
      h("p", { class: "help" }, "Leave these blank to follow the days set on the student."));
  };
  who.addEventListener("input", paintSubj);
  paintSubj();
  openDialog([
    h("h2", {}, "Add a session"),
    h("div", { class: "fields" },
      h("div", { class: "field full" }, h("label", {}, "Student"), who, dl),
      h("div", { class: "field" }, h("label", {}, "Date"), date),
      h("div", { class: "field" }),
      h("div", { class: "field" }, h("label", {}, "Starts"), start),
      h("div", { class: "field" }, h("label", {}, "Ends"), end),
      subjBox),
    h("div", { class: "dialog-actions" },
      h("button", { class: "btn", onclick: closeDialog }, "Cancel"),
      h("button", { class: "btn primary", onclick: async () => {
        try {
          S.state.schedule = await api("POST", "/api/schedule/manual", { student: who.value, date: date.value, start: start.value, end: end.value, subjects: [...picked] });
          closeDialog();
          renderSchedule();
        } catch (e) { fail(e); }
      } }, "Add session")),
  ]);
}

/* ------------------------------------------------------------------ subjects */
const WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"];
// One subject lives in the flat fields; a student with several has `subjects`.
const subjectsOf = (st) => st?.subjects?.length ? st.subjects
  : [{ subject: st?.subject || "", days: [], coverNextSession: st?.coverNextSession || [] }];
const subjectLabel = (st) => subjectsOf(st).map((e) => e.subject).filter(Boolean).join(", ");

function toDraft(st) {
  const d = JSON.parse(JSON.stringify(st));
  d.subjects = subjectsOf(d).map((e) => ({ subject: e.subject || "", days: [...(e.days || [])], coverNextSession: [...(e.coverNextSession || [])] }));
  delete d.subject;
  delete d.coverNextSession;
  d.__teach = d.subjects.some((e) => e.days.length) ? "days" : "together";
  return d;
}

/* ------------------------------------------------------------------ students */
/* Everything the Students page shows apart from the ticks, which the map keeps up to date itself. */
function studentsKey() {
  return JSON.stringify([S.state.busy, S.student, students().map(({ covered, ...rest }) => rest)]);
}

/* The roster may have changed: rebuild the page only if something on it did. Ticking a topic
   comes back here too, and must not redraw the page under the tutor's cursor. */
function refreshStudents() {
  if (S.dirty || S.draft?.__new) return;
  if (studentsKey() !== S.studentsShown) return keepPlace(renderStudents);
  const cur = students().find((s) => s.name === S.student);
  if (!cur || S.smap?.student !== cur.name || S.smapSaving) return;
  if ([...(cur.covered || [])].sort().join() !== [...S.smap.covered].sort().join()) loadStudentMap(cur.name);
}

function renderStudents() {
  const list = [...students()].sort((a, b) => (a.status === "paused") - (b.status === "paused") || a.name.localeCompare(b.name));
  if (!S.student || !list.some((s) => s.name === S.student)) {
    if (!S.draft || S.draft.__new === undefined) S.student = list[0]?.name || null;
  }
  fill($("#student-list"), ...list.map((s) =>
    h("li", { class: s.status }, h("button", { class: s.name === S.student && !S.draft?.__new ? "active" : "", onclick: () => pickRosterStudent(s.name) },
      h("span", { class: "sn" }, s.name),
      h("span", { class: "ss" }, [subjectLabel(s), s.status === "paused" ? "paused" : ""].filter(Boolean).join(", "))))),
    list.length ? null : h("li", { class: "muted small" }, "No students yet."));
  if (S.draft?.__new || S.dirty) return paintEditor();
  const cur = list.find((s) => s.name === S.student);
  S.draft = cur ? toDraft(cur) : null;
  S.dirty = false;
  S.studentsShown = studentsKey();
  paintEditor();
}

function pickRosterStudent(name) {
  if (S.dirty && !confirm("Discard unsaved changes?")) return;
  S.student = name;
  S.draft = null;
  S.dirty = false;
  S.smapKept.clear();
  renderStudents();
}

function newStudent() {
  if (S.dirty && !confirm("Discard unsaved changes?")) return;
  S.draft = { __new: true, name: "", subjects: [{ subject: "", days: [], coverNextSession: [] }], __teach: "together",
    hw: true, status: "active", strengths: [], weaknesses: [] };
  S.dirty = false;
  renderStudents();
}

function listEditor(obj, key, { queue = false, placeholder = "", label = key } = {}) {
  const items = obj[key] || (obj[key] = []);
  const wrap = h("div", { class: "listedit" + (queue ? " queue" : "") });
  const paint = () => {
    fill(wrap, 
      h(queue ? "ol" : "ul", {}, items.map((txt, i) => {
        const ta = h("textarea", { rows: 1, "aria-label": `${label} item ${i + 1}` });
        ta.value = txt;
        const fit = () => { ta.style.height = "auto"; ta.style.height = ta.scrollHeight + "px"; };
        ta.addEventListener("input", () => { items[i] = ta.value; markDirty(); fit(); });
        ta.fit = fit;
        requestAnimationFrame(() => { if (!ta.style.height) fit(); }); // paintEditor may have done it already
        return h("li", {},
          h("span", { class: "n" }, queue ? i + 1 : "•"),
          ta,
          h("span", { class: "ops" },
            queue && i > 0 ? h("button", { title: "Move up", "aria-label": "Move up", onclick: () => { [items[i - 1], items[i]] = [items[i], items[i - 1]]; markDirty(); paint(); } }, "↑") : null,
            queue && i < items.length - 1 ? h("button", { title: "Move down", "aria-label": "Move down", onclick: () => { [items[i + 1], items[i]] = [items[i], items[i + 1]]; markDirty(); paint(); } }, "↓") : null,
            h("button", { title: "Remove", "aria-label": "Remove", onclick: () => { items.splice(i, 1); markDirty(); paint(); } }, "×")));
      })),
      h("button", { class: "link add", onclick: () => { items.push(""); markDirty(); paint(); requestAnimationFrame(() => { const t = wrap.querySelectorAll("textarea"); t[t.length - 1]?.focus(); }); } },
        items.length ? "Add another" : placeholder));
  };
  paint();
  return wrap;
}

function markDirty() {
  S.dirty = true;
  const b = $("#save-student");
  if (b) b.disabled = false;
}

function paintEditor() {
  const ed = $("#student-editor");
  if (!S.draft) {
    fill(ed, h("div", { class: "empty" }, h("h2", {}, "No students yet"),
      h("button", { class: "btn primary", onclick: newStudent }, "Add a student")));
    return;
  }
  const d = S.draft;
  const input = (key, attrs = {}) => {
    const el = h("input", { type: "text", ...attrs });
    el.value = d[key] || "";
    el.addEventListener("input", () => { d[key] = el.value; markDirty(); });
    return el;
  };
  const status = h("select", { onchange: (e) => { d.status = e.target.value; markDirty(); } },
    ["active", "paused"].map((v) => h("option", { value: v, selected: d.status === v ? true : undefined }, v === "active" ? "Active" : "Paused")));
  const hw = h("input", { type: "checkbox", checked: d.hw ? true : undefined, onchange: (e) => { d.hw = e.target.checked; markDirty(); } });
  const busy = S.state.busy;
  fill(ed, h("div", { class: "editor-inner" },
    h("div", { class: "editor-head" },
      h("h1", {}, d.__new ? "New student" : d.name),
      d.__new ? null : h("div", { style: "display:flex;gap:8px" },
        h("button", { class: "btn small", onclick: () => { show("desk"); selectStudent(d.name); } }, "Open on desk"),
        h("button", { class: "btn small", onclick: () => openFeedback(d.name) }, "Log feedback"))),
    h("div", { class: "fields" },
      h("div", { class: "field wide" }, h("label", {}, "Name"), input("name", { placeholder: "As it appears on your calendar" })),
      h("div", { class: "field wide" }, h("span", { class: "lbl", id: "subj-lbl" }, "Subjects"), subjectPicker(d)),
      h("div", { class: "field" }, h("label", {}, "Status"), status),
      h("div", { class: "field" }, h("span", { class: "lbl" }, "Homework"), h("label", { class: "toggle" }, hw, "After each session")),
      h("div", { class: "field wide" }, h("label", {}, "Textbook"), input("textbook", { placeholder: "The subject's default book" })),
      ...subjectFields(d),
      h("div", { class: "field full" }, h("span", { class: "lbl" }, "Strengths"), listEditor(d, "strengths", { placeholder: "Add a strength" })),
      h("div", { class: "field full" }, h("span", { class: "lbl" }, "Weaknesses"), listEditor(d, "weaknesses", { placeholder: "Add a weakness" })),
      d.__new ? h("div", { class: "field full" }, h("span", { class: "lbl" }, "Map"), h("p", { class: "help" }, "Add the student first, then tick off what they already know on their map."))
        : h("div", { class: "field full smap", id: "student-map" }, h("p", { class: "muted small" }, "Loading map…"))),
    h("div", { class: "editor-actions" },
      h("button", { class: "btn primary", id: "save-student", disabled: (!S.dirty || busy) ? true : undefined, onclick: saveStudent }, d.__new ? "Add student" : "Save changes"),
      S.dirty ? h("button", { class: "btn", onclick: () => { S.draft = null; S.dirty = false; renderStudents(); } }, "Discard") : null,
      busy ? h("span", { class: "muted small" }, "You can save once the agent finishes.") : null,
      h("span", { class: "spacer" }),
      d.__new ? null : h("button", { class: "btn ghost danger", onclick: deleteStudent }, "Delete student"))));
  // Full height now, not a frame later: what's below them must not slide.
  for (const ta of ed.querySelectorAll("textarea")) ta.fit?.();
  if (!d.__new) {
    if (S.smap?.student === d.name) paintStudentMap();
    loadStudentMap(d.name);
  }
}

function subjectPicker(d) {
  const chosen = d.subjects.map((e) => e.subject.trim()).filter(Boolean);
  const has = (n) => chosen.some((c) => c.toLowerCase() === n.trim().toLowerCase());
  const add = (name) => {
    name = name.trim();
    if (!name || has(name)) return;
    const blank = d.subjects.find((e) => !e.subject.trim());
    if (blank) blank.subject = name;
    else d.subjects.push({ subject: name, days: [], coverNextSession: [] });
    markDirty();
    paintEditor();
  };
  const remove = (i) => {
    const e = d.subjects[i];
    if (d.subjects.length > 1 && e.coverNextSession.length && !confirm(`Remove ${e.subject}? Its Cover next session list goes with it (ticked topics stay ticked).`)) return;
    if (d.subjects.length === 1) e.subject = "";
    else d.subjects.splice(i, 1);
    if (d.subjects.length < 2) d.__teach = "together";
    markDirty();
    paintEditor();
  };
  const options = (S.state.subjectNames || []).filter((n) => !has(n));
  const wrap = h("div", { class: "subj-picker", role: "group", "aria-labelledby": "subj-lbl" });
  const other = () => {
    const box = h("input", { type: "text", placeholder: "Subject name", "aria-label": "Other subject",
      onkeydown: (e) => { if (e.key === "Enter") { e.preventDefault(); add(box.value); } if (e.key === "Escape") paintEditor(); } });
    sel.replaceWith(h("span", { class: "subj-other" }, box, h("button", { class: "btn small", onclick: () => add(box.value) }, "Add")));
    box.focus();
  };
  const sel = h("select", { "aria-label": chosen.length ? "Add another subject" : "Pick a subject",
    onchange: (e) => { const v = e.target.value; e.target.value = ""; v === "__other" ? other() : add(v); } },
    h("option", { value: "" }, chosen.length ? "Add a subject…" : "Pick a subject…"),
    options.map((n) => h("option", { value: n }, n)),
    h("option", { value: "__other" }, "Other…"));
  fill(wrap, ...d.subjects.map((e, i) => e.subject.trim()
    ? h("span", { class: "subj-chip" }, e.subject,
        h("button", { class: "x", type: "button", title: `Remove ${e.subject}`, "aria-label": `Remove ${e.subject}`, onclick: () => remove(i) }, "×"))
    : null), sel);
  return wrap;
}

function subjectFields(d) {
  const named = d.subjects.filter((e) => e.subject.trim());
  const queueHelp = "Prep teaches from the top, then continues down the map.";
  const ph = "Add a topic, like A1.5.3: Rate of Change and Slope (Holt-A1 §4-3)";
  if (named.length < 2) {
    const e = named[0] || d.subjects[0];
    return [h("div", { class: "field full" }, h("span", { class: "lbl" }, "Cover next session"),
      h("p", { class: "help" }, queueHelp),
      listEditor(e, "coverNextSession", { queue: true, placeholder: ph, label: "Cover next session" }))];
  }
  const byDay = d.__teach === "days";
  const setTeach = (v) => {
    d.__teach = v;
    if (v === "together") d.subjects.forEach((e) => (e.days = []));
    markDirty();
    paintEditor();
  };
  const teach = h("div", { class: "seg", role: "group", "aria-label": "How the subjects are taught" },
    [["together", "Together"], ["days", "On set days"]].map(([k, label]) =>
      h("button", { type: "button", "aria-pressed": d.__teach === k ? "true" : "false", onclick: () => setTeach(k) }, label)));
  const dayPicker = (e) => h("div", { class: "days", role: "group", "aria-label": `Days for ${e.subject}` },
    WEEKDAYS.map((w) => h("button", { type: "button", "aria-pressed": e.days.includes(w) ? "true" : "false",
      onclick: () => { e.days = e.days.includes(w) ? e.days.filter((x) => x !== w) : WEEKDAYS.filter((x) => x === w || e.days.includes(x)); markDirty(); paintEditor(); } }, w)));
  const unset = byDay ? WEEKDAYS.filter((w) => !named.some((e) => e.days.includes(w))) : [];
  return [
    h("div", { class: "field full" }, h("span", { class: "lbl" }, "Teach"),
      h("div", { class: "teach-row" }, teach),
      h("p", { class: "help" }, byDay
        ? "Each session teaches the subjects set for its weekday. A calendar title that names a subject (like “" + (d.name || "Name") + " – " + named[1].subject + "”) wins."
        : "Every session covers all of them, splitting its time across the subjects.")),
    ...named.map((e) => h("div", { class: "field full subj-block" },
      h("div", { class: "subj-head" }, h("h3", {}, e.subject), byDay ? dayPicker(e) : null),
      h("span", { class: "lbl" }, "Cover next session"),
      listEditor(e, "coverNextSession", { queue: true, placeholder: ph, label: `${e.subject} cover next session` }))),
    byDay ? h("div", { class: "field full" }, h("p", { class: "help" }, unset.length === 7
      ? "Tick the days each subject is taught. Until then, sessions teach all of them."
      : unset.length ? `A session on ${unset.join(", ")} teaches all of them.` : "")) : null,
  ].filter(Boolean);
}

async function saveStudent() {
  const d = S.draft;
  const payload = { ...d };
  delete payload.__new;
  delete payload.__teach;
  delete payload.maps;     // the map checklist saves these itself; leaving them out keeps
  delete payload.covered;  // ticks made while the form was open
  const clean = (xs) => (xs || []).map((s) => s.trim()).filter(Boolean);
  const named = d.subjects.filter((e) => e.subject.trim());
  if (named.length >= 2) {
    payload.subjects = named.map((e) => ({ subject: e.subject.trim(), coverNextSession: clean(e.coverNextSession),
      ...(d.__teach === "days" && e.days.length ? { days: e.days } : {}) }));
  } else {
    const e = named[0] || d.subjects[0];
    delete payload.subjects;
    payload.subject = e.subject.trim();
    payload.coverNextSession = clean(e.coverNextSession);
  }
  for (const k of ["strengths", "weaknesses"]) payload[k] = clean(payload[k]);
  try {
    const r = await api("PUT", "/api/roster/student", { student: payload, originalName: d.__new ? null : S.student });
    S.student = r.student.name;
    S.draft = null;
    S.dirty = false;
    await loadState();
    renderStudents();
    toast("Saved");
  } catch (e) { fail(e); }
}

async function deleteStudent() {
  if (!confirm(`Delete ${S.student}? Their documents stay in your folder.`)) return;
  try {
    await api("DELETE", `/api/roster/student/${encodeURIComponent(S.student)}`);
    S.student = null; S.draft = null; S.dirty = false;
    await loadState();
    renderStudents();
  } catch (e) { fail(e); }
}

/* ------------------------------------------------------------------ maps */
const COURSE_LABEL = { AB: "AB", BC: "BC", beyond: "Beyond AP" };

async function loadMaps() {
  try {
    const r = await api("GET", "/api/maps");
    S.maps.list = r.maps;
    S.maps.errors = r.errors;
  } catch (e) { return fail(e); }
  if (!S.maps.sel || !S.maps.list.some((m) => m.id === S.maps.sel)) S.maps.sel = S.maps.list[0]?.id || null;
  paintMapList();
  if (S.maps.sel) openMap(S.maps.sel); else fill($("#map-main"), h("div", { class: "empty" }, "No maps yet."));
}

function paintMapList() {
  const list = S.maps.list || [];
  const group = (label, ms, empty) => [
    h("p", { class: "map-group" }, label),
    ms.length
      ? h("ul", { class: "student-list" }, ms.map((m) => h("li", {},
          h("button", { class: m.id === S.maps.sel ? "active" : "", onclick: () => openMap(m.id) },
            h("span", { class: "sn" }, m.name),
            h("span", { class: "ss" }, `${m.topics} topics · ${m.units} units`)))))
      : h("p", { class: "muted small" }, empty)];
  fill($("#map-list"),
    group("Subjects", list.filter((m) => m.kind === "default"), "None."),
    group("Yours", list.filter((m) => m.kind !== "default"), "None yet. Make one from a class syllabus."),
    S.maps.errors?.length ? h("p", { class: "small map-err" }, `Map problem: ${S.maps.errors[0]}`) : null);
}

async function openMap(id) {
  S.maps.sel = id;
  paintMapList();
  try { S.maps.view = await api("GET", `/api/maps/${encodeURIComponent(id)}`); } catch (e) { return fail(e); }
  paintMap();
}

function citeChip(sec) {
  if (sec.pdf) return h("a", { class: "cite", href: `${fileUrl(sec.pdf)}#page=${sec.pdfPage}`, target: "_blank", rel: "noopener", title: sec.title }, sec.cite);
  return h("span", { class: "cite off", title: `${sec.title} (this book isn't in your Library)` }, sec.cite);
}

/* A topic's lesson from the lesson database, built into a PDF on first open. */
function lessonLink(id) {
  return h("a", { class: "cite lesson", href: `/api/lessons/${encodeURIComponent(id)}/pdf`, target: "_blank", rel: "noopener",
    title: "Open this topic's lesson: key ideas, worked examples, common mistakes, practice and answers" }, "Lesson");
}

function paintMap() {
  const v = S.maps.view;
  const search = h("input", { type: "text", class: "map-search", placeholder: "Find a topic", "aria-label": "Find a topic" });
  search.value = S.maps.q || "";
  const units = h("div", { class: "map-units" });
  const paintUnits = () => {
    const q = (S.maps.q || "").toLowerCase().trim();
    let n = 0;
    fill(units, v.units.map((u, ui) => {
      const ts = u.topics.filter((t) => !q || [t.id, t.title, t.summary, ...(t.aliases || [])].join(" ").toLowerCase().includes(q));
      if (q && !ts.length) return null;
      const start = n;
      n += u.topics.length;
      return h("details", { class: "map-unit", open: q || ui === 0 ? true : undefined },
        h("summary", {}, h("span", { class: "un" }, u.title), h("span", { class: "uc" }, `${u.topics.length}`)),
        u.note ? h("p", { class: "unote" }, u.note) : null,
        h("ol", { class: "map-topics" + (q ? " filtered" : ""), start: start + 1 }, ts.map((t) => h("li", {},
          h("div", { class: "mt-head" },
            h("code", { class: "tid" }, t.id),
            h("span", { class: "tt" }, t.title),
            t.course ? h("span", { class: "pill" }, COURSE_LABEL[t.course] || t.course) : null,
            t.home !== v.id ? h("span", { class: "pill soft", title: `Defined on the ${t.home} map; covering it counts there too` }, "shared") : null),
          t.summary ? h("p", { class: "ts" }, t.summary) : null,
          h("div", { class: "tsec" }, t.lesson ? lessonLink(t.id) : null,
            t.sections.length ? t.sections.map(citeChip) : h("span", { class: "cite none" }, "No textbook section"))))));
    }), q && !units.childElementCount ? h("p", { class: "muted" }, "No topic matches.") : null);
  };
  search.addEventListener("input", () => { S.maps.q = search.value; paintUnits(); });
  const src = v.source || {};
  const srcLine = [src.course, src.school, src.textbook ? `Book: ${src.textbook}` : ""].filter(Boolean).join(" · ");
  const custom = v.kind !== "default";
  fill($("#map-main"), h("div", { class: "map-inner" },
    h("div", { class: "page-head" },
      h("div", {},
        h("h1", {}, v.name),
        v.description ? h("p", { class: "lede" }, v.description) : null,
        srcLine ? h("p", { class: "muted small" }, srcLine) : null,
        !custom && v.subjects.length ? h("p", { class: "muted small" }, `Students whose subject is ${v.subjects.slice(0, 3).join(", ")}${v.subjects.length > 3 ? "…" : ""} follow this map.`) : null),
      custom ? h("button", { class: "btn ghost danger small", onclick: () => removeMap(v) }, "Remove") : null),
    h("div", { class: "map-tools" }, search,
      h("button", { class: "btn small", onclick: () => $$(".map-unit", units).forEach((d) => (d.open = true)) }, "Expand all"),
      h("button", { class: "btn small", onclick: () => $$(".map-unit", units).forEach((d) => (d.open = false)) }, "Collapse")),
    units));
  paintUnits();
}

async function removeMap(v) {
  if (!confirm(`Remove the map “${v.name}”? Students' ticks stay; the file moves to your hidden .work folder.`)) return;
  try { await api("DELETE", `/api/maps/custom/${encodeURIComponent(v.id)}`); S.maps.sel = null; toast("Removed"); loadMaps(); } catch (e) { fail(e); }
}

function openSyllabus(student) {
  const name = h("input", { type: "text", placeholder: "e.g. Lincoln Algebra II" });
  const subject = h("input", { type: "text", placeholder: "e.g. Algebra II" });
  const who = studentSelect(student || "", { allowEmpty: true });
  const text = h("textarea", { class: "plain", rows: 4, placeholder: "Or paste the syllabus text" });
  const files = [];
  const fileList = h("div", { class: "attachments", style: "margin-left:0;margin-top:8px" });
  const paint = () => fill(fileList, ...files.map((p, i) => h("span", { class: "att-chip" }, p.split("/").pop(),
    h("button", { type: "button", onclick: () => { files.splice(i, 1); paint(); } }, "×"))));
  const dz = dropzone(async (fs) => {
    try { const r = await upload("/api/inbox", fs); files.push(...r.paths); paint(); } catch (e) { fail(e); }
  }, "Add the syllabus (PDF, photo, Word or text)", "image/*,application/pdf,.doc,.docx,.txt,.md");
  const go = h("button", { class: "btn primary", onclick: async () => {
    if (!files.length && !text.value.trim()) return toast("Add the syllabus file or paste its text.", true);
    go.disabled = true;
    try {
      const r = await api("POST", "/api/maps/syllabus", { name: name.value, subject: subject.value, student: who.value,
        attachments: files, text: text.value });
      closeDialog();
      show("desk");
      await openConversation(r.conversation.id);
      softRefresh();
    } catch (e) { fail(e); go.disabled = false; }
  } }, "Make the map");
  openDialog([
    h("h2", {}, "Map from a syllabus"),
    h("p", { class: "sub" }, "Follows the class's order, using the subject map's topics. Anything the class skips goes in a last unit, so nothing gets left out."),
    h("div", { class: "fields" },
      h("div", { class: "field wide" }, h("label", {}, "Map name"), name),
      h("div", { class: "field wide" }, h("label", {}, "Subject"), subject),
      h("div", { class: "field full" }, h("label", {}, "For a student (optional)"), who),
      h("div", { class: "field full" }, dz, fileList),
      h("div", { class: "field full" }, text)),
    h("div", { class: "dialog-actions" }, h("button", { class: "btn", onclick: closeDialog }, "Cancel"), go),
  ]);
}

/* the map checklist in the student editor */
async function loadStudentMap(name) {
  const box = $("#student-map");
  if (!box) return;
  const edits = S.smapEdits;
  try {
    const r = await api("GET", `/api/students/${encodeURIComponent(name)}/maps`);
    if (S.student !== name || !$("#student-map")) return;
    if (S.smapSaving || S.smapEdits !== edits) return; // ticked something meanwhile: that save repaints it
    if (S.smapDrawn === `${S.state.busy}` && JSON.stringify(r) === JSON.stringify(S.smap)) return; // already on screen
    S.smap = r;
    paintStudentMap();
  } catch (e) { fill(box, h("p", { class: "muted small" }, e.message)); }
}

/* Repaint without moving what the tutor is looking at: the row they just used (or else the
   first one on screen) stays at the same height, and keeps the keyboard focus. */
function keepPlace(paint) {
  const box = $("#student-map");
  const rows = () => [...($("#student-map")?.querySelectorAll("[data-row]") || [])].filter((x) => x.checkVisibility());
  const used = box?.contains(document.activeElement) ? document.activeElement.closest("[data-row]") : null;
  const row = used || rows().find((x) => x.getBoundingClientRect().top >= 80);
  const key = row?.dataset.row, top = row?.getBoundingClientRect().top;
  const tag = used && document.activeElement.matches("input") ? "input" : null;
  paint();
  const now = key && rows().find((x) => x.dataset.row === key);
  if (!now) return;
  if (tag) now.querySelector(tag)?.focus({ preventScroll: true });
  const move = now.getBoundingClientRect().top - top;
  if (!move) return;
  let sc = now.parentElement;
  while (sc !== document.body && !(sc.scrollHeight > sc.clientHeight && /auto|scroll/.test(getComputedStyle(sc).overflowY))) sc = sc.parentElement;
  (sc === document.body ? document.scrollingElement : sc).scrollTop += move; // on a phone the page itself scrolls
}

/* Tick or untick topics: shown at once, saved one after another so quick ticks can't undo each other. */
async function saveCovered(ids) {
  const student = S.smap.student;
  const on = new Set(ids);
  S.smapEdits += 1;
  S.smap.covered = [...on];
  for (const m of S.smap.subjects.flatMap((s) => s.maps)) {
    for (const u of m.units) {
      for (const t of u.topics) {
        if (t.covered !== on.has(t.id)) S.smapKept.add(t.id);
        t.covered = on.has(t.id);
      }
      u.done = u.topics.filter((t) => t.covered).length;
    }
    m.done = m.units.reduce((n, u) => n + u.done, 0);
  }
  paintStudentMap();
  S.smapWant.set(student, S.smap.covered);
  if (S.smapSaving) return;
  S.smapSaving = true;
  let failed = null;
  while (S.smapWant.size) {
    const [who, covered] = S.smapWant.entries().next().value;
    S.smapWant.delete(who);
    try {
      const r = await api("PUT", `/api/students/${encodeURIComponent(who)}/covered`, { covered });
      if (!S.smapWant.has(who) && S.smap?.student === who) { S.smap = r; paintStudentMap(); }
    } catch (e) { failed = e; }
  }
  S.smapSaving = false;
  if (failed) { fail(failed); if (S.student) loadStudentMap(S.student); } else toast("Saved");
}

function paintStudentMap() {
  keepPlace(drawStudentMap);
}

function drawStudentMap() {
  const r = S.smap;
  const box = $("#student-map");
  if (!box || !r) return;
  const busy = S.state.busy;
  S.smapDrawn = `${busy}`;
  const enc = encodeURIComponent(r.student);
  const covered = new Set(r.covered);
  const save = saveCovered;
  const setMaps = async (sub, ids) => {
    try { S.smap = await api("PUT", `/api/students/${enc}/maps`, { maps: ids, subject: r.multi ? sub.subject : null }); paintStudentMap(); toast("Saved"); }
    catch (e) { fail(e); }
  };
  const filter = S.smapFilter || "all";
  const seg = h("div", { class: "seg", role: "group", "aria-label": "Show" },
    [["all", "All"], ["todo", "Not yet"], ["done", "Covered"]].map(([k, label]) =>
      h("button", { type: "button", "aria-pressed": filter === k ? "true" : "false", onclick: () => { S.smapFilter = k; S.smapKept.clear(); drawStudentMap(); } }, label)));
  const mapBlock = (sub, m) => {
    const mine = sub.maps.map((x) => x.id);
    const order = m.units.flatMap((u) => u.topics.map((t) => t.id));
    const firstOpen = m.units.findIndex((u) => u.done < u.total);
    return h("div", { class: "smap-map" },
      h("div", { class: "smap-head" },
        h(r.multi ? "h4" : "h3", {}, m.name),
        h("span", { class: "smap-count" }, `${m.done} of ${m.total} covered`),
        h("span", { class: "bar", "aria-hidden": "true" }, h("span", { style: `width:${m.total ? (100 * m.done / m.total).toFixed(1) : 0}%` })),
        !sub.auto ? h("button", { class: "icon-btn", title: `Stop following ${m.name}`, "aria-label": `Remove ${m.name}`, disabled: busy ? true : undefined, onclick: () => setMaps(sub, mine.filter((x) => x !== m.id)) }, icon("x")) : null),
      m.units.map((u, ui) => {
        const ts = u.topics.filter((t) => filter === "all" || S.smapKept.has(t.id) || (filter === "done" ? t.covered : !t.covered));
        if (!ts.length) return null;
        const at = [r.student, sub.subject, m.id, ui].join("|");
        const key = `${at}|${filter}`;
        S.smapOpen[key] ??= ui === firstOpen || filter !== "all"; // decided once; after that only the tutor opens or closes it
        const all = h("input", { type: "checkbox", "aria-label": `All of ${u.title}`, disabled: busy ? true : undefined, checked: u.done === u.total ? true : undefined,
          onclick: (e) => e.stopPropagation(),
          onchange: (e) => { const ids = u.topics.map((t) => t.id); const next = new Set(covered); ids.forEach((i) => (e.target.checked ? next.add(i) : next.delete(i))); save(next); } });
        if (u.done && u.done < u.total) all.indeterminate = true;
        return h("details", { class: "smap-unit" + (u.done === u.total ? " done" : ""), open: S.smapOpen[key] ? true : undefined,
          ontoggle: (e) => { if (e.target.isConnected) S.smapOpen[key] = e.target.open; } },
          h("summary", { "data-row": at }, all, h("span", { class: "un" }, u.title), h("span", { class: "uc" }, `${u.done}/${u.total}`)),
          h("ul", {}, ts.map((t) => h("li", { class: t.covered ? "on" : "", "data-row": `${at}|${t.id}` },
            h("label", {},
              h("input", { type: "checkbox", checked: t.covered ? true : undefined, disabled: busy ? true : undefined,
                onchange: (e) => { const next = new Set(covered); e.target.checked ? next.add(t.id) : next.delete(t.id); save(next); } }),
              h("code", { class: "tid" }, t.id), h("span", { class: "tt" }, t.title)),
            t.queued ? h("span", { class: "pill hl", title: "In Cover next session" }, "queued") : null,
            t.lesson ? lessonLink(t.id) : null,
            !t.covered && !busy ? h("button", { class: "link upto", title: "Tick every topic on this map up to here", onclick: () => {
              save(new Set([...covered, ...order.slice(0, order.indexOf(t.id) + 1)]));
            } }, "Covered up to here") : null))));
      }));
  };
  // A subject's map tools: add/switch a map, back to the subject's map, start over.
  const toolsFor = (sub) => {
    const mine = sub.maps.map((x) => x.id);
    const addable = r.available.filter((m) => !mine.includes(m.id));
    const subTopics = new Set(sub.maps.flatMap((m) => m.units.flatMap((u) => u.topics.map((t) => t.id))));
    const ticked = [...covered].filter((t) => subTopics.has(t));
    const adder = h("select", { "aria-label": r.multi ? `Add a map for ${sub.subject}` : "Add a map", disabled: busy ? true : undefined,
      onchange: (e) => e.target.value && setMaps(sub, [...(sub.auto ? [] : mine), e.target.value].filter((x, i, a) => a.indexOf(x) === i)) },
      h("option", { value: "" }, sub.maps.length ? (sub.auto ? "Use another map…" : "Add a map…") : "Pick a map…"),
      addable.map((m) => h("option", { value: m.id }, m.name)));
    const tools = [adder,
      !sub.auto ? h("button", { class: "link", disabled: busy ? true : undefined, onclick: () => setMaps(sub, []) }, "Use the subject's map") : null,
      (r.multi ? ticked.length : covered.size) ? h("button", { class: "link", disabled: busy ? true : undefined, onclick: () => {
        const what = r.multi ? `${sub.subject} topic` : "topic";
        if (!confirm(`Untick every ${what} for ${r.student}?`)) return;
        save(r.multi ? new Set([...covered].filter((t) => !subTopics.has(t))) : new Set());
      } }, "Start over") : null];
    return tools;
  };
  // One block per subject: its maps, a way to change them, and what comes next.
  const subjectBlock = (sub) => {
    const days = sub.days?.length ? sub.days.join(", ") : "";
    return h("div", { class: r.multi ? "smap-subject" : "" },
      r.multi ? h("div", { class: "smap-subject-head" },
        h("h3", {}, sub.subject), days ? h("span", { class: "pill soft", title: "Taught on" }, days) : null,
        h("span", { class: "smap-tools" }, ...toolsFor(sub))) : null,
      h("p", { class: "help" }, sub.maps.length
        ? (sub.auto ? `From ${r.multi ? "the" : "their"} subject. ` : "") + "Tick what they already know; prep teaches the first unticked topic."
        : `No map matches “${sub.subject || "their subject"}”. Pick one, or make one from a syllabus.`),
      sub.next.length ? h("p", { class: "smap-next" }, h("strong", {}, "Up next: "), sub.next.slice(0, 3).map((n) => `${n.id} ${n.title}`).join(" · ")) : null,
      sub.maps.map((m) => mapBlock(sub, m)));
  };
  const single = !r.multi ? r.subjects[0] : null;
  const anyMaps = r.subjects.some((x) => x.maps.length);
  fill(box,
    h("div", { class: "smap-top" },
      h("span", { class: "lbl" }, r.multi ? "Maps" : "Map"),
      h("span", { class: "smap-tools" }, anyMaps ? seg : null,
        ...(single ? toolsFor(single) : []),
        h("button", { class: "link", disabled: busy ? true : undefined, onclick: () => openSyllabus(r.student) }, "From a syllabus"))),
    busy ? h("p", { class: "muted small" }, "You can tick topics once the agent finishes.") : null,
    r.unknownCovered.length ? h("p", { class: "muted small" }, `${r.unknownCovered.length} ticked topic(s) aren't on any map anymore: ${r.unknownCovered.join(", ")}`) : null,
    r.subjects.map(subjectBlock));
}

/* ------------------------------------------------------------------ materials */
async function loadMaterials() {
  let data;
  try { data = await api("GET", "/api/materials"); } catch (e) { return fail(e); }
  const filter = $("#mat-filter");
  const who = filter.value;
  const names = [...new Set(data.days.flatMap((d) => [...d.files, ...d.other].map((f) => f.student)))].sort();
  fill(filter, h("option", { value: "" }, "Everyone"), names.map((n) => h("option", { value: n, selected: n === who ? true : undefined }, n)));
  const box = $("#mat-days");
  const days = data.days.map((d) => ({ ...d, files: d.files.filter((f) => !who || f.student === who),
    other: d.other.filter((f) => !who || f.student === who) })).filter((d) => d.files.length || d.other.length);
  if (!days.length) {
    fill(box, h("p", { class: "side-empty" }, "Nothing yet. Prepped documents show up here."));
    return;
  }
  const order = Object.keys(TYPE_LABEL);
  fill(box, ...days.map((d) => {
    const byStudent = {};
    d.files.forEach((f) => (byStudent[f.student] ||= { files: [], other: [] }).files.push(f));
    d.other.forEach((f) => (byStudent[f.student] ||= { files: [], other: [] }).other.push(f));
    return h("div", { class: "mat-day" },
      h("h3", {}, `${dayName(d.date)}, ${parseDate(d.date).toLocaleDateString(undefined, { month: "long", day: "numeric", year: "numeric" })}`),
      Object.entries(byStudent).map(([name, g]) => h("div", { class: "mat-student" },
        h("div", { class: "msn" }, name),
        g.files.sort((a, b) => order.indexOf(a.type.replace(/ /g, "_")) - order.indexOf(b.type.replace(/ /g, "_"))).map((f) =>
          h("div", { class: "mat-row" }, matButton(f, TYPE_LABEL[f.type.replace(/ /g, "_")] || f.type),
            f.source ? h("button", { class: "link src", onclick: () => previewFile({ name: f.source.split("/").pop(), path: f.source, ext: ".txt" }) }, "text") : null)),
        g.other.length ? h("div", { class: "muted small", style: "margin:6px 10px 0" }, "Other files") : null,
        g.other.map((f) => h("div", { class: "mat-row" }, matButton({ ...f, ext: "." + f.name.split(".").pop().toLowerCase() }, f.name))))));
  }));
}

function matButton(f, label) {
  return h("button", { class: "mat-file" + (S.matSel === f.path ? " active" : ""), onclick: (e) => {
    $$(".mat-file").forEach((b) => b.classList.remove("active"));
    e.currentTarget.classList.add("active");
    previewFile(f);
  } }, label);
}

async function previewFile(f) {
  S.matSel = f.path;
  const p = $("#mat-preview");
  const inFolder = f.path.startsWith("material/");
  const bar = h("div", { class: "bar" },
    h("span", { class: "t" }, f.name),
    inFolder ? h("button", { class: "btn small ghost", onclick: () => api("POST", "/api/reveal", { path: f.path }).catch(fail) }, "Show in folder") : null,
    h("a", { class: "icon-btn", href: fileUrl(f.path) + "?download=1", download: f.name, title: "Download", "aria-label": "Download" }, icon("download")));
  if (f.ext === ".pdf") {
    fill(p, bar, h("iframe", { src: fileUrl(f.path), title: f.name }));
  } else if (/\.(png|jpe?g|gif|webp)$/i.test(f.path)) {
    fill(p, bar, h("div", { style: "flex:1;overflow:auto;padding:12px" }, h("img", { src: fileUrl(f.path), alt: f.name, style: "max-width:100%" })));
  } else {
    const txt = await fetch(fileUrl(f.path)).then((r) => r.text());
    fill(p, bar, h("pre", {}, txt));
  }
}

/* ------------------------------------------------------------------ library */
let libTimer;
async function loadLibrary() {
  try { S.library = await api("GET", "/api/library"); } catch (e) { return fail(e); }
  const { files, books, jobs } = S.library;
  const tbl = $("#tb-table");
  if (!files.length) {
    fill(tbl, h("tbody", {}, h("tr", {}, h("td", { class: "muted" }, "No textbooks yet."))));
  } else {
    fill(tbl, 
      h("thead", {}, h("tr", {}, h("th", {}, "Book"), h("th", {}, "Key"), h("th", {}, "Status"), h("th", {}, "Size"), h("th", {}))),
      h("tbody", {}, files.map((f) => {
        const job = jobs[f.file];
        let pill;
        if (job?.status === "running") pill = h("span", { class: "pill" }, "Indexing…");
        else if (job?.status === "error") pill = h("span", { class: "pill bad", title: job.detail }, "Indexing failed");
        else if (f.indexed && f.quality === "none") pill = h("span", { class: "pill bad", title: "Scanned with no text layer — run OCR on it to make it searchable." }, "No text");
        else if (f.indexed) pill = h("span", { class: "pill ok", title: f.quality === "good" ? "" : `${f.quality} text quality` }, "Ready");
        else pill = h("span", { class: "pill" }, "Not indexed");
        return h("tr", {},
          h("td", {}, h("a", { href: fileUrl(f.path), target: "_blank", rel: "noopener" }, f.file)),
          h("td", {}, f.key || h("span", { class: "muted" }, "—")),
          h("td", {}, pill),
          h("td", { class: "muted" }, `${f.sizeMB} MB`),
          h("td", {}, !f.indexed && job?.status !== "running" ? h("button", { class: "btn small", onclick: () => indexBook(f.file) }, "Index") : null));
      })));
  }
  clearTimeout(libTimer);
  if (Object.values(jobs).some((j) => j.status === "running") && S.view === "library") libTimer = setTimeout(loadLibrary, 3000);
  paintDefaults(books);
  paintKeys(books);
}

async function indexBook(file) {
  try { await api("POST", "/api/library/index", { file }); loadLibrary(); } catch (e) { fail(e); }
}

function paintDefaults(books) {
  const rows = books.subjectDefaults.map((r) => ({ ...r, books: [...(r.books || [])] }));
  const box = $("#subject-defaults");
  const paint = () => fill(box, 
    h("table", { class: "table" },
      h("thead", {}, h("tr", {}, h("th", {}, "Subject"), h("th", {}, "Books, in order"), h("th", {}, "Note"), h("th", {}))),
      h("tbody", {}, rows.map((r, i) => h("tr", {},
        h("td", {}, cellInput(r.subject, (v) => (r.subject = v))),
        h("td", {}, cellInput(r.books.join(", "), (v) => (r.books = v.split(",").map((x) => x.trim()).filter(Boolean)))),
        h("td", {}, cellInput(r.note || "", (v) => (r.note = v))),
        h("td", { style: "width:44px" }, h("button", { class: "icon-btn", title: "Remove", "aria-label": `Remove ${r.subject || "row"}`, onclick: () => { rows.splice(i, 1); paint(); } }, icon("x"))))))),
    h("div", { class: "table-actions" },
      h("button", { class: "btn small", onclick: () => { rows.push({ subject: "", books: [], note: "" }); paint(); } }, "Add subject"),
      h("button", { class: "btn small primary", onclick: async () => {
        try { await api("PUT", "/api/books", { subjectDefaults: rows.filter((r) => r.subject.trim()) }); toast("Saved"); loadLibrary(); } catch (e) { fail(e); }
      } }, "Save")));
  paint();
}

function paintKeys(books) {
  const rows = books.books.map((b) => ({ ...b }));
  const box = $("#book-keys");
  if (!rows.length) {
    fill(box, h("p", { class: "muted small" }, "None yet. The agent adds one the first time it uses a book."));
    return;
  }
  fill(box, 
    h("table", { class: "table" },
      h("thead", {}, h("tr", {}, h("th", {}, "Key"), h("th", {}, "Title"), h("th", {}, "Author"), h("th", {}, "File name starts with"), h("th", {}, "Notes"))),
      h("tbody", {}, rows.map((r) => h("tr", {},
        h("td", {}, h("strong", {}, r.key)),
        h("td", {}, cellInput(r.title || "", (v) => (r.title = v))),
        h("td", {}, cellInput(r.author || "", (v) => (r.author = v))),
        h("td", {}, cellInput(r.filePrefix || "", (v) => (r.filePrefix = v))),
        h("td", {}, cellInput(r.notes || "", (v) => (r.notes = v))))))),
    h("div", { class: "table-actions" }, h("button", { class: "btn small primary", onclick: async () => {
      try { await api("PUT", "/api/books", { books: rows }); toast("Saved"); loadLibrary(); } catch (e) { fail(e); }
    } }, "Save")));
}

function cellInput(value, onChange) {
  const el = h("input", { type: "text" });
  el.value = value;
  el.addEventListener("input", () => onChange(el.value));
  return el;
}

/* ------------------------------------------------------------------ open questions */
async function loadQuestions() {
  try { S.oq = (await api("GET", "/api/open-questions")).markdown; } catch { return; }
  const open = S.oq.split(/^## +Resolved/m)[0];
  const n = (open.match(/^\s*\d+\.\s+\*\*/gm) || []).length;
  const c = $("#oq-count");
  c.hidden = !n;
  c.textContent = n;
  const tab = $("#tab-questions");
  const was = tab.hidden;
  tab.hidden = !n && S.view !== "questions";
  if (was !== tab.hidden) moveNavHl();
  if (S.view !== "questions") return;
  const body = $("#oq-body");
  const rendered = md(S.oq, { breaks: false });
  const firstH1 = rendered.querySelector("h1");
  if (firstH1 && /open questions/i.test(firstH1.textContent)) {
    firstH1.remove();
    // The file's intro is for the agent; the page's own subtitle covers it.
    while (rendered.firstElementChild?.tagName === "P") rendered.firstElementChild.remove();
  }
  // An "Answer" link on each open numbered item.
  let resolved = false;
  for (const el of [...rendered.children]) {
    if (/^H[1-3]$/.test(el.tagName)) resolved = /resolved/i.test(el.textContent);
    if (el.tagName === "OL" && !resolved) {
      for (const li of el.children) {
        const label = li.querySelector("strong")?.textContent?.replace(/[:.]$/, "") || li.textContent.slice(0, 50);
        li.append(" ", h("button", { class: "link", onclick: () => answerQuestion(label) }, "Answer"));
      }
    }
  }
  fill(body, rendered);
}

function answerQuestion(label) {
  newConversation();
  show("desk");
  const ta = $("#composer-input");
  ta.value = `Re: open question "${label}" — `;
  ta.focus();
  ta.dispatchEvent(new Event("input"));
}

function editQuestions() {
  const ta = h("textarea", { class: "plain", rows: 24, style: "font-family:ui-monospace,Menlo,monospace;font-size:13px" });
  ta.value = S.oq;
  openDialog([
    h("h2", {}, "Edit open questions"),
    h("p", { class: "sub" }, "open-questions.md in your folder"),
    ta,
    h("div", { class: "dialog-actions" },
      h("button", { class: "btn", onclick: closeDialog }, "Cancel"),
      h("button", { class: "btn primary", onclick: async () => {
        try { await api("PUT", "/api/open-questions", { markdown: ta.value }); closeDialog(); loadQuestions(); } catch (e) { fail(e); }
      } }, "Save")),
  ], "wide");
}

/* ------------------------------------------------------------------ settings */
const DAY_NAMES = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"];

function timezoneSelect(value) {
  const zones = Intl.supportedValuesOf ? Intl.supportedValuesOf("timeZone") : [value];
  if (!zones.includes(value)) zones.unshift(value);
  return h("select", {}, zones.map((z) => h("option", { value: z, selected: z === value ? true : undefined }, z.replace(/_/g, " "))));
}

function calendarHelp() {
  return h("details", { class: "small" }, h("summary", { class: "muted", style: "cursor:pointer" }, "Where do I find this link?"),
    h("ol", { class: "steps-help" },
      h("li", {}, h("strong", {}, "Google: "), "Settings → your calendar → Integrate calendar → Secret address in iCal format."),
      h("li", {}, h("strong", {}, "Apple: "), "right-click the calendar → Share Calendar → Public Calendar."),
      h("li", {}, h("strong", {}, "Outlook: "), "Settings → Calendar → Shared calendars → Publish a calendar.")),
    h("p", { class: "muted small" }, "Keep the link private. It stays on this computer."));
}

function calendarFields(cfg, onTest) {
  const url = h("input", { type: "url", placeholder: "https://calendar.google.com/calendar/ical/…/basic.ics" });
  url.value = cfg.calendar.icsUrl;
  const filter = h("input", { type: "text", placeholder: "Optional, like “tutoring”" });
  filter.value = cfg.calendar.filter;
  const result = h("div", { class: "test-result" });
  const test = h("button", { class: "btn", onclick: async () => {
    result.textContent = "Checking…";
    try {
      const r = await api("POST", "/api/calendar/test", { icsUrl: url.value, filter: filter.value });
      if (!r.ok) { fill(result, h("span", { style: "color:var(--pen)" }, r.error)); return; }
      fill(result, 
        h("div", {}, `Found ${r.total} event${r.total === 1 ? "" : "s"} in the next 8 days${filter.value ? `, ${r.kept} matching the filter` : ""}.`),
        r.sample.length ? h("ul", {}, r.sample.map((s) => h("li", {}, `${s.summary}`,
          h("span", { class: "muted" }, s.student ? ` (student: ${s.student})` : " (no matching student yet)")))) : null);
      onTest && onTest(r);
    } catch (e) { result.textContent = e.message; }
  } }, "Test link");
  return { url, filter, el: h("div", { class: "fields" },
    h("div", { class: "field full" }, h("label", {}, "Calendar link (iCal / ICS)"), url, calendarHelp()),
    h("div", { class: "field" }, h("label", {}, "Only events containing"), filter),
    h("div", { class: "field", style: "justify-content:flex-end;align-items:flex-start" }, test),
    h("div", { class: "field full" }, result)) };
}

function checksList(checks) {
  const icon = { ok: "✓", warn: "!", fail: "✗" };
  return h("ul", { class: "checks" }, checks.map((c) => h("li", { class: c.status },
    h("span", { class: "ic" }, icon[c.status]),
    h("div", {}, h("div", { class: "lb" }, c.label), h("div", { class: "dt" }, c.detail),
      c.status !== "ok" && c.fix ? h("div", { class: "fx", title: "Copy this into Terminal" }, c.fix) : null))));
}

async function renderSettings() {
  const cfg = JSON.parse(JSON.stringify(S.state.config));
  const box = $("#settings-body");
  const name = h("input", { type: "text" });
  name.value = cfg.tutorName;
  const tzSel = timezoneSelect(cfg.timezone);
  const cal = calendarFields(cfg);
  const apOn = h("input", { type: "checkbox", checked: cfg.autoPrep.enabled ? true : undefined });
  const apTime = h("input", { type: "time", value: cfg.autoPrep.time });
  const apOnly = h("input", { type: "checkbox", checked: cfg.autoPrep.onlyWhenSessions ? true : undefined });
  const dayBoxes = DAY_NAMES.map((d, i) => h("label", {}, h("input", { type: "checkbox", value: i, checked: cfg.autoPrep.days.includes(i) ? true : undefined }), d));
  const model = h("select", {},
    [["", "Default"], ["opus", "Opus (best quality)"], ["sonnet", "Sonnet (lighter on usage)"]]
      .map(([v, l]) => h("option", { value: v, selected: cfg.model === v ? true : undefined }, l)),
    cfg.model && !["opus", "sonnet"].includes(cfg.model) ? h("option", { value: cfg.model, selected: true }, cfg.model) : null);
  const engine = h("select", {},
    h("option", { value: "auto", selected: cfg.engine !== "offline" ? true : undefined }, "Whenever it can be reached"),
    h("option", { value: "offline", selected: cfg.engine === "offline" ? true : undefined }, "Never (this computer only)"));
  const shell = h("select", {},
    h("option", { value: "standard", selected: cfg.shellAccess !== "full" ? true : undefined }, "Standard (Python and files)"),
    h("option", { value: "full", selected: cfg.shellAccess === "full" ? true : undefined }, "Full (any command)"));
  const modelBox = h("div", {}, h("p", { class: "muted small" }, "Looking…"));
  const checksBox = h("div", {}, h("p", { class: "muted small" }, "Checking…"));
  const runChecks = async (full) => {
    fill(checksBox, h("p", { class: "muted small" }, full ? "Compiling a test worksheet…" : "Checking…"));
    try { fill(checksBox, checksList((await api("GET", `/api/doctor?${full ? "full" : "fresh"}=true`)).checks)); }
    catch (e) { fill(checksBox, h("p", { class: "msg-error" }, e.message)); }
  };
  const save = async () => {
    const body = {
      tutorName: name.value.trim(), timezone: tzSel.value,
      calendar: { ...cfg.calendar, icsUrl: cal.url.value.trim(), filter: cal.filter.value },
      autoPrep: { enabled: apOn.checked, time: apTime.value || "06:30", onlyWhenSessions: apOnly.checked,
        days: dayBoxes.map((l) => l.querySelector("input")).filter((i) => i.checked).map((i) => Number(i.value)) },
      model: model.value, engine: engine.value, shellAccess: shell.value,
    };
    try { await api("PUT", "/api/config", body); await loadState(); toast("Saved"); } catch (e) { fail(e); }
  };
  fill(box, 
    h("div", { class: "page-head" }, h("div", {}, h("h1", {}, "Settings"), h("p", { class: "lede small" }, S.state.workspace)),
      h("button", { class: "btn", onclick: () => api("POST", "/api/reveal", {}).catch(fail) }, "Show folder")),
    S.state.specUpdate ? h("div", { class: "card" }, h("h2", {}, "New agent rules available"),
      h("p", { class: "muted" }, "You've edited CLAUDE.md, so the new version is in CLAUDE.md.new."),
      h("button", { class: "btn danger", onclick: async () => {
        if (!confirm("Replace your CLAUDE.md with the new version? Your edits will be lost.")) return;
        try { await api("POST", "/api/workspace/sync", { forceSpec: true }); await loadState(); renderSettings(); toast("CLAUDE.md replaced"); } catch (e) { fail(e); }
      } }, "Use the new CLAUDE.md")) : null,
    h("div", { class: "card" }, h("h2", {}, "You"),
      h("div", { class: "fields" },
        h("div", { class: "field" }, h("label", {}, "Your name"), name),
        h("div", { class: "field" }, h("label", {}, "Timezone"), tzSel))),
    h("div", { class: "card" }, h("h2", {}, "Calendar"), h("p", { class: "muted" }, "Your sessions come from here."), cal.el),
    h("div", { class: "card" }, h("h2", {}, "Daily prep"),
      h("p", { class: "muted" }, "Preps the day's sessions on its own, even if your computer was asleep."),
      h("div", { class: "fields" },
        h("div", { class: "field full" }, h("label", { class: "toggle" }, apOn, "Prep automatically")),
        h("div", { class: "field" }, h("label", {}, "At"), apTime),
        h("div", { class: "field" }, h("span", { class: "lbl" }, "On"), h("div", { class: "days-pick" }, dayBoxes)),
        h("div", { class: "field full" }, h("label", { class: "toggle" }, apOnly, "Skip days with no sessions")))),
    h("div", { class: "card" }, h("h2", {}, "Claude"),
      h("p", { class: "muted" }, "Runs on your own Claude account. When it can't be reached, this computer does the work."),
      h("div", { class: "fields" },
        h("div", { class: "field full" }, h("label", {}, "Use Claude"), engine),
        h("div", { class: "field" }, h("label", {}, "Model"), model),
        h("div", { class: "field" }, h("label", {}, "Shell access"), shell))),
    h("div", { class: "editor-actions", style: "position:static;background:none;padding:0 0 18px" }, h("button", { class: "btn primary", onclick: save }, "Save settings")),
    h("div", { class: "card" }, h("h2", {}, "Local model"),
      h("p", { class: "muted" }, "Optional. Without Claude, it reads requests the app can't and writes new problems. It runs on this computer, so nothing leaves it."), modelBox),
    h("div", { class: "card" }, h("div", { class: "side-head" }, h("h2", {}, "Health check"),
      h("span", { style: "display:flex;gap:16px" }, h("button", { class: "link", onclick: () => runChecks(false) }, "Check again"),
        h("button", { class: "link", onclick: () => runChecks(true) }, "Test a worksheet"))), checksBox));
  runChecks(false);
  paintModel(modelBox);
}

/* Settings → Local model: pick, download and test the Ollama model that helps without Claude. */
const gb = (n) => `${(n / 1e9).toFixed(1)} GB`;
async function paintModel(box) {
  let st;
  try { st = await api("GET", "/api/model"); } catch (e) { fill(box, h("p", { class: "msg-error" }, e.message)); return; }
  const again = () => { if (box.isConnected) paintModel(box); };
  const act = async (path, body) => { try { await api("POST", path, body || {}); } catch (e) { fail(e); } again(); };
  if (!st.installed) {
    fill(box, h("p", {}, "It needs Ollama, a free app that runs models. ", h("a", { href: "https://ollama.com/download", target: "_blank", rel: "noopener" }, "Get Ollama"), ", open it once, then ",
      h("button", { class: "link", onclick: again }, "check again"), "."));
    return;
  }
  if (!st.running) { fill(box, h("button", { class: "btn", onclick: () => act("/api/model/start") }, "Start Ollama")); return; }
  const pick = h("select", { onchange: async () => {
    try { S.state.config = await api("PUT", "/api/config", { localModel: pick.value }); toast(pick.value ? `Using ${pick.value}` : "No local model"); } catch (e) { fail(e); }
    again();
  } }, h("option", { value: "" }, "None"),
    st.models.map((m) => h("option", { value: m.name, selected: m.name === st.chosen ? true : undefined }, `${m.name} (${m.gb} GB)`)),
    st.chosen && !st.ready ? h("option", { value: st.chosen, selected: true }, `${st.chosen} (not downloaded)`) : null);
  const d = st.download, busy = d.state === "running", testing = st.test.state === "running";
  const offers = st.offers.filter((o) => !o.have);
  const get = async (o) => {
    try {
      const r = await api("GET", `/api/model/size?name=${encodeURIComponent(o.name)}`);
      if (!confirm(`Download ${o.name}?\n\n${r.bytes ? gb(r.bytes) : "I couldn't look up its size, but it's several gigabytes"}. This computer has ${gb(r.free)} free.`)) return;
    } catch (e) { fail(e); return; }
    act("/api/model/download", { name: o.name });
  };
  fill(box,
    h("div", { class: "fields" }, h("div", { class: "field full" }, h("label", {}, "Use"), pick)),
    busy ? h("div", { class: "model-row" }, h("div", {}, h("strong", {}, `Downloading ${d.name}`),
        h("progress", { max: d.total || 1, value: d.done }), h("div", { class: "muted small" }, d.total ? `${gb(d.done)} of ${gb(d.total)}` : "Starting…")),
      h("button", { class: "link danger", onclick: () => act("/api/model/download/stop") }, "Stop")) : null,
    d.state === "error" ? h("p", { class: "msg-error" }, `The download didn't finish: ${d.error}`) : null,
    !busy && offers.length ? h("details", { class: "small", open: st.models.length ? undefined : true }, h("summary", { class: "muted", style: "cursor:pointer" }, `Models worth getting (this computer has ${st.memoryGb} GB of memory)`),
      offers.map((o) => h("div", { class: "model-row" }, h("div", {}, h("strong", {}, o.name), o.suggested ? h("span", { class: "tag" }, "suggested") : null, h("div", { class: "muted small" }, o.about)),
        h("button", { class: "btn small", onclick: () => get(o) }, "Download")))) : null,
    st.ready ? h("div", { class: "model-row" }, h("div", { class: "muted small" }, testing ? st.test.say : st.test.text || "Try it on made-up requests. It takes 5 to 15 minutes; keep the computer open."),
      testing ? null : h("button", { class: "link", onclick: () => act("/api/model/test") }, st.test.text ? "Test again" : "Test it")) : null);
  if (busy || testing) setTimeout(again, 1500);
}

/* ------------------------------------------------------------------ first-run setup (one screen) */
function openSetup() {
  // Everything else (Claude Code, LaTeX, importing an old folder, start at login) was
  // done by `tutor setup` in the terminal. This screen asks only what it couldn't know.
  const cfg = JSON.parse(JSON.stringify(S.state.config));
  const name = h("input", { type: "text", placeholder: "Your name" });
  name.value = cfg.tutorName || S.state.suggestedName || "";
  const browserTz = Intl.DateTimeFormat().resolvedOptions().timeZone;
  const tzSel = timezoneSelect(cfg.tutorName ? cfg.timezone : browserTz || cfg.timezone);
  const cal = calendarFields(cfg);
  const autoOn = h("input", { type: "checkbox", checked: true });
  const autoTime = h("input", { type: "time", value: cfg.autoPrep.time || "06:30", style: "width:auto" });
  const importPath = h("input", { type: "text", placeholder: "/Users/you/Claude/Projects/my-tutoring-folder" });
  const importOut = h("div", { class: "test-result" });
  const importBox = students().length ? null : h("details", { class: "small", style: "margin-top:14px" },
    h("summary", { class: "muted", style: "cursor:pointer" }, "Import an existing tutoring folder"),
    h("div", { class: "fields", style: "margin-top:10px" },
      h("div", { class: "field full" }, h("p", { class: "help" }, "A folder with CLAUDE.md and roster.json. It's copied, not moved."), importPath),
      h("div", { class: "field full" }, h("button", { class: "btn small", onclick: async () => {
        importOut.textContent = "Copying… (textbooks can take a minute)";
        try {
          const r = await api("POST", "/api/setup/import", { path: importPath.value.trim(), withMaterial: true });
          fill(importOut, h("ul", {}, r.notes.map((n) => h("li", {}, n))));
          await loadState();
        } catch (e) { fill(importOut, h("span", { style: "color:var(--pen)" }, e.message)); }
      } }, "Import"), importOut)));
  const done = h("button", { class: "btn primary", onclick: async () => {
    if (!name.value.trim()) return toast("Add your name.", true);
    done.disabled = true;
    try {
      await api("PUT", "/api/config", {
        tutorName: name.value.trim(), timezone: tzSel.value,
        calendar: { ...cfg.calendar, icsUrl: cal.url.value.trim(), filter: cal.filter.value },
        autoPrep: { ...cfg.autoPrep, enabled: autoOn.checked, time: autoTime.value || "06:30" },
        setupComplete: true,
      });
      closeDialog();
      await loadState();
      renderThread();
      toast("You're all set");
    } catch (e) { fail(e); done.disabled = false; }
  } }, "Finish setup");
  const dlg = openDialog([
    h("h2", {}, "Welcome to TutorAssist"),
    h("p", { class: "sub" }, "A few details and you're ready."),
    h("div", { class: "fields" },
      h("div", { class: "field" }, h("label", {}, "Your name"), name),
      h("div", { class: "field" }, h("label", {}, "Timezone"), tzSel)),
    h("div", { style: "margin-top:16px" }, cal.el),
    h("label", { class: "toggle", style: "margin-top:4px" }, autoOn, "Prep each morning at ", autoTime),
    importBox,
    h("div", { class: "dialog-actions" }, done),
  ], "wide");
  dlg.classList.add("setup");
}

/* ------------------------------------------------------------------ health banner */
async function checkHealth() {
  let checks = [];
  try { checks = (await api("GET", "/api/doctor")).checks; } catch { return; }
  const bad = checks.filter((c) => c.status === "fail" && !["calendar"].includes(c.id));
  const box = $("#health");
  if (!bad.length) { box.hidden = true; return; }
  box.hidden = false;
  fill(box, h("strong", {}, "Prep can't run yet. "),
    bad.map((c) => h("span", { class: "issue" }, `${c.label}: ${c.detail} `, c.fix ? h("code", {}, c.fix) : null)),
    h("span", { class: "muted" }, " Run that in Terminal, then reload."));
}

/* ------------------------------------------------------------------ boot */
function wire() {
  $$(".tabs button").forEach((b) => b.addEventListener("click", () => show(b.dataset.view)));
  $("#btn-prep-today").addEventListener("click", () => startPrep(todayISO()));
  // With a student open, feedback is for them and the session on screen.
  $("#btn-side").addEventListener("click", () => setLayout("side", false));
  $("#pull-side").addEventListener("click", () => setLayout("side", true));
  $("#btn-top").addEventListener("click", () => setLayout("top", false));
  $("#pull-top").addEventListener("click", () => setLayout("top", true));
  wireFullScreen();
  $("#btn-feedback").addEventListener("click", () => openFeedback(S.focus?.student, S.focus?.date || undefined));
  $("#btn-refresh-cal").addEventListener("click", async (e) => {
    const b = e.currentTarget;
    b.classList.remove("spin"); void b.offsetWidth; b.classList.add("spin");
    try { S.state.schedule = await api("POST", "/api/schedule/refresh"); renderSchedule(); if (!S.conv) renderThread(); } catch (err) { fail(err); }
  });
  window.addEventListener("resize", moveNavHl);
  // The browser knows first when Wi-Fi drops or returns; have the server look again.
  for (const ev of ["online", "offline"]) window.addEventListener(ev, () => setTimeout(() =>
    api("GET", "/api/online").then(() => loadState()).catch(() => {}), 1200));
  document.fonts?.ready.then(moveNavHl);
  $("#btn-add-session").addEventListener("click", openAddSession);
  $("#btn-new-conv").addEventListener("click", () => newConversation());
  $("#viewer-close").addEventListener("click", closeViewer);
  $("#btn-add-student").addEventListener("click", newStudent);
  $("#btn-new-map").addEventListener("click", () => openSyllabus());
  $("#btn-edit-oq").addEventListener("click", editQuestions);
  $("#mat-filter").addEventListener("change", loadMaterials);
  $("#tb-input").addEventListener("change", async (e) => {
    const files = [...e.target.files];
    e.target.value = "";
    if (!files.length) return;
    toast(`Uploading ${files.length} book${files.length > 1 ? "s" : ""}…`);
    try { await upload("/api/library/upload", files); toast("Uploaded. Indexing now"); loadLibrary(); } catch (err) { fail(err); }
  });
  $("#overlay").addEventListener("click", (e) => { if (e.target.id === "overlay" && !$("#overlay .setup")) closeDialog(); });
  document.addEventListener("keydown", (e) => {
    if (e.key !== "Escape") return;
    if (!$("#overlay").hidden) { if (!$("#overlay .setup")) closeDialog(); }
    else if ($(".menu")) return;  // the menu closes itself
    else if (S.viewer?.full) setFull(false);  // first Escape leaves full screen, the next closes the viewer
    else if (S.viewer) closeViewer();
  });
  window.addEventListener("beforeunload", (e) => { if (S.dirty) { e.preventDefault(); e.returnValue = ""; } });
  wireComposer();
}

(async function boot() {
  // Restore a hidden header/sidebar without animating it on page load.
  document.body.classList.add("preload");
  loadLayout();
  applyLayout();
  requestAnimationFrame(() => requestAnimationFrame(() => document.body.classList.remove("preload")));
  wire();
  moveNavHl();
  try {
    await loadState();
  } catch (e) {
    fill(document.body, h("div", { class: "empty" }, "Can't reach TutorAssist. Is `tutor` still running?"));
    return;
  }
  const f = restoreFocus();
  if (f) selectStudent(f.student, f.date); else renderThread();
  connectEvents();
  api("GET", "/api/online").then((r) => { if (r.online !== S.state.online) loadState(); }).catch(() => {});
  loadQuestions();
  checkHealth();
  api("GET", "/api/library").then((r) => (S.library = r)).catch(() => {});
  const initial = location.hash.slice(1);
  if (["students", "maps", "materials", "library", "questions", "settings"].includes(initial)) show(initial);
  setInterval(() => { if (S.view === "desk") renderSchedule(); }, 60000);
})();
