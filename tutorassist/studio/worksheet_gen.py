#!/usr/bin/env python3
"""
worksheet_gen.py — Worksheet Studio text format -> typeset PDF via LaTeX.

This is a line-for-line port of the Model parser in
https://github.com/homiejhan/pdfgenerator (js/app.js), re-targeted at a real
LaTeX toolchain (pdflatex) instead of the browser/KaTeX/html2canvas/jsPDF
pipeline the website uses. Anything that parses correctly on the website
parses identically here, and since KaTeX's supported math subset is itself a
subset of real LaTeX, $...$ / $$...$$ math spans pass through to pdflatex
almost verbatim.

Usage:
    python3 worksheet_gen.py input.txt -o my_worksheet --spacing standard
    python3 worksheet_gen.py input.txt --density relaxed --part-spacing standard

Output:
    <slug>.pdf   (and intermediate <slug>.tex / .aux / .log next to it)
"""

# Vendored into TutorAssist from the worksheet-studio-pdf skill by
# scripts/vendor_skills.py (with its patches). Edit the skill, then re-vendor.
import argparse
import math
import re
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

# =====================================================================
# MODEL — parser (port of Model.parse in js/app.js)
# =====================================================================

PROBLEM_RE = re.compile(
    r"^\s*([*\u2605\u22C6]\s*)?(Problem|Question|Q|#|Section|Part|Lesson)?\s*(\d+)\s*[.):]\s*(.*)$",
    re.IGNORECASE,
)
# "Section 1." / "Part 1." / "Lesson 1." are LaTeX-only aliases of "Problem 1.": they parse
# the same and print their own word in the header (lesson files in a textbook database use
# them). [settings marker: ...] overrides the printed word for the whole document.
ANSWER_HEADER_RE = re.compile(
    r"^\s*(answer\s*key|answers|solutions?)\s*:?\s*$", re.IGNORECASE
)


# [grid 4] / [columns 3] ... [/grid] / [/columns] — compact layouts for short
# problems (LaTeX-only extension). Options after the number: boxed | plain
# (grid), rule | norule (columns), space: none|compact|standard|large.
LAYOUT_OPEN_RE = re.compile(
    r"^\s*\[\s*(grid|columns|column|cols)\s*[:=]?\s*(\d+)\s*[,;]?\s*([^\]]*)\]\s*$", re.IGNORECASE
)
LAYOUT_CLOSE_RE = re.compile(r"^\s*\[/\s*(grid|columns|column|cols)\s*\]\s*$", re.IGNORECASE)


# ---------------------------------------------------------------------
# Formatting + spacing extensions (LaTeX-only; the website shows these
# lines as plain text)
# ---------------------------------------------------------------------

# [box] / [box: Key idea] / [box gold: Watch the signs] ... [/box]
BOX_OPEN_RE = re.compile(r"^\s*\[\s*box\b\s*([^\]]*)\]\s*$", re.IGNORECASE)
BOX_CLOSE_RE = re.compile(r"^\s*\[/\s*box\s*\]\s*$", re.IGNORECASE)
# "> text" lines -> a quick untitled callout box
QUOTE_RE = re.compile(r"^\s*>(?:\s+(.*)|\s*)$")
# (1) text  -> numbered step with a navy badge;  Step 1. text -> "Step 1." label
STEP_RE = re.compile(r"^\s*\((\d{1,2})\)\s+(.*)$")
STEPWORD_RE = re.compile(r"^\s*(step\s+\d{1,2})\s*[.):]\s+(.*)$", re.IGNORECASE)
# - text  /  • text  -> bullet
BULLET_RE = re.compile(r"^\s*[-•]\s+(.*)$")
# ## Heading  -> navy sub-heading inside a problem (### for a smaller one)
HEADING_RE = re.compile(r"^\s*(#{2,3})\s+(.+?)\s*$")
# an indented line (2+ spaces or a tab) right under a list item continues it on a new line
CONT_RE = re.compile(r"^(?: {2,}|\t)\s*\S")
# a paragraph that opens with a bold run-in label (**Example A.** ...) gets
# extra space above it and is kept with what follows
LEAD_RE = re.compile(r"^\s*\*\*[^*]+?\*\*")
# a problem whose first line is only bold text uses it as a title on the header line
TITLE_LINE_RE = re.compile(r"^\s*\*\*([^*]+)\*\*\s*$")

# spacing directives (each on its own line)
SPACE_RE = re.compile(r"^\s*\[\s*(?:space|vspace|gap)\b\s*[:=]?\s*([^\]]*)\]\s*$", re.IGNORECASE)
WORKSPACE_RE = re.compile(r"^\s*\[\s*workspace\b\s*[:=]?\s*([^\]]*)\]\s*$", re.IGNORECASE)
LINES_RE = re.compile(r"^\s*\[\s*(?:lines|writing\s*lines)\s*[:=]?\s*(\d{1,2})\s*\]\s*$", re.IGNORECASE)
NEWPAGE_RE = re.compile(r"^\s*\[\s*(?:new\s*page|page\s*break)\s*\]\s*$", re.IGNORECASE)
RULE_RE = re.compile(r"^\s*(?:\[\s*(?:rule|hr|divider)\s*\]|-{3,})\s*$", re.IGNORECASE)
SETTINGS_RE = re.compile(r"^\s*\[\s*(?:settings|style)\b\s*[:=]?\s*([^\]]*)\]\s*$", re.IGNORECASE)
# [meta id: A1.9.4, map: algebra-1, ced: 2.5] — machine-readable metadata about the
# document (database lessons use it). Never rendered; parse_worksheet returns it as
# data["meta"] so other tools can index the file.
META_RE = re.compile(r"^\s*\[\s*meta\b\s*[:=]?\s*([^\]]*)\]\s*$", re.IGNORECASE)

SPACING_MAP = {
    "none": "0in",
    "compact": "0.4in",
    "standard": "0.9in",
    "large": "1.6in",
    "xlarge": "2.4in",
}
_SPACE_ALIASES = {"0": "none", "off": "none", "small": "compact", "medium": "standard",
                  "default": "standard", "big": "large", "huge": "xlarge", "x-large": "xlarge"}

# --density presets: line spacing, paragraph gap, gap above labeled
# paragraphs/headings, list-item gap, gap around boxes, gap between problems.
DENSITY_PRESETS = {
    "compact":  dict(spread="1.0",  parskip="3pt",  lead="2pt",  item="1pt", box="4pt",
                     problem="6pt plus 2pt minus 2pt"),
    "normal":   dict(spread="1.0",  parskip="6pt",  lead="6pt",  item="3pt", box="8pt",
                     problem="12pt plus 4pt minus 4pt"),
    "relaxed":  dict(spread="1.1",  parskip="8pt",  lead="10pt", item="4pt", box="11pt",
                     problem="20pt plus 4pt minus 4pt"),
    "spacious": dict(spread="1.2",  parskip="11pt", lead="14pt", item="6pt", box="14pt",
                     problem="28pt plus 6pt minus 4pt"),
}
_DENSITY_ALIASES = {"tight": "compact", "default": "normal", "standard": "normal",
                    "airy": "relaxed", "loose": "relaxed", "roomy": "spacious"}

_LEN_RE = re.compile(r"^(-?\d*\.?\d+)\s*(in|cm|mm|pt|em|ex)?$", re.IGNORECASE)
_PER_IN = {"in": 1.0, "cm": 1 / 2.54, "mm": 1 / 25.4, "pt": 1 / 72.27,
           "em": 11 / 72.27, "ex": 5 / 72.27}


def _parse_space(val: str, what: str, default: str = "standard") -> str:
    """'large' / 'small' / '1.2in' / '2cm' / '-6pt' / '' -> a LaTeX length."""
    v = (val or "").strip().lower()
    if not v:
        v = default
    v = _SPACE_ALIASES.get(v, v)
    if v in SPACING_MAP:
        return SPACING_MAP[v]
    m = _LEN_RE.match(v)
    if m:
        return f"{m.group(1)}{(m.group(2) or 'in').lower()}"
    raise WorksheetError(
        f"{what}: can't read '{val.strip()}' — use none, compact, standard, large, "
        f"xlarge, or a length like 0.5in / 2cm / 12pt")


def _len_in(length: str) -> float:
    m = _LEN_RE.match(length.strip())
    return float(m.group(1)) * _PER_IN[(m.group(2) or "in").lower()] if m else 0.0


def _norm_density(val: str, what: str = "density") -> str:
    v = _DENSITY_ALIASES.get(val.strip().lower(), val.strip().lower())
    if v not in DENSITY_PRESETS:
        raise WorksheetError(f"{what}: '{val}' is not one of compact, normal, relaxed, spacious")
    return v


def _parse_settings(s: str) -> dict:
    """'[settings density: relaxed, spacing: compact, part-spacing: standard]'."""
    out = {}
    for part in re.split(r"[,;]", s):
        if not part.strip():
            continue
        m = re.match(r"\s*([A-Za-z][A-Za-z \-_]*?)\s*[:=]\s*(\S.*?)\s*$", part)
        if not m:
            raise WorksheetError(
                f"[settings]: can't read '{part.strip()}' (write key: value, e.g. density: relaxed)")
        key = re.sub(r"[\s_\-]+", "", m.group(1).lower())
        val = m.group(2).strip()
        if key in ("density", "leading"):
            out["density"] = _norm_density(val, "[settings] density")
        elif key in ("spacing", "workspace"):
            out["spacing"] = _parse_space(val, "[settings] spacing")
        elif key in ("partspacing", "partspace", "parts", "subpartspacing", "partworkspace"):
            out["part_spacing"] = _parse_space(val, "[settings] part-spacing")
        elif key in ("nameline", "namedate", "namefield", "names"):
            out["nameline"] = _on_off(val, "[settings] nameline")
        elif key in ("keep", "keeptogether", "samepage"):
            # keep: off lets every problem flow across pages like running text (for
            # lesson/textbook documents); default on keeps each problem on one page when it fits
            out["keep"] = _on_off(val, "[settings] keep")
        elif key in ("marker", "label", "problemlabel", "problemword"):
            # the word printed before each problem number: Problem (default), Section,
            # Part, Lesson, Question, Exercise, ... or none / off for a bare number
            w = val.strip().rstrip(".")
            if w.lower() in ("none", "off", "bare", "number"):
                w = ""
            elif not re.fullmatch(r"[A-Za-z][A-Za-z \-]{0,20}", w):
                raise WorksheetError(f"[settings] marker: '{val}' should be one word like Section or Part")
            out["marker"] = w
        else:
            raise WorksheetError(
                f"[settings]: unknown key '{m.group(1).strip()}' (density, spacing, part-spacing, marker, nameline, keep)")
    return out


def _parse_meta(s: str) -> dict:
    """'[meta id: A1.9.4, map: algebra-1, sources: Holt-A1 §7-4; Jacobs-EA Ch. 10 L. 7]'
    -> {'id': 'A1.9.4', 'map': 'algebra-1', 'sources': 'Holt-A1 §7-4; Jacobs-EA Ch. 10 L. 7'}.
    Commas separate keys; a value may hold semicolons, and a "double-quoted" value may
    hold commas (title: "Discounts, Markups, and Tips")."""
    out = {}
    parts, buf, quote = [], [], False  # split on commas outside "double quotes"
    for c in s:
        if c == '"':
            quote = not quote
        if c == "," and not quote:
            parts.append("".join(buf))
            buf = []
        else:
            buf.append(c)
    parts.append("".join(buf))
    if quote:
        raise WorksheetError(f"[meta]: a quoted value is missing its closing quote in '{s.strip()}'")
    for part in parts:
        m = re.match(r"\s*([A-Za-z][A-Za-z0-9 _\-]*?)\s*[:=]\s*(.*?)\s*$", part)
        if m:
            val = m.group(2)
            if len(val) >= 2 and val[0] == val[-1] == '"':
                val = val[1:-1]  # title: "Discounts, Markups, and Tips"
            out[re.sub(r"[\s\-]+", "_", m.group(1).lower())] = val
        elif part.strip():
            raise WorksheetError(f"[meta]: can't read '{part.strip()}' (write key: value)")
    return out


def _is_directive(line: str) -> bool:
    return bool(SPACE_RE.match(line) or WORKSPACE_RE.match(line) or LINES_RE.match(line)
                or NEWPAGE_RE.match(line) or SETTINGS_RE.match(line) or META_RE.match(line))


def _parse_layout(m, ident: int):
    kind = "grid" if m.group(1).lower() == "grid" else "columns"
    n = int(m.group(2))
    if not 1 <= n <= 4:
        raise WorksheetError(f"[{m.group(1)} {n}]: use 1 to 4 columns (4 max)")
    lay = {"kind": kind, "n": n, "boxed": True, "rule": True, "space": None, "id": ident}
    opts = m.group(3).strip()
    sm = re.search(r"\b(?:space|workspace)\s*[:=]?\s*(none|compact|standard|large)\b", opts, re.I)
    if sm:
        lay["space"] = sm.group(1).lower()
        opts = opts[: sm.start()] + opts[sm.end():]
    for w in re.split(r"[\s,;]+", opts.lower()):
        if not w:
            continue
        if w in ("plain", "noborder", "noborders", "unboxed"):
            lay["boxed"] = False
        elif w in ("boxed", "border", "borders", "lines"):
            lay["boxed"] = True
        elif w in ("norule", "nolines"):
            lay["rule"] = False
        elif w == "rule":
            lay["rule"] = True
        else:
            raise WorksheetError(
                f"[{m.group(1)} {n}]: unknown option '{w}' (boxed, plain, rule, norule, "
                f"space: none|compact|standard|large)")
    if kind == "columns" and n == 1:
        return None  # [columns 1] = back to the normal one-column layout
    return lay


def parse_worksheet(text: str) -> dict:
    """Parse Worksheet Studio source text into
    {title, subtitle, problems: [...], answers: [...]}.

    Each problem/answer dict is {num, star, lines: [raw str, ...]}.
    This mirrors Model.parse exactly, including its quirks (e.g. a line
    that "looks like" a problem marker before a title has been set is
    consumed as the title itself, and stray head-section lines once both
    title and subtitle are set are silently dropped) — fidelity to the
    website's parser is the whole point, so nothing here is "improved".
    """
    lines = text.splitlines()
    title = None
    subtitle = None
    mode = "head"  # head -> problems -> (answers once header seen)
    current = None
    problems = []
    answers = []

    def close():
        nonlocal current
        if current is not None:
            (answers if current["isAnswer"] else problems).append(current)
        current = None

    in_block = None  # the close-tag regex of the [graph]/[figure] block we're inside
    box_depth = 0    # >0 while inside [box] ... [/box] (boxes may nest)
    layout = None    # current [grid N] / [columns N] layout (None = normal)
    layout_count = 0
    settings = {}
    meta = {}
    for raw in lines:
        # [meta ...] is metadata for tools, wherever it sits; it never renders
        mm = META_RE.match(raw)
        if mm and in_block is None and not box_depth:
            meta.update(_parse_meta(mm.group(1)))
            continue
        # Lines inside a [graph]/[figure] block belong to the current problem
        # verbatim, even if one happens to look like "2." or "Answers".
        if in_block is not None:
            if current is not None:
                current["lines"].append(raw)
            if in_block.match(raw):
                in_block = None
            continue
        # Same for [box] ... [/box]: a "1." or "Answers" line inside a box is box text.
        if box_depth:
            if current is not None:
                current["lines"].append(raw)
            if BOX_OPEN_RE.match(raw):
                box_depth += 1
            elif BOX_CLOSE_RE.match(raw):
                box_depth -= 1
            continue

        # [settings ...] before the first problem sets worksheet-wide spacing;
        # other spacing directives there are ignored (never become the subtitle).
        if mode == "head":
            sm = SETTINGS_RE.match(raw)
            if sm:
                settings.update(_parse_settings(sm.group(1)))
                continue
            if title and _is_directive(raw):
                continue

        lo, lc = LAYOUT_OPEN_RE.match(raw), LAYOUT_CLOSE_RE.match(raw)
        if lo or lc:
            close()
            if mode == "head" and title:
                mode = "problems"
            layout = None
            if lo:
                layout_count += 1
                layout = _parse_layout(lo, layout_count)
            continue

        if ANSWER_HEADER_RE.match(raw):
            close()
            mode = "answers"
            layout = None
            continue

        m = PROBLEM_RE.match(raw)

        if mode == "head":
            if m and title:
                mode = "problems"
            elif raw.strip():
                if title is None:
                    title = raw.strip()
                else:
                    if subtitle is None:
                        subtitle = raw.strip()
                continue
            else:
                continue

        if m:
            close()
            body = m.group(4).strip()
            word = (m.group(2) or "").strip()
            current = {
                "num": int(m.group(3)),
                "star": bool(m.group(1)),
                "lines": [m.group(4)] if body else [],
                "isAnswer": mode == "answers",
                "layout": layout,
                "word": word.capitalize() if word.lower() in ("section", "part", "lesson") else "",
            }
        elif current is not None:
            current["lines"].append(raw)
            pic = _pic_block(raw)
            if pic:
                in_block = pic[1]
            elif BOX_OPEN_RE.match(raw):
                box_depth = 1

    close()
    return {
        "title": title or "Worksheet",
        "subtitle": subtitle,
        "problems": problems,
        "answers": answers,
        "settings": settings,
        "meta": meta,
    }


def slugify(title: str) -> str:
    """Filename-safe slug of a title, matching Model.slug()."""
    no_math = re.sub(r"\$[^$]*\$", "", title)
    slug = re.sub(r"[^A-Za-z0-9]+", "_", no_math).strip("_")
    return slug or "worksheet"


# =====================================================================
# VIEW — LaTeX rendering (port of View.inlineFormat / renderBody)
# =====================================================================

# Placeholder used while splitting text into math/non-math spans so an
# escaped literal dollar sign ("\$", e.g. currency) is never mistaken for
# a math delimiter. LaTeX already treats "\$" as a literal dollar sign
# natively, so text spans just restore this token straight to "\$".
DOLLAR_PLACEHOLDER = "\x00DOLLAR\x00"

# Placeholder that stands in for a fully-rendered math span while markdown
# (**bold** / *italic*) is applied to the line as a whole. Rendered math
# never contains a NUL byte, so these tokens can't collide with math output.
MATH_TOKEN_RE = re.compile(r"\x00M(\d+)\x00")

MATH_SPLIT_RE = re.compile(r"(\${1,2}[^$]*\${1,2})")
BOLD_RE = re.compile(r"\*\*(.+?)\*\*")
ITALIC_RE = re.compile(r"(^|[\s(])\*(?!\s)([^*]+?)(?<!\s)\*(?!\*)")
PART_RE = re.compile(r"^\s*\(?([a-h])[).]\s+(.*)$")
SMART_QUOTE_RE = re.compile(r'(^|[\s(\[{])"(\S[^"]*?)"(?=$|[\s.,;:!?)\]}\x00])')

_LATEX_SPECIALS = [
    ("\\", r"\textbackslash{}"),
    ("&", r"\&"),
    ("%", r"\%"),
    ("#", r"\#"),
    ("_", r"\_"),
    ("{", r"\{"),
    ("}", r"\}"),
    ("~", r"\textasciitilde{}"),
    ("^", r"\textasciicircum{}"),
]


# Unicode symbols authors type naturally; pdflatex's utf8 inputenc knows only some of
# them, so both text and math get a translation. (text form, math form)
_UNICODE_MAP = {
    "\u2713": (r"\checkmark{}", r"\checkmark"),          # ✓
    "\u2714": (r"\checkmark{}", r"\checkmark"),          # ✔
    "\u2717": (r"$\times$", r"\times"),                  # ✗
    "\u2718": (r"$\times$", r"\times"),                  # ✘
    "\u2212": (r"$-$", "-"),                              # − minus sign
    "\u00d7": (r"$\times$", r"\times"),                  # ×
    "\u00f7": (r"$\div$", r"\div"),                      # ÷
    "\u00b1": (r"$\pm$", r"\pm"),                        # ±
    "\u2264": (r"$\le$", r"\le"),                        # ≤
    "\u2265": (r"$\ge$", r"\ge"),                        # ≥
    "\u2260": (r"$\ne$", r"\ne"),                        # ≠
    "\u2248": (r"$\approx$", r"\approx"),                # ≈
    "\u221e": (r"$\infty$", r"\infty"),                  # ∞
    "\u221a": (r"$\surd$", r"\surd"),                    # √ (bare; write \sqrt{} in math)
    "\u03c0": (r"$\pi$", r"\pi"),                        # π
    "\u03b8": (r"$\theta$", r"\theta"),                  # θ
    "\u03b1": (r"$\alpha$", r"\alpha"),                  # α
    "\u03b2": (r"$\beta$", r"\beta"),                    # β
    "\u03bc": (r"$\mu$", r"\mu"),                        # μ
    "\u03c9": (r"$\omega$", r"\omega"),                  # ω
    "\u03c1": (r"$\rho$", r"\rho"),                      # ρ
    "\u03bb": (r"$\lambda$", r"\lambda"),                # λ
    "\u03c3": (r"$\sigma$", r"\sigma"),                  # σ
    "\u0394": (r"$\Delta$", r"\Delta"),                  # Δ
    "\u03a3": (r"$\Sigma$", r"\Sigma"),                  # Σ
    "\u2192": (r"$\rightarrow$", r"\rightarrow"),        # →
    "\u2190": (r"$\leftarrow$", r"\leftarrow"),          # ←
    "\u21d2": (r"$\Rightarrow$", r"\Rightarrow"),        # ⇒
    "\u2194": (r"$\leftrightarrow$", r"\leftrightarrow"),# ↔
    "\u2220": (r"$\angle$", r"\angle"),                  # ∠
    "\u25b3": (r"$\triangle$", r"\triangle"),            # △
    "\u2225": (r"$\parallel$", r"\parallel"),            # ∥
    "\u22a5": (r"$\perp$", r"\perp"),                    # ⊥
    "\u2245": (r"$\cong$", r"\cong"),                    # ≅
    "\u223c": (r"$\sim$", r"\sim"),                      # ∼
    "\u00b2": (r"\textsuperscript{2}", "^{2}"),           # ²
    "\u00b3": (r"\textsuperscript{3}", "^{3}"),           # ³
    "\u2032": (r"$'$", "'"),                              # ′ prime
    "\u2033": (r"$''$", "''"),                            # ″
    "\u00bd": (r"$\tfrac{1}{2}$", r"\tfrac{1}{2}"),      # ½
    "\u00bc": (r"$\tfrac{1}{4}$", r"\tfrac{1}{4}"),      # ¼
    "\u00be": (r"$\tfrac{3}{4}$", r"\tfrac{3}{4}"),      # ¾
    "\u2026": (r"\ldots{}", r"\ldots"),                  # …
    "\u2022": (r"\textbullet{}", r"\bullet"),            # •
    "\u00b0": (r"\textdegree{}", "^{\\circ}"),            # °
    "\u2103": (r"\textdegree{}C", "^{\\circ}\\mathrm{C}"), # ℃
    "\u2009": (r"\,", r"\,"),                            # thin space
    # superscript / subscript letters and digits (eˣ, xⁿ, x⁻¹, a₁, logₐ)
    "\u02e3": (r"\textsuperscript{x}", "^{x}"),
    "\u207f": (r"\textsuperscript{n}", "^{n}"),
    "\u207b": (r"\textsuperscript{-}", "^{-}"),
    "\u00b9": (r"\textsuperscript{1}", "^{1}"),
    "\u2070": (r"\textsuperscript{0}", "^{0}"),
    "\u2074": (r"\textsuperscript{4}", "^{4}"),
    "\u2075": (r"\textsuperscript{5}", "^{5}"),
    "\u2076": (r"\textsuperscript{6}", "^{6}"),
    "\u2077": (r"\textsuperscript{7}", "^{7}"),
    "\u2078": (r"\textsuperscript{8}", "^{8}"),
    "\u2079": (r"\textsuperscript{9}", "^{9}"),
    "\u207a": (r"\textsuperscript{+}", "^{+}"),
    "\u1d43": (r"\textsuperscript{a}", "^{a}"),
    "\u1d47": (r"\textsuperscript{b}", "^{b}"),
    "\u1d57": (r"\textsuperscript{t}", "^{t}"),
    "\u02b8": (r"\textsuperscript{y}", "^{y}"),
    "\u2080": (r"\textsubscript{0}", "_{0}"),
    "\u2081": (r"\textsubscript{1}", "_{1}"),
    "\u2082": (r"\textsubscript{2}", "_{2}"),
    "\u2083": (r"\textsubscript{3}", "_{3}"),
    "\u2084": (r"\textsubscript{4}", "_{4}"),
    "\u2085": (r"\textsubscript{5}", "_{5}"),
    "\u2086": (r"\textsubscript{6}", "_{6}"),
    "\u2087": (r"\textsubscript{7}", "_{7}"),
    "\u2088": (r"\textsubscript{8}", "_{8}"),
    "\u2089": (r"\textsubscript{9}", "_{9}"),
    "\u2090": (r"\textsubscript{a}", "_{a}"),
    "\u2099": (r"\textsubscript{n}", "_{n}"),
    "\u2093": (r"\textsubscript{x}", "_{x}"),
    "\u1d62": (r"\textsubscript{i}", "_{i}"),
    "\u2096": (r"\textsubscript{k}", "_{k}"),
    "\u00a0": ("~", "~"),                                 # no-break space
    "\u2192": (r"$\rightarrow$", r"\rightarrow"),
}


def _unicode_to_latex(s: str, math: bool) -> str:
    for ch, (txt, mth) in _UNICODE_MAP.items():
        if ch in s:
            s = s.replace(ch, mth if math else txt)
    return s


def escape_latex(s: str) -> str:
    """Escape LaTeX special characters in plain (non-math) text, and translate the
    Unicode symbols authors type (✓ − × ≤ π ° ² …) into LaTeX."""
    for char, repl in _LATEX_SPECIALS:
        s = s.replace(char, repl)
    return _unicode_to_latex(s, math=False)


def apply_markdown(s: str) -> str:
    """**bold** -> \\textbf{}, single *italic* -> \\textit{} (don't nest)."""
    s = BOLD_RE.sub(r"\\textbf{\1}", s)
    s = ITALIC_RE.sub(r"\1\\textit{\2}", s)
    return s


def inline_format(line: str) -> str:
    """Format one raw line: escape/markdown outside $...$, pass math through.

    Math spans are first swapped out for NUL-delimited placeholder tokens so
    that markdown (**bold** / *italic*) is applied to the line *as a whole*
    rather than to each text fragment in isolation. Without this, a bold or
    italic span that encloses inline math — e.g. ``**Step 1: solve $x$.**`` —
    gets sliced across the math boundary by MATH_SPLIT_RE, the ``**`` markers
    land in different fragments, and the pair never matches, so the literal
    asterisks leak into the PDF. Tokenizing keeps the markers contiguous.
    """
    protected = line.replace("\\$", DOLLAR_PLACEHOLDER)
    segments = MATH_SPLIT_RE.split(protected)

    math_store = []
    pieces = []
    for seg in segments:
        if not seg:
            continue
        if seg.startswith("$"):
            display = seg.startswith("$$")
            body = seg[2:-2] if display else seg[1:-1]
            body = _unicode_to_latex(body.replace(DOLLAR_PLACEHOLDER, r"\$"), math=True)
            rendered = rf"\(\displaystyle {body}\)" if display else f"${body}$"
            pieces.append(f"\x00M{len(math_store)}\x00")
            math_store.append(rendered)
        else:
            text = escape_latex(seg)
            text = text.replace(DOLLAR_PLACEHOLDER, r"\$")
            pieces.append(text)

    combined = apply_markdown("".join(pieces))
    # "quoted text" -> proper curly quotes (an inch mark like 5" is left alone)
    combined = SMART_QUOTE_RE.sub(r"\1``\2''", combined)
    # Restore rendered math via a function replacement so backslashes in the
    # math body are inserted literally (never treated as regex escapes).
    return MATH_TOKEN_RE.sub(lambda m: math_store[int(m.group(1))], combined)


def is_bare_display_math(line: str) -> str | None:
    """If line is *only* a $$...$$ span, return its inner LaTeX body, else None."""
    stripped = line.strip()
    protected = stripped.replace("\\$", DOLLAR_PLACEHOLDER)
    if protected.startswith("$$") and protected.endswith("$$") and len(protected) > 3:
        body = _unicode_to_latex(protected[2:-2], math=True)
        if "$" not in body:  # no unescaped, unmatched dollars inside
            return body.replace(DOLLAR_PLACEHOLDER, r"\$")
    return None


# =====================================================================
# BLOCKS — [graph]...[/graph] and | pipe | tables
#
# LaTeX-only extension of the text format (the website does not know
# these blocks). Entry points:
#     render_graph(lines)  -> TikZ/pgfplots code for one [graph] block
#     render_table(rows)   -> tabular code for one run of "| a | b |" lines
# render_body() below detects the blocks and calls these.
# =====================================================================


class WorksheetError(ValueError):
    """Bad [graph] / table source. The message names the offending line."""


GRAPH_OPEN_RE = re.compile(r"^\s*\[graph\]\s*$", re.IGNORECASE)
GRAPH_CLOSE_RE = re.compile(r"^\s*\[/graph\]\s*$", re.IGNORECASE)
TABLE_ROW_RE = re.compile(r"^\s*\|")

# TutorAssist: figures3d.py, next to this file, draws Calculus volumes ([solid] with a
# `region`), its own [graph3d] / [3d] notation, and the `region` / `slice` items of a [graph].
_X3D_REGION_RE = re.compile(r"^\s*(region|slice|strip)\b", re.IGNORECASE)
_X3D_MOD = None


def _x3d():
    global _X3D_MOD
    if _X3D_MOD is None:
        try:
            from . import figures3d as mod
        except ImportError:  # run as a plain script next to figures3d.py
            import figures3d as mod
        mod.bind(sys.modules[__name__])
        _X3D_MOD = mod
    return _X3D_MOD

# ---------------------------------------------------------------------
# Expression compiler: "2x^2 - 3x + 1", "|x - 2|", "\frac{1}{2}x", "sin x"
# ---------------------------------------------------------------------

_EXPR_FUNCS = {
    "sqrt": math.sqrt,
    "cbrt": lambda v: math.copysign(abs(v) ** (1.0 / 3.0), v),
    "abs": abs,
    "sin": math.sin,
    "cos": math.cos,
    "tan": math.tan,
    "sec": lambda v: 1.0 / math.cos(v),
    "csc": lambda v: 1.0 / math.sin(v),
    "cot": lambda v: 1.0 / math.tan(v),
    "arcsin": math.asin,
    "arccos": math.acos,
    "arctan": math.atan,
    "ln": math.log,
    "log": math.log10,
    "exp": math.exp,
    "floor": math.floor,
    "ceil": math.ceil,
}
_EXPR_CONSTS = {"pi": math.pi, "e": math.e}
_EXPR_NAMES = sorted(
    list(_EXPR_FUNCS) + list(_EXPR_CONSTS) + ["x"], key=len, reverse=True
)
_EXPR_NS = {"__builtins__": {}, **_EXPR_FUNCS, **_EXPR_CONSTS}


def _brace_group(s: str, i: int):
    """s[i] == '{' -> (inner text, index just past the matching '}')."""
    depth = 0
    for j in range(i, len(s)):
        if s[j] == "{":
            depth += 1
        elif s[j] == "}":
            depth -= 1
            if depth == 0:
                return s[i + 1 : j], j + 1
    raise WorksheetError(f"unbalanced braces in '{s}'")


def _expand_latex(s: str) -> str:
    r"""Rewrite \frac{a}{b} and \sqrt[n]{a} into plain parenthesised math."""
    out = []
    i = 0
    while i < len(s):
        m = re.match(r"\\[dt]?frac\s*(?=\{)", s[i:])
        if m:
            a, j = _brace_group(s, i + m.end())
            while j < len(s) and s[j] == " ":
                j += 1
            if j >= len(s) or s[j] != "{":
                raise WorksheetError(r"\frac needs two {...} groups")
            b, j = _brace_group(s, j)
            out.append(f"(({_expand_latex(a)})/({_expand_latex(b)}))")
            i = j
            continue
        m = re.match(r"\\sqrt\s*(?:\[([^\]]*)\])?\s*(?=\{)", s[i:])
        if m:
            a, j = _brace_group(s, i + m.end())
            a = _expand_latex(a)
            n = (m.group(1) or "").strip()
            if not n or n == "2":
                out.append(f"sqrt({a})")
            elif n == "3":
                out.append(f"cbrt({a})")
            else:
                out.append(f"(({a})^(1/({n})))")
            i = j
            continue
        out.append(s[i])
        i += 1
    return "".join(out)


def _delatex(src: str) -> str:
    s = src.replace("$", "")
    for a, b in (("\u2212", "-"), ("\u00b7", "*"), ("\u00d7", "*"), ("\u00f7", "/"),
                 ("\u03c0", "pi"), ("\u00b2", "^2"), ("\u00b3", "^3"), ("\u03b8", " theta ")):
        s = s.replace(a, b)
    s = re.sub(r"\\(?:left|right|big|Big)\b", "", s)
    s = re.sub(r"\\[,;:! ]|\\quad\b", " ", s)
    s = re.sub(r"\\(?:cdot|times)\b", "*", s)
    s = re.sub(r"\\div\b", "/", s)
    s = _expand_latex(s)
    s = re.sub(r"\\([A-Za-z]+)", r" \1 ", s)  # \pi -> pi, \sin -> sin
    return s.replace("{", "(").replace("}", ")")


def compile_expr(src: str, allow_x: bool = True, variables=("x",)):
    """Compile a math expression in x into a float -> float|None function.

    variables: the names the expression may use, in the order the returned
    function takes them — ("x",) by default, ("t",) for parametric curves,
    ("theta",) for polar curves, ("x", "y") for slope fields / implicit curves,
    ("x", "y", "z") for planes. f(*values) returns a float or None.

    Accepts implicit multiplication (2x, 3(x+1), (x+1)(x-2)), ^ powers,
    |x| absolute value bars, sqrt/cbrt/abs/sin/cos/tan/ln/log/exp/floor/ceil,
    pi and e, and common LaTeX (\\frac, \\sqrt, \\cdot, \\pi). Returns None
    wherever the expression is undefined (so the plot leaves a gap).
    Only whitelisted tokens reach eval(), so this is not an injection path.
    """
    s = _delatex(src)
    variables = tuple(variables)
    names = (_EXPR_NAMES if variables == ("x",) else
             sorted(list(_EXPR_FUNCS) + list(_EXPR_CONSTS) + list(variables), key=len, reverse=True))
    toks = []  # (kind, text)
    i = 0
    while i < len(s):
        c = s[i]
        if c.isspace():
            i += 1
            continue
        m = re.match(r"\d+(?:\.\d*)?|\.\d+", s[i:])
        if m:
            toks.append(("num", m.group()))
            i += m.end()
            continue
        if c.isalpha():
            word = re.match(r"[A-Za-z]+", s[i:]).group()
            j = 0
            while j < len(word):
                for name in names:
                    if word.startswith(name, j):
                        if name in variables:
                            kind = "x"
                        elif name in _EXPR_CONSTS:
                            kind = "const"
                        else:
                            kind = "func"
                        toks.append((kind, name))
                        j += len(name)
                        break
                else:
                    vs = " and ".join(variables)
                    raise WorksheetError(
                        f"unknown name '{word}' in '{src}' (the variable"
                        f"{'s are' if len(variables) > 1 else ' must be'} {vs})"
                    )
            i += len(word)
            continue
        if s.startswith("**", i):
            toks.append(("op", "^"))
            i += 2
            continue
        if c in "+-*/^":
            toks.append(("op", c))
        elif c == "(":
            toks.append(("lp", c))
        elif c == ")":
            toks.append(("rp", c))
        elif c == "|":
            toks.append(("bar", c))
        else:
            raise WorksheetError(f"unexpected character '{c}' in '{src}'")
        i += 1

    if not allow_x and any(k == "x" for k, _ in toks):
        raise WorksheetError(f"'{src}' must be a number, not an expression in x")

    # "sin x" / "sqrt 2" -> sin(x) / sqrt(2)
    fixed = []
    k = 0
    while k < len(toks):
        fixed.append(toks[k])
        if toks[k][0] == "func":
            nxt = toks[k + 1] if k + 1 < len(toks) else None
            if nxt and nxt[0] in ("num", "x", "const"):
                fixed += [("lp", "("), nxt, ("rp", ")")]
                k += 2
                continue
            if not nxt or nxt[0] != "lp":
                raise WorksheetError(
                    f"'{toks[k][1]}' needs its argument in parentheses, e.g. {toks[k][1]}(x)"
                )
        k += 1

    value_end = {"num", "x", "const", "rp", "barclose"}
    value_start = {"num", "x", "const", "func", "lp", "baropen"}
    out = []
    prev = None
    open_bars = 0
    for kind, text in fixed:
        if kind == "bar":
            # a bar closes only if one is open and it follows a complete value
            if open_bars and prev in value_end:
                kind, open_bars = "barclose", open_bars - 1
            else:
                kind, open_bars = "baropen", open_bars + 1
        if prev in value_end and kind in value_start:
            out.append("*")  # implicit multiplication
        if kind == "op":
            out.append("**" if text == "^" else text)
        elif kind == "baropen":
            out.append("abs(")
        elif kind == "barclose":
            out.append(")")
        else:
            out.append(text)
        prev = kind
    py = "".join(out)
    try:
        code = compile(py, "<expr>", "eval")
    except SyntaxError:
        raise WorksheetError(f"can't read the expression '{src}'") from None
    if not set(code.co_names) <= set(_EXPR_NS) | set(variables):
        raise WorksheetError(f"can't read the expression '{src}'")

    if variables != ("x",):
        def fv(*vals):
            try:
                v = eval(code, _EXPR_NS, dict(zip(variables, vals)))  # noqa: S307
            except (ArithmeticError, ValueError, TypeError):
                return None
            if isinstance(v, complex):
                return None
            v = float(v)
            return v if math.isfinite(v) else None
        return fv

    def f(xv: float):
        try:
            v = eval(code, _EXPR_NS, {"x": xv})  # noqa: S307 (whitelisted tokens)
        except (ArithmeticError, ValueError, TypeError):
            return None
        if isinstance(v, complex):
            return None
        v = float(v)
        return v if math.isfinite(v) else None

    return f


def const_value(src: str) -> float:
    v = compile_expr(src, allow_x=False)(0.0)
    if v is None:
        raise WorksheetError(f"'{src}' is not a real number")
    return v


# ---------------------------------------------------------------------
# Small text helpers
# ---------------------------------------------------------------------

def _split_top(s: str, sep: str = ",") -> list:
    """Split on sep, ignoring separators inside (), {}, [], $...$ or quotes."""
    parts, buf, depth, in_math, quote = [], [], 0, False, None
    for c in s:
        if quote:
            quote = None if c == quote else quote
        elif c in "\"'" and not in_math and depth == 0 and not buf:
            quote = c
        elif c == "$":
            in_math = not in_math
        elif c in "([{" and not in_math:
            depth += 1
        elif c in ")]}" and not in_math:
            depth -= 1
        elif c == sep and depth == 0 and not in_math:
            parts.append("".join(buf))
            buf = []
            continue
        buf.append(c)
    parts.append("".join(buf))
    return parts


def _num(v: float) -> str:
    s = f"{v:.4f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def _path(pts) -> str:
    chunks = [f"({_num(x)},{_num(y)})" for x, y in pts]
    return " --\n    ".join(" -- ".join(chunks[i : i + 6]) for i in range(0, len(chunks), 6))


# ---------------------------------------------------------------------
# Curve sampling: gaps at undefined points, breaks at jumps/asymptotes
# ---------------------------------------------------------------------

def _refine_edge(f, good_x: float, bad_x: float):
    """Bisect toward the edge of f's domain; return (x, f(x)) on the good side."""
    gy = f(good_x)
    for _ in range(45):
        m = (good_x + bad_x) / 2
        fm = f(m)
        if fm is None:
            bad_x = m
        else:
            good_x, gy = m, fm
    return (good_x, gy)


def _jumps(f, x0, y0, x1, y1, ylo, yhi) -> bool:
    """True if f is discontinuous between x0 and x1 (asymptote or step)."""
    yr = yhi - ylo
    if (y0 > yhi and y1 > yhi) or (y0 < ylo and y1 < ylo):
        return False  # entirely off-screen: clipping hides it anyway
    if abs(y1 - y0) < 0.02 * yr:
        return False
    a, fa, b, fb = x0, y0, x1, y1
    for _ in range(45):
        m = (a + b) / 2
        fm = f(m)
        if fm is None:
            return True
        if abs(fm - fa) >= abs(fb - fm):
            b, fb = m, fm
        else:
            a, fa = m, fm
        if abs(fb - fa) < 1e-3 * yr:
            return False  # jump shrinks with the interval: continuous, just steep
    return True


def _sample_runs(f, lo: float, hi: float, ylo: float, yhi: float, n: int = 600):
    """Sample f on [lo, hi] into continuous runs of (x, y)."""
    runs, cur, prev_bad = [], [], None
    for i in range(n + 1):
        x = lo + (hi - lo) * i / n
        y = f(x)
        if y is None:
            if cur:
                cur.append(_refine_edge(f, cur[-1][0], x))
                runs.append(cur)
                cur = []
            prev_bad = x
            continue
        if not cur and prev_bad is not None:
            cur.append(_refine_edge(f, x, prev_bad))
        if cur and _jumps(f, cur[-1][0], cur[-1][1], x, y, ylo, yhi):
            runs.append(cur)
            cur = []
        cur.append((x, y))
        prev_bad = None
    if cur:
        runs.append(cur)
    return [r for r in runs if len(r) >= 2]


def _clip_y(run, lo: float, hi: float):
    """Clip a polyline to lo <= y <= hi; returns the visible pieces."""
    pieces, cur = [], []
    for (x0, y0), (x1, y1) in zip(run, run[1:]):
        dy = y1 - y0
        if dy == 0:
            if not lo <= y0 <= hi:
                t0, t1 = 1.0, 0.0
            else:
                t0, t1 = 0.0, 1.0
        else:
            ta, tb = (lo - y0) / dy, (hi - y0) / dy
            t0, t1 = max(0.0, min(ta, tb)), min(1.0, max(ta, tb))
        if t0 > t1:
            if len(cur) >= 2:
                pieces.append(cur)
            cur = []
            continue
        a = (x0 + t0 * (x1 - x0), y0 + t0 * dy)
        b = (x0 + t1 * (x1 - x0), y0 + t1 * dy)
        if cur and abs(cur[-1][0] - a[0]) < 1e-12 and abs(cur[-1][1] - a[1]) < 1e-12:
            cur.append(b)
        else:
            if len(cur) >= 2:
                pieces.append(cur)
            cur = [a, b]
    if len(cur) >= 2:
        pieces.append(cur)
    return pieces


def _simplify(pts, xr: float, yr: float, eps: float = 6e-4):
    """Ramer-Douglas-Peucker in window-normalised units (keeps .tex small)."""
    if len(pts) < 3:
        return pts
    keep = [False] * len(pts)
    keep[0] = keep[-1] = True
    stack = [(0, len(pts) - 1)]
    while stack:
        i, j = stack.pop()
        ax, ay = pts[i][0] / xr, pts[i][1] / yr
        bx, by = pts[j][0] / xr, pts[j][1] / yr
        dx, dy = bx - ax, by - ay
        norm = math.hypot(dx, dy) or 1e-12
        best, idx = -1.0, None
        for k in range(i + 1, j):
            px, py = pts[k][0] / xr, pts[k][1] / yr
            d = abs(dy * (px - ax) - dx * (py - ay)) / norm
            if d > best:
                best, idx = d, k
        if idx is not None and best > eps:
            keep[idx] = True
            stack += [(i, idx), (idx, j)]
    return [p for p, k in zip(pts, keep) if k]


# ---------------------------------------------------------------------
# Graph spec parsing
# ---------------------------------------------------------------------

_GRAPH_COLORS = {
    "navy": "wsnavy", "blue": "wsblue", "red": "wsred", "green": "wsgreen",
    "orange": "wsorange", "purple": "wspurple", "gold": "wsgold",
    "gray": "wsgray", "grey": "wsgray", "black": "black",
}
_COLOR_CYCLE = ["wsnavy", "wsred", "wsgreen", "wsorange", "wspurple"]
_SIZE_IN = {"small": 1.7, "medium": 3.0, "large": 4.2}
_REL = r"(<=|>=|=<|=>|\u2264|\u2265|\\leq?|\\geq?|<|>|=)"
_SETTING_RE = re.compile(
    r"^(x|y|xstep|ystep|step|grid|numbers|xlabel|ylabel|size|title)\s*:\s*(.*)$",
    re.IGNORECASE,
)
_CURVE_RE = re.compile(r"^(y|[A-Za-z]\s*\(\s*x\s*\))\s*" + _REL + r"\s*(.+)$")
_VLINE_RE = re.compile(r"^x\s*" + _REL + r"\s*(.+)$")
_SHAPE_RE = re.compile(
    r"^(open\s+point|points?|segment|vector|line|polygon|circle|text)\b\s*(.*)$", re.IGNORECASE
)
_FILLER = {"to", "and", "from", "through", "center", "centre", "at", "with", "vertices"}


def _norm_rel(op: str) -> str:
    return {"=<": "<=", "=>": ">=", "\u2264": "<=", "\u2265": ">=", "\\le": "<=",
            "\\leq": "<=", "\\ge": ">=", "\\geq": ">="}.get(op, op)


def _parse_range(val: str, what: str):
    val = val.strip().strip("[]")
    parts = [p for p in re.split(r"\s*(?:\bto\b|\.\.|,)\s*", val) if p.strip()]
    if len(parts) != 2:
        raise WorksheetError(f"{what} range should look like '-5 to 5', got '{val}'")
    lo, hi = const_value(parts[0]), const_value(parts[1])
    if not lo < hi:
        raise WorksheetError(f"{what} range '{val}': the first number must be smaller")
    return lo, hi


def _on_off(val: str, key: str) -> bool:
    v = val.strip().lower()
    if v in ("on", "yes", "true", "show"):
        return True
    if v in ("off", "no", "false", "none", "hide"):
        return False
    raise WorksheetError(f"{key}: expected on/off, got '{val}'")


_FIG_FLAGS = {
    "flip": "flip", "mirror": "flip", "fill": "shade", "shade": "shade", "shaded": "shade",
    "filled": "shade", "hidden": "hidden", "hide": "hidden", "nolabel": "nolabel",
    "nolabels": "nolabel", "unlabeled": "nolabel", "lengths": "lengths", "angles": "angles",
    "reflex": "reflex", "right": "right", "nodots": "nodots", "nocenter": "nocenter",
    "noarc": "noarc",
}


def _split_opts(line: str, figure: bool = False, extra: dict | None = None):
    """'y = x^2 [red, dashed, label: $f$]' -> ('y = x^2', {...}).

    figure=True also accepts the [figure] annotation options: ticks: n,
    arcs: n, parallel: n, and flags like flip, fill, hidden, lengths.
    extra: more option words a block accepts, {word: canonical key}; 'word' alone
    sets the key to True, 'word: value' / 'word value' stores the value text."""
    m = re.match(r"^(.*?)\s*\[([^\[\]]*)\]\s*$", line)
    if not m:
        return line, {}
    body, opts = m.group(1), {}
    for piece in _split_top(m.group(2), ","):
        piece = piece.strip()
        if not piece:
            continue
        km = re.match(r"^(label|colou?r)\s*[:=]\s*(.*)$", piece, re.IGNORECASE)
        low = piece.lower()
        if extra and not km:
            em = re.match(r"^([a-z][a-z\- ]*?)(?:\s*[:=]\s*(.+)|\s+(-?[\d.].*))?$", piece, re.IGNORECASE)
            if em and em.group(1).lower().strip() in extra:
                val = em.group(2) if em.group(2) is not None else em.group(3)
                opts[extra[em.group(1).lower().strip()]] = val.strip() if val is not None else True
                continue
        if figure:
            cm = re.match(r"^(ticks?|arcs?|parallel|arrows?)\s*(?:[:=]\s*(\d+))?$", low)
            if cm:
                key = {"tick": "ticks", "arc": "arcs", "arrow": "parallel",
                       "arrows": "parallel"}.get(cm.group(1), cm.group(1))
                n = int(cm.group(2)) if cm.group(2) else 1
                if not 0 <= n <= 4:
                    raise WorksheetError(f"{key}: use 0 to 4")
                opts[key] = n
                continue
            if low.replace(" ", "") in _FIG_FLAGS:
                flag = _FIG_FLAGS[low.replace(" ", "")]
                if flag == "noarc":
                    opts["arcs"] = 0
                else:
                    opts[flag] = True
                continue
        if km:
            key, val = km.group(1).lower(), km.group(2).strip()
            if key == "label":
                opts["label"] = val.strip("\"'")
            elif val.lower() in _GRAPH_COLORS:
                opts["color"] = _GRAPH_COLORS[val.lower()]
            else:
                raise WorksheetError(f"unknown color '{val}' (use: {', '.join(_GRAPH_COLORS)})")
        elif piece[0] in "\"'" and piece[-1] == piece[0]:
            opts["label"] = piece[1:-1]
        elif low in _GRAPH_COLORS:
            opts["color"] = _GRAPH_COLORS[low]
        elif low in ("dashed", "dotted", "solid"):
            opts["style"] = low
        elif low in ("thick", "thin"):
            opts["weight"] = low
        elif low in ("noshade", "no shade", "unshaded", "nofill", "no fill"):
            opts["shade"] = False
        else:
            more = ("ticks: n, arcs: n, parallel: n, flip, fill, hidden, nolabel, lengths, "
                    "angles, reflex, right, nodots, " if figure else "")
            if extra:
                more += ", ".join(sorted(set(extra))) + ", "
            raise WorksheetError(
                f"unknown option '{piece}' (colors, dashed, dotted, thick, thin, "
                f"noshade, {more}label: ...)"
            )
    return body, opts


def _match_paren(s: str, i: int) -> int:
    depth = 0
    for j in range(i, len(s)):
        if s[j] == "(":
            depth += 1
        elif s[j] == ")":
            depth -= 1
            if depth == 0:
                return j
    raise WorksheetError(f"unbalanced parentheses in '{s}'")


def _scan_coords(s: str):
    """'A(1,2) B (3, 4) to (5,6)' -> [('A',1,2), ('B',3,4), (None,5,6)], leftovers."""
    coords, words, name, i = [], [], None, 0
    while i < len(s):
        c = s[i]
        if c.isspace() or c == ",":
            i += 1
            continue
        if c == "(":
            j = _match_paren(s, i)
            parts = _split_top(s[i + 1 : j], ",")
            if len(parts) != 2:
                raise WorksheetError(f"expected a point like (2, -3), got '{s[i:j + 1]}'")
            coords.append((name, const_value(parts[0]), const_value(parts[1])))
            name, i = None, j + 1
            continue
        m = re.match(r"\$[^$]*\$|[A-Za-z][A-Za-z0-9_']*", s[i:])
        if m:
            if name:
                words.append(name)
            w = m.group()
            name = None if w.lower() in _FILLER else w
            i += m.end()
            continue
        m = re.match(r"[^\sA-Za-z(,$]+", s[i:])
        if name:
            words.append(name)
            name = None
        if m.group() not in ("--", "-", "->"):
            words.append(m.group())
        i += m.end()
    if name:
        words.append(name)
    return coords, words


def _parse_domain(src: str, var: str = "x"):
    """'-2 <= x < 3' -> (lo, lo_closed, hi, hi_closed); missing side -> None."""
    src = src.replace("\u03b8", "theta").replace("\\theta", "theta")
    toks = [t.strip() for t in re.split(_REL, src)]
    if len(toks) not in (3, 5) or var not in toks[::2]:
        raise WorksheetError(f"domain '{src}' should look like '-2 <= {var} < 3' or '{var} >= 0'")
    lo = hi = None
    lo_c = hi_c = True
    pos = toks.index(var)
    for side in (-1, 1):
        k = pos + 2 * side
        if not 0 <= k < len(toks):
            continue
        op = _norm_rel(toks[pos + side])
        val = const_value(toks[k])
        # read as "x OP val" (flip the operator when val is on the left)
        if side == -1:
            op = {"<": ">", "<=": ">=", ">": "<", ">=": "<="}.get(op, op)
        if op in (">", ">="):
            lo, lo_c = val, op == ">="
        elif op in ("<", "<="):
            hi, hi_c = val, op == "<="
        else:
            raise WorksheetError(f"domain '{src}' uses '=' — use <, <=, > or >=")
    return lo, lo_c, hi, hi_c


def parse_graph(lines: list) -> dict:
    g = {"x": (-10.0, 10.0), "y": (-10.0, 10.0), "xstep": None, "ystep": None,
         "grid": True, "numbers": True, "xlabel": "$x$", "ylabel": "$y$",
         "size": _SIZE_IN["medium"], "title": None, "items": []}
    step_both = None
    for raw in lines:
        line = raw.strip()
        if not line:
            continue
        try:
            sm = _SETTING_RE.match(line)
            if sm:
                key, val = sm.group(1).lower(), sm.group(2).strip()
                if key in ("x", "y"):
                    g[key] = _parse_range(val, key)
                elif key in ("xstep", "ystep", "step"):
                    v = const_value(val)
                    if v <= 0:
                        raise WorksheetError("step must be positive")
                    if key == "step":
                        step_both = v
                    else:
                        g[key] = v
                elif key == "grid" and val.lower().startswith("polar"):
                    # grid: polar [15] -> concentric circles + rays every 30 (or 15) degrees
                    pm = re.match(r"^polar\s*[:=]?\s*(\d+)?\s*°?$", val.lower())
                    if not pm:
                        raise WorksheetError("grid: polar  (or grid: polar 15 for rays every 15°)")
                    g["grid"], g["polar"] = False, float(pm.group(1) or 30)
                elif key in ("grid", "numbers"):
                    g[key] = _on_off(val, key)
                elif key in ("xlabel", "ylabel"):
                    g[key] = None if val.lower() in ("none", "off", "") else val
                elif key == "size":
                    low = val.lower()
                    if low in _SIZE_IN:
                        g["size"] = _SIZE_IN[low]
                    else:
                        m = re.match(r"^([\d.]+)\s*(in|cm)?$", low)
                        if not m:
                            raise WorksheetError("size: use small, medium, large, or e.g. 3.5in")
                        g["size"] = float(m.group(1)) / (2.54 if m.group(2) == "cm" else 1)
                else:
                    g["title"] = val
                continue

            if _X3D_REGION_RE.match(line):
                g["items"].append(_x3d().parse_graph_item(line, g["items"]))
                continue
            nm = _GNEW_RE.match(line)
            if nm:
                g["items"].append(_parse_graph_new(nm, line, g))
                continue

            body, opts = _split_opts(line)
            item = {"opts": opts, "src": line}

            cm = _CURVE_RE.match(body)
            vm = _VLINE_RE.match(body)
            shp = _SHAPE_RE.match(body)
            if cm and not shp:
                expr = cm.group(3)
                dom = re.split(r"\s+for\s+", expr, maxsplit=1)
                item.update(kind="curve", rel=_norm_rel(cm.group(2)),
                            f=compile_expr(dom[0]), domain=None)
                if len(dom) == 2:
                    item["domain"] = _parse_domain(dom[1])
            elif vm and not shp:
                item.update(kind="vline", rel=_norm_rel(vm.group(1)), c=const_value(vm.group(2)))
            elif shp:
                kind = re.sub(r"\s+", " ", shp.group(1).lower())
                rest = shp.group(2)
                radius = None
                if kind == "circle":
                    rm = re.search(r"\bradius\s*[:=]?\s*(.+)$", rest, re.IGNORECASE)
                    if not rm:
                        raise WorksheetError("circle needs a radius: circle (0, 0) radius 3")
                    radius = const_value(rm.group(1))
                    rest = rest[: rm.start()]
                if kind == "text":
                    # only the first (x, y) is the position: "text (4, 5) Age (years)"
                    tm = re.match(r"^\s*([A-Za-z][A-Za-z0-9_']*)?\s*(?=\()", rest)
                    if not tm:
                        raise WorksheetError("text needs a position first: text (2, 3) Hello")
                    j = _match_paren(rest, tm.end())
                    coords, _ = _scan_coords(rest[: j + 1])
                    rest_txt = rest[j + 1:]
                else:
                    coords, words = _scan_coords(rest)
                need = {"point": 1, "open point": 1, "points": 1, "segment": 2, "vector": 2,
                        "line": 2, "polygon": 3, "circle": 1, "text": 1}[kind]
                if len(coords) < need or (kind in ("point", "open point", "text", "circle",
                                                   "segment", "vector", "line") and len(coords) > need):
                    raise WorksheetError(f"'{kind}' takes {need} point(s), found {len(coords)}")
                item.update(kind=kind, coords=coords, radius=radius)
                if kind == "text":
                    txt = re.sub(r"^\s*:?\s*", "", rest_txt, count=1)
                    item["text"] = txt.strip().strip("\"'")
                    if not item["text"]:
                        raise WorksheetError("text needs something to write: text (2, 3) Hello")
                elif words:
                    raise WorksheetError(f"didn't understand '{' '.join(words)}'")
            else:
                raise WorksheetError(
                    "expected a setting (x: -5 to 5), an equation (y = 2x + 1), "
                    "or point / points / segment / vector / line / polygon / circle / text / "
                    "shade / riemann / slopefield / solution / parametric / polar / implicit / "
                    "tangent / secant"
                )
            g["items"].append(item)
        except WorksheetError as e:
            raise WorksheetError(f"[graph] line '{line}': {e}") from None

    if step_both:
        g["xstep"] = g["xstep"] or step_both
        g["ystep"] = g["ystep"] or step_both
    return g


# ---------------------------------------------------------------------
# New [graph] items: shade, riemann, slopefield, solution, parametric, polar,
# implicit, tangent, secant
# ---------------------------------------------------------------------

_GNEW_RE = re.compile(
    r"^(shade|riemann|slope\s*field|direction\s*field|solutions?|parametric|polar|implicit|"
    r"tangent|secant)\b\s*(.*)$", re.IGNORECASE)
_GNEW_OPTS = {"arrows": "arrows", "arrow": "arrows", "signed": "signed", "dots": "dots",
              "points": "dots", "noedges": "noedges", "step": "step", "density": "density",
              "samples": "samples", "length": "length", "segment": "segment", "upper": "upper"}
_RIEMANN = {"left": "left", "right": "right", "midpoint": "mid", "middle": "mid", "mid": "mid",
            "trapezoid": "trap", "trapezoidal": "trap", "trapezoids": "trap", "upper": "upper",
            "lower": "lower", "max": "upper", "min": "lower"}
_GNEW_SYNTAX = {
    "shade": "shade y = x^2 from 0 to 2  |  shade between y = x and y = x^2 from 0 to 1",
    "riemann": "riemann left y = x^2 n 4 from 0 to 2  (left, right, midpoint, trapezoid, upper, lower)",
    "slopefield": "slopefield dy/dx = x - y  [step: 0.5]  (optionally: ... through (0, 1))",
    "solution": "solution through (0, 1)  (after a slopefield line)  or  solution dy/dx = x - y through (0, 1)",
    "parametric": "parametric x = cos(t), y = sin(t) for 0 <= t <= 2pi  [arrows]",
    "polar": "polar r = 1 + cos(theta) for 0 <= theta <= 2pi",
    "implicit": "implicit x^2/9 + y^2/4 = 1",
    "tangent": "tangent y = x^2 at x = 1  [length: 3]",
    "secant": "secant y = x^2 from 0 to 2",
}


def _strip_fn(src: str) -> str:
    """'y = x^2' / 'f(x) = x^2' / 'x^2' -> 'x^2'."""
    m = re.match(r"^\s*(?:y|[A-Za-z]\s*\(\s*x\s*\))\s*=\s*(.+)$", src)
    return (m.group(1) if m else src).strip()


def _take_from_to(rest: str):
    """Remove 'from a to b' from rest -> (rest, a, b) (a, b = None if absent)."""
    m = re.search(r"\bfrom\s+(\S+)\s+to\s+(\S+)", rest)
    if not m:
        return rest, None, None
    a, b = const_value(m.group(1)), const_value(m.group(2))
    if not a < b:
        raise WorksheetError(f"'from {m.group(1)} to {m.group(2)}': the first number must be smaller")
    return (rest[: m.start()] + " " + rest[m.end():]).strip(), a, b


def _ode_rhs(src: str):
    m = re.match(r"^\s*(?:dy\s*/\s*dx|y\s*'|\\frac\{dy\}\{dx\})\s*=\s*(.+)$", src)
    if not m:
        raise WorksheetError("write the slope as dy/dx = (expression in x and y)")
    return compile_expr(m.group(1), variables=("x", "y"))


def _param_domain(src: str, var: str):
    lo, lo_c, hi, hi_c = _parse_domain(src, var)
    if lo is None or hi is None or not lo < hi:
        raise WorksheetError(f"give both ends of the {var} interval, e.g. 0 <= {var} <= 2pi")
    return lo, hi


def _parse_graph_new(nm, line: str, g: dict) -> dict:
    kind = re.sub(r"\s+", "", nm.group(1).lower())
    kind = {"directionfield": "slopefield", "solutions": "solution"}.get(kind, kind)
    body, opts = _split_opts(line, extra=_GNEW_OPTS)
    rest = _GNEW_RE.match(body).group(2).strip()
    item = {"kind": "new", "type": kind, "opts": opts, "src": line}
    try:
        if kind == "shade":
            rest, a, b = _take_from_to(rest)
            bm = re.match(r"^between\s+(.+?)\s+and\s+(.+)$", rest, re.IGNORECASE)
            if bm:
                f_src, g_src = _strip_fn(bm.group(1)), _strip_fn(bm.group(2))
                item.update(fns=[compile_expr(f_src), compile_expr(g_src)], between=True)
            else:
                rest = re.sub(r"^(?:under|below|above)\s+", "", rest, flags=re.IGNORECASE)
                if not rest:
                    raise WorksheetError("which curve? ")
                item.update(fns=[compile_expr(_strip_fn(rest))], between=False)
                if a is None:
                    raise WorksheetError("say where the region starts and ends: ... from 0 to 2")
            item.update(a=a, b=b)
        elif kind == "riemann":
            rest, a, b = _take_from_to(rest)
            if a is None:
                raise WorksheetError("the sum needs an interval: ... from 0 to 2")
            mm = re.search(r"\b(" + "|".join(_RIEMANN) + r")\b", rest, re.IGNORECASE)
            if not mm:
                raise WorksheetError("name the method: left, right, midpoint, trapezoid, upper or lower")
            nn = re.search(r"\bn\s*[:=]?\s*(\d+)\b", rest)
            if not nn:
                raise WorksheetError("give the number of subintervals: n 4")
            n = int(nn.group(1))
            if not 1 <= n <= 200:
                raise WorksheetError("n must be between 1 and 200")
            expr = rest
            for mt in sorted((mm, nn), key=lambda q: -q.start()):
                expr = expr[: mt.start()] + " " + expr[mt.end():]
            item.update(fns=[compile_expr(_strip_fn(expr.strip()))], a=a, b=b, n=n,
                        method=_RIEMANN[mm.group(1).lower()])
        elif kind in ("slopefield", "solution"):
            tm = re.search(r"\b(?:solutions?\s+)?through\s+(.+)$", rest, re.IGNORECASE)
            pts = []
            if tm:
                coords, words = _scan_coords(tm.group(1))
                if not coords or words:
                    raise WorksheetError("through needs points: through (0, 1) (0, -1)")
                pts = [(x, y) for _, x, y in coords]
                rest = rest[: tm.start()].strip()
            if kind == "solution":
                if not pts:
                    raise WorksheetError("a solution needs a starting point: solution through (0, 1)")
                prev = next((it for it in reversed(g["items"]) if it.get("type") == "slopefield"), None)
                if rest:
                    rhs = _ode_rhs(rest)
                elif prev is not None:
                    rhs = prev["rhs"]
                else:
                    raise WorksheetError("put the slopefield line first, or write solution dy/dx = ... through (0, 1)")
                item.update(rhs=rhs, through=pts)
            else:
                item.update(rhs=_ode_rhs(rest), through=pts)
        elif kind == "parametric":
            fm = re.split(r"\s+for\s+", rest, maxsplit=1)
            parts = _split_top(fm[0], ",")
            exprs = {}
            for part in parts:
                pm = re.match(r"^\s*([xy])\s*(?:\(\s*t\s*\))?\s*=\s*(.+)$", part)
                if not pm:
                    raise WorksheetError("write both coordinates: x = cos(t), y = sin(t)")
                exprs[pm.group(1)] = compile_expr(pm.group(2), variables=("t",))
            if set(exprs) != {"x", "y"}:
                raise WorksheetError("write both coordinates: x = cos(t), y = sin(t)")
            lo, hi = _param_domain(fm[1], "t") if len(fm) == 2 else (0.0, 2 * math.pi)
            item.update(fx=exprs["x"], fy=exprs["y"], lo=lo, hi=hi)
        elif kind == "polar":
            fm = re.split(r"\s+for\s+", rest, maxsplit=1)
            rm = re.match(r"^\s*r\s*(?:\(\s*(?:theta|θ|\\theta)\s*\))?\s*=\s*(.+)$", fm[0])
            if not rm:
                raise WorksheetError("write it as r = (expression in theta)")
            src = rm.group(1).replace("\\theta", "theta").replace("θ", "theta")
            src = re.sub(r"(?<![A-Za-z])t(?![A-Za-z])", "theta", src)  # r = 2cos(t) also works
            fr = compile_expr(src, variables=("theta",))
            lo, hi = (_param_domain(fm[1].replace("θ", "theta"), "theta") if len(fm) == 2
                      else (0.0, 2 * math.pi))
            item.update(fr=fr, lo=lo, hi=hi)
        elif kind == "implicit":
            parts = re.split(r"(?<![<>!=])=(?!=)", rest)
            if len(parts) != 2:
                raise WorksheetError("write an equation in x and y with one '=' sign")
            fl = compile_expr(parts[0], variables=("x", "y"))
            fr = compile_expr(parts[1], variables=("x", "y"))
            item.update(F=lambda x, y, fl=fl, fr=fr: None if fl(x, y) is None or fr(x, y) is None
                        else fl(x, y) - fr(x, y))
        elif kind == "tangent":
            am = re.match(r"^(.*?)\s*\bat\s+(?:x\s*=\s*)?(\S+)\s*$", rest)
            if not am:
                raise WorksheetError("say where: tangent y = x^2 at x = 1")
            fsrc = am.group(1).strip()
            if fsrc:
                fn = compile_expr(_strip_fn(fsrc))
            else:
                prev = next((it for it in reversed(g["items"]) if it.get("kind") == "curve"
                             and it["rel"] == "="), None)
                if prev is None:
                    raise WorksheetError("name the curve: tangent y = x^2 at x = 1")
                fn = prev["f"]
            item.update(fns=[fn], a=const_value(am.group(2)))
        elif kind == "secant":
            rest, a, b = _take_from_to(rest)
            if a is None:
                raise WorksheetError("give the two x-values: secant y = x^2 from 0 to 2")
            if rest:
                fn = compile_expr(_strip_fn(rest))
            else:
                prev = next((it for it in reversed(g["items"]) if it.get("kind") == "curve"
                             and it["rel"] == "="), None)
                if prev is None:
                    raise WorksheetError("name the curve: secant y = x^2 from 0 to 2")
                fn = prev["f"]
            item.update(fns=[fn], a=a, b=b)
    except WorksheetError as e:
        raise WorksheetError(f"{e} — syntax: {_GNEW_SYNTAX[kind]}") from None
    return item


# ---------------------------------------------------------------------
# Axis ticks
# ---------------------------------------------------------------------

def _pi_frac(v: float, maxden: int = 24):
    fr = Fraction(v / math.pi).limit_denominator(maxden)
    return fr if abs(float(fr) * math.pi - v) < 1e-9 * max(1.0, abs(v)) else None


def _auto_step(lo: float, hi: float) -> float:
    span = hi - lo
    # bounds like -2pi..2pi get pi-fraction ticks instead of integer ticks
    if _pi_frac(lo) is not None and _pi_frac(hi) is not None and (abs(lo) % 1 or abs(hi) % 1):
        for q in (6, 4, 2, 1, 0.5):
            if span / (math.pi / q) <= 16:
                return math.pi / q
    # classic worksheet grids (-10..10, -5..5, 0..8) get one line per unit
    if lo == int(lo) and hi == int(hi) and 4 <= span <= 24:
        return 1.0
    raw = span / 12
    k = math.floor(math.log10(raw))
    mults = (1, 2, 5, 10) if k >= 0 else (1, 2.5, 5, 10)
    for mult in mults:
        if mult * 10**k >= raw * (1 - 1e-9):
            return mult * 10**k
    return 10 ** (k + 1)


def _tick_label(v: float, step: float, pi_mode: bool, commas: bool = False) -> str:
    if pi_mode:
        fr = Fraction(v / math.pi).limit_denominator(48)
        p, q = fr.numerator, fr.denominator
        if p == 0:
            return "$0$"
        sign = "-" if p < 0 else ""
        num = r"\pi" if abs(p) == 1 else rf"{abs(p)}\pi"
        return f"${sign}{num}$" if q == 1 else f"${sign}{num}/{q}$"
    step_txt = f"{step:.10f}".rstrip("0")
    decimals = len(step_txt.split(".")[1]) if "." in step_txt else 0
    s = f"{v:.{decimals}f}"
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    if s in ("-0", ""):
        s = "0"
    neg = s.startswith("-")
    digits = s.lstrip("-")
    intpart, _, frac = digits.partition(".")
    if commas and len(intpart) > 3:
        intpart = "{,}".join(
            [intpart[max(0, i - 3) : i] for i in range(len(intpart), 0, -3)][::-1]
        )
    s = ("-" if neg else "") + intpart + ("." + frac if frac else "")
    return f"${s}$"


def _ticks(lo, hi, step, length_in, horizontal, hide_zero, show_numbers):
    """Tick positions + labels. Labels are thinned (every 2nd, 5th, ...) only
    as much as needed to keep them from colliding along an axis length_in long."""
    k0 = math.ceil(lo / step - 1e-9)
    k1 = math.floor(hi / step + 1e-9)
    ks = list(range(k0, k1 + 1))
    pi_mode = _pi_frac(step, 12) is not None and abs(step - round(step)) > 1e-9
    if horizontal:
        chars = max(len(re.sub(r"[${}\\]|pi", "x", _tick_label(k * step, step, pi_mode)))
                    for k in (k0, k1))
        need = 0.055 * chars + 0.1
    else:
        need = 0.2
    commas = max(abs(lo), abs(hi)) >= 10000  # then 9{,}000 matches 12{,}000
    spacing = length_in * step / (hi - lo)
    every = 1
    for every in (1, 2, 4, 5, 10, 20, 50, 100):
        if spacing * every >= need:
            break
    vals, labels = [], []
    for k in ks:
        v = k * step
        vals.append(_num(v))
        show = show_numbers and k % every == 0 and not (hide_zero and k == 0)
        labels.append("{" + (_tick_label(v, step, pi_mode, commas) if show else "") + "}")
    return ",".join(vals), ",".join(labels)


# ---------------------------------------------------------------------
# Graph -> pgfplots
# ---------------------------------------------------------------------

def _line_style(opts: dict, color: str, dashed: bool = False) -> str:
    width = {"thick": "1.6pt", "thin": "0.7pt"}.get(opts.get("weight"), "1.1pt")
    style = opts.get("style") or ("dashed" if dashed else "solid")
    dash = {"dashed": ", dash pattern=on 4pt off 2.5pt",
            "dotted": ", dash pattern=on 0.9pt off 2.2pt"}.get(style, "")
    return f"draw={color}, line width={width}, line cap=round, line join=round{dash}"


def _label_node(x, y, text, color, anchor, extra=""):
    return (
        rf"\node[anchor={anchor}, font=\small, text={color}, fill=white, "
        rf"fill opacity=0.85, text opacity=1, inner sep=1.5pt, outer sep=2pt{extra}] "
        f"at ({_num(x)},{_num(y)}) {{{inline_format(text)}}};"
    )


def _dot(x, y, color, open_=False, r="2.1pt"):
    if open_:
        return (rf"\filldraw[fill=white, draw={color}, line width=0.9pt] "
                f"({_num(x)},{_num(y)}) circle[radius={r}];")
    return rf"\fill[{color}] ({_num(x)},{_num(y)}) circle[radius={r}];"


def _point_name(name: str) -> str:
    return f"${name}$" if len(name.rstrip("'")) <= 2 and not name.startswith("$") else name


def render_graph(lines: list) -> str:
    """Render the lines of one [graph] block to a tikzpicture (pgfplots)."""
    g = parse_graph(lines)
    xmin, xmax = g["x"]
    ymin, ymax = g["y"]
    xr, yr = xmax - xmin, ymax - ymin
    W = g["size"]
    ratio = yr / xr
    H = W * ratio if 0.5 <= ratio <= 1.5 else W * 0.75

    xstep = g["xstep"] or _auto_step(xmin, xmax)
    ystep = g["ystep"] or _auto_step(ymin, ymax)
    x_mid = ymin < 0 < ymax  # x-axis drawn through the interior
    y_mid = xmin < 0 < xmax
    x_axis_at_0 = ymin <= 0 <= ymax
    y_axis_at_0 = xmin <= 0 <= xmax
    origin = x_axis_at_0 and y_axis_at_0
    hide_x0 = origin and x_mid
    hide_y0 = origin
    xt, xtl = _ticks(xmin, xmax, xstep, W, True, hide_x0, g["numbers"])
    yt, ytl = _ticks(ymin, ymax, ystep, H, False, hide_y0, g["numbers"])

    def axis_style(neg):
        arrows = "<->, shorten <=-6pt, shorten >=-6pt" if neg else "->, shorten >=-6pt"
        return "{line width=0.7pt, draw=black!85, >={Stealth[length=4.5pt, width=3.6pt]}, " + arrows + "}"

    xlabel, ylabel = g["xlabel"], g["ylabel"]
    conventional = (not x_mid and not y_mid) and any(
        lab and len(re.sub(r"\$|\\[A-Za-z]+|[{}]", "", lab)) > 3 for lab in (xlabel, ylabel)
    )
    opts = [
        "set layers", "scale only axis", f"width={W:.3f}in", f"height={H:.3f}in",
        f"xmin={_num(xmin)}", f"xmax={_num(xmax)}", f"ymin={_num(ymin)}", f"ymax={_num(ymax)}",
        f"axis x line={'middle' if x_mid else 'bottom'}",
        f"axis y line={'middle' if y_mid else 'left'}",
        f"x axis line style={axis_style(xmin < 0)}",
        f"y axis line style={axis_style(ymin < 0)}",
        f"xtick={{{xt}}}", f"xticklabels={{{xtl}}}",
        f"ytick={{{yt}}}", f"yticklabels={{{ytl}}}",
        "scaled ticks=false", "enlargelimits=false", "clip=false",
        r"tick style={draw=black!70, line width=0.5pt}", "major tick length=3pt",
        r"ticklabel style={font=\scriptsize, fill=white, fill opacity=0.9, text opacity=1, inner sep=1pt}",
        "grid=" + ("major" if g["grid"] else "none"),
        "major grid style={draw=black!17, line width=0.35pt}",
    ]
    if xlabel:
        opts.append(f"xlabel={{{inline_format(xlabel)}}}")
    if ylabel:
        opts.append(f"ylabel={{{inline_format(ylabel)}}}")
    if conventional:
        opts += [r"xlabel style={font=\small, at={(ticklabel cs:0.5)}, anchor=near ticklabel}",
                 r"ylabel style={font=\small, at={(ticklabel cs:0.5)}, anchor=near ticklabel}"]
    else:
        # labels sit just past the arrow tips; an edge axis (bottom/left) anchors
        # to the plot corner so the label clears that axis's tick labels
        xat = "ticklabel* cs:1" if x_mid else "axis description cs:1,0"
        yat = "ticklabel* cs:1" if y_mid else "axis description cs:0,1"
        # "every axis ... label/.style" replaces pgfplots' default (which rotates
        # an edge y-label 90 degrees) instead of appending to it
        opts += [rf"every axis x label/.style={{font=\small, at={{({xat})}}, anchor=west, xshift=7pt, yshift=-0.5pt}}",
                 rf"every axis y label/.style={{font=\small, at={{({yat})}}, anchor=south, yshift=6pt}}"]
    if g["title"]:
        shift = 16 if (ylabel and not conventional) else 3
        opts += [f"title={{{inline_format(g['title'])}}}",
                 rf"title style={{font=\small\bfseries, text=wsnavy, yshift={shift}pt}}"]

    fills, draws, dots, nodes = [], [], [], []
    cycle = iter(_COLOR_CYCLE * 20)
    band = (ymin - 0.01 * yr, ymax + 0.01 * yr)

    pending_labels = []  # placed after every item is drawn, so all dots are known

    def curve_label(pieces, color, text, center=None):
        if pieces and text:
            # center (closed curves of the newer items): the label goes outside the curve
            pending_labels.append((pieces, color, text) + ((center,) if center else ()))

    def place_labels():
        dot_pts = [(float(a), float(b)) for a, b in
                   re.findall(r"\((-?[\d.]+),(-?[\d.]+)\) circle", "\n".join(dots))]
        taken = []  # label spots already used
        for entry in pending_labels:
            pieces, color, text = entry[:3]
            if len(entry) > 3:  # a closed curve: best clear spot, label pushed outward
                pts = [q for p in pieces for q in p]
                cx, cy = entry[3]

                def clear(px, py):
                    d = [min(px - xmin, xmax - px) / xr * 1.5, min(py - ymin, ymax - py) / yr * 1.5]
                    d += [math.hypot((px - qx) / xr, (py - qy) / yr) for qx, qy in dot_pts + taken]
                    if y_axis_at_0:
                        d.append(abs(px) / xr)
                    if x_axis_at_0:
                        d.append(abs(py) / yr)
                    return min(d)
                step = max(1, len(pts) // 32)
                px, py = max(pts[::step], key=lambda q: clear(*q))
                taken.append((px, py))
                ang = math.degrees(math.atan2((py - cy) / yr * H, (px - cx) / xr * W))
                nodes.append(_label_node(px, py, text, color, _num(ang + 180)))
                continue
            best = max(pieces, key=lambda p: math.hypot((p[-1][0] - p[0][0]) / xr,
                                                       (p[-1][1] - p[0][1]) / yr))
            seg = [math.hypot((b[0] - a[0]) / xr, (b[1] - a[1]) / yr) for a, b in zip(best, best[1:])]
            total = sum(seg) or 1e-9

            def at(frac):
                target, acc = frac * total, 0.0
                for (a, b), d in zip(zip(best, best[1:]), seg):
                    if acc + d >= target and d > 0:
                        t = (target - acc) / d
                        return (a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1]),
                                (b[1] - a[1]) / yr * xr / ((b[0] - a[0]) or 1e-12))
                    acc += d
                a, b = best[-2], best[-1]
                return b[0], b[1], (b[1] - a[1]) / yr * xr / ((b[0] - a[0]) or 1e-12)

            def clearance(px, py):
                # normalised distance to the nearest thing a label shouldn't cover
                d = [min(px - xmin, xmax - px) / xr * 1.5, min(py - ymin, ymax - py) / yr * 1.5]
                d += [math.hypot((px - qx) / xr, (py - qy) / yr) for qx, qy in dot_pts + taken]
                if y_axis_at_0:
                    d.append(abs(px) / xr)
                if x_axis_at_0:
                    d.append(abs(py) / yr)
                return min(d)

            px, py, slope = max((at(fr) for fr in (0.5, 0.4, 0.6, 0.3, 0.7, 0.25, 0.75, 0.85)),
                                key=lambda c: clearance(c[0], c[1]))
            taken.append((px, py))
            # put the text on the open side of the curve: up-left of a rising
            # curve, up-right of a falling one (flipped below near the top edge)
            h = "east" if slope > 0 else "west"
            v = "south"
            if py > ymin + 0.85 * yr:
                v, h = "north", ("west" if slope > 0 else "east")
            nodes.append(_label_node(px, py, text, color, f"{v} {h}"))

    def add_curve(f, rel, domain, o, color):
        lo, hi = xmin, xmax
        lo_c = hi_c = None
        if domain:
            dlo, dlc, dhi, dhc = domain
            if dlo is not None:
                lo, lo_c = max(lo, dlo), (dlc if dlo >= xmin else None)
            if dhi is not None:
                hi, hi_c = min(hi, dhi), (dhc if dhi <= xmax else None)
            if lo >= hi:
                return
        runs = _sample_runs(f, lo, hi, ymin, ymax)
        strict = rel in ("<", ">")
        if rel != "=" and o.get("shade", True):
            top = ymax if rel in (">", ">=") else ymin
            for run in runs:
                clamped = [(x, min(max(y, ymin), ymax)) for x, y in run]
                poly = _simplify(clamped, xr, yr) + [(run[-1][0], top), (run[0][0], top)]
                fills.append(rf"\fill[{color}, fill opacity=0.16] {_path(poly)} -- cycle;")
        pieces = []
        for run in runs:
            pieces += [_simplify(p, xr, yr) for p in _clip_y(run, *band)]
        for p in pieces:
            draws.append(rf"\draw[{_line_style(o, color, dashed=strict)}] {_path(p)};")
        for xe, closed in ((lo, lo_c), (hi, hi_c)):
            if closed is None:
                continue
            ye = f(xe)
            if ye is None:
                ye = f(xe + (1e-9 if xe == lo else -1e-9))
            if ye is not None and ymin <= ye <= ymax:
                dots.append(_dot(xe, ye, color, open_=not closed))
        curve_label(pieces, color, o.get("label"))

    prev_piece = None  # color of the previous "for"-restricted curve, if it was one
    for it in g["items"]:
        o, kind = it["opts"], it["kind"]
        if kind == "new":
            prev_piece = None
            continue
        is_piece = kind == "curve" and it["domain"] is not None
        if kind in ("point", "open point", "points", "text", "slice"):
            color = o.get("color", "black")
        elif is_piece and prev_piece and "color" not in o:
            # consecutive "y = ... for ..." lines are pieces of ONE piecewise
            # function, so they share a color instead of advancing the cycle
            color = prev_piece
        else:
            color = o.get("color") or next(cycle)
        prev_piece = color if is_piece else None
        it["_color"] = color
    # the new calculus items get their colors after every classic item, so a graph
    # without them is colored exactly as before
    _graph_new_colors(g["items"], cycle, (xmin, xmax))

    for it in g["items"]:
        o, kind = it["opts"], it["kind"]
        if kind == "new":
            try:
                _render_graph_new(it, dict(
                    xmin=xmin, xmax=xmax, ymin=ymin, ymax=ymax, W=W, H=H, band=band,
                    xstep=xstep, ystep=ystep, fills=fills, draws=draws, dots=dots, nodes=nodes,
                    add_curve=add_curve, curve_label=curve_label))
            except WorksheetError as e:
                raise WorksheetError(f"[graph] line '{it['src']}': {e}") from None
            continue
        color = it["_color"]

        if kind in ("region", "slice"):
            _x3d().render_graph_item(it, color, fills, draws, nodes, (xmin, xmax, ymin, ymax))
        elif kind == "curve":
            add_curve(it["f"], it["rel"], it["domain"], o, color)

        elif kind == "vline" or (kind == "line" and abs(it["coords"][0][1] - it["coords"][1][1]) < 1e-12):
            c = it["c"] if kind == "vline" else it["coords"][0][1]
            rel = it.get("rel", "=")
            if xmin <= c <= xmax:
                draws.append(rf"\draw[{_line_style(o, color, dashed=rel in ('<', '>'))}] "
                             f"({_num(c)},{_num(ymin)}) -- ({_num(c)},{_num(ymax)});")
            if rel != "=" and o.get("shade", True):
                a, b = (max(c, xmin), xmax) if rel in (">", ">=") else (xmin, min(c, xmax))
                if a < b:
                    fills.append(rf"\fill[{color}, fill opacity=0.16] ({_num(a)},{_num(ymin)}) "
                                 f"rectangle ({_num(b)},{_num(ymax)});")
            if o.get("label") and xmin <= c <= xmax:
                nodes.append(_label_node(c, ymin + 0.9 * yr, o["label"], color, "west"))

        elif kind == "line":
            (_, x1, y1), (_, x2, y2) = it["coords"]
            m = (y2 - y1) / (x2 - x1)
            add_curve(lambda xv, m=m, x1=x1, y1=y1: m * (xv - x1) + y1, "=", None, o, color)

        elif kind in ("point", "open point", "points"):
            for name, px, py in it["coords"]:
                if not (xmin <= px <= xmax and ymin <= py <= ymax):
                    continue
                dots.append(_dot(px, py, color, open_=kind == "open point"))
                text = o.get("label") if kind != "points" else None
                text = text or (_point_name(name) if name else None)
                if text:
                    h = "east" if px > xmin + 0.8 * xr else "west"
                    v = "north" if py > ymin + 0.88 * yr else "south"
                    nodes.append(_label_node(px, py, text, "black", f"{v} {h}"))

        elif kind in ("segment", "vector"):
            (_, x1, y1), (_, x2, y2) = it["coords"]
            tip = ", -{Stealth[length=6pt, width=4.5pt]}" if kind == "vector" else ""
            draws.append(rf"\draw[{_line_style(o, color)}{tip}] {_path([(x1, y1), (x2, y2)])};")
            for name, px, py in it["coords"]:
                if kind == "segment":
                    dots.append(_dot(px, py, color, r="1.7pt"))
                if name:
                    ox, oy = (px - x2, py - y2) if (px, py) == (x1, y1) else (px - x1, py - y1)
                    ang = math.degrees(math.atan2(oy / yr * H, ox / xr * W))
                    anchor = ["west", "south west", "south", "south east", "east",
                              "north east", "north", "north west"][int(round(ang / 45.0)) % 8]
                    nodes.append(_label_node(px, py, _point_name(name), "black", anchor))
            if o.get("label"):
                curve_label([[(x1, y1), (x2, y2)]], color, o["label"])

        elif kind == "polygon":
            pts = [(px, py) for _, px, py in it["coords"]]
            if o.get("shade", True):
                fills.append(rf"\filldraw[{_line_style(o, color)}, fill={color}, fill opacity=0.10] "
                             f"{_path(pts)} -- cycle;")
            else:
                draws.append(rf"\draw[{_line_style(o, color)}] {_path(pts)} -- cycle;")
            cx = sum(p[0] for p in pts) / len(pts)
            cy = sum(p[1] for p in pts) / len(pts)
            for name, px, py in it["coords"]:
                if not name:
                    continue
                dots.append(_dot(px, py, color, r="1.6pt"))
                ang = math.degrees(math.atan2((py - cy) / yr * H, (px - cx) / xr * W))
                sector = int(round(ang / 45.0)) % 8
                anchor = ["west", "south west", "south", "south east",
                          "east", "north east", "north", "north west"][sector]
                nodes.append(_label_node(px, py, _point_name(name), "black", anchor))
            if o.get("label"):
                nodes.append(_label_node(cx, cy, o["label"], color, "center"))

        elif kind == "circle":
            _, hx, hy = it["coords"][0]
            r = it["radius"]
            pts = [(hx + r * math.cos(2 * math.pi * k / 180), hy + r * math.sin(2 * math.pi * k / 180))
                   for k in range(180)]
            draws.append(rf"\draw[{_line_style(o, color)}] {_path(pts)} -- cycle;")
            if o.get("label"):
                a = math.radians(40)
                nodes.append(_label_node(hx + r * math.cos(a), hy + r * math.sin(a),
                                         o["label"], color, "south west"))

        elif kind == "text":
            _, tx, ty = it["coords"][0]
            nodes.append(rf"\node[font=\small, text={color}] at ({_num(tx)},{_num(ty)}) "
                         f"{{{inline_format(it['text'])}}};")

    body = []
    if g.get("polar"):  # grid: polar -> circles every x step, rays every 30 (15) degrees
        rmax = max(math.hypot(px, py) for px in (xmin, xmax) for py in (ymin, ymax))
        rs = xstep
        circ = [rf"(0,0) circle[radius={_num(k * rs)}]" for k in range(1, int(rmax / rs) + 2)]
        rays = [f"(0,0) -- ({_num(rmax * math.cos(math.radians(a)))},{_num(rmax * math.sin(math.radians(a)))})"
                for a in [k * g["polar"] for k in range(int(round(360 / g["polar"])))]]
        fills.insert(0, r"\draw[draw=black!17, line width=0.35pt] " + " ".join(circ + rays) + ";")
    if fills or draws:
        body.append(r"\begin{scope}")
        body.append(f"\\clip ({_num(xmin)},{_num(ymin)}) rectangle ({_num(xmax)},{_num(ymax)});")
        body += fills + draws
        body.append(r"\end{scope}")
    place_labels()
    dots.sort(key=lambda d: 0 if d.startswith("\\filldraw[fill=white") else 1)
    body += dots + nodes
    return (
        "\\begin{tikzpicture}[baseline=(current bounding box.north)]\n"
        "\\begin{axis}[\n  " + ",\n  ".join(opts) + "\n]\n"
        + "\n".join(body)
        + "\n\\end{axis}\n\\end{tikzpicture}"
    )


def _same_fn(f1, f2, probe) -> bool:
    for xv in probe:
        a, b = f1(xv), f2(xv)
        if (a is None) != (b is None):
            return False
        if a is not None and abs(a - b) > 1e-9 * (1 + abs(a)):
            return False
    return True


def _graph_new_colors(items, cycle, xwin):
    """Colors for shade / riemann / tangent / ... items. A curve these items refer to
    is drawn automatically unless the graph already has a 'y = ...' line for the same
    function (then the item shares that curve's color)."""
    xmin, xmax = xwin
    probe = [xmin + (xmax - xmin) * (k + 0.37) / 9 for k in range(9)]
    known = [(it["f"], it["_color"]) for it in items
             if it["kind"] == "curve" and it["rel"] == "=" and it["domain"] is None]

    def fn_color(f, explicit=None):
        for g2, c in known:
            if _same_fn(f, g2, probe):
                return c, False
        c = explicit or next(cycle)
        known.append((f, c))
        return c, True

    for it in items:
        if it["kind"] != "new":
            continue
        t, o = it["type"], it["opts"]
        it["_auto"] = []
        if t == "shade":
            if it["between"]:
                cs = [fn_color(f) for f in it["fns"]]
                it["_auto"] = [(f, c) for f, (c, d) in zip(it["fns"], cs) if d]
                it["_color"] = o.get("color") or "wsgold"
            else:
                c, d = fn_color(it["fns"][0], o.get("color"))
                it["_auto"] = [(it["fns"][0], c)] if d else []
                it["_color"] = o.get("color") or c
        elif t == "riemann":
            c, d = fn_color(it["fns"][0])
            it["_auto"] = [(it["fns"][0], c)] if d else []
            it["_color"] = o.get("color") or ("wsorange" if c != "wsorange" else "wsgreen")
        elif t in ("tangent", "secant"):
            c, d = fn_color(it["fns"][0])
            it["_auto"] = [(it["fns"][0], c)] if d else []
            it["_color"] = o.get("color") or next(cycle)
        elif t == "slopefield":
            it["_color"] = o.get("color") or "black!60"
            it["_sol"] = [next(cycle) for _ in it["through"]]
        else:  # solution, parametric, polar, implicit
            it["_color"] = o.get("color") or next(cycle)
            if t == "solution":
                it["_sol"] = [it["_color"]] * len(it["through"])


def _simplify_any(pts, xr, yr):
    """_simplify, also for closed loops (whose first and last points coincide)."""
    if len(pts) > 4 and math.hypot((pts[0][0] - pts[-1][0]) / xr, (pts[0][1] - pts[-1][1]) / yr) < 1e-6:
        mid = len(pts) // 2
        return _simplify(pts[: mid + 1], xr, yr) + _simplify(pts[mid:], xr, yr)[1:]
    return _simplify(pts, xr, yr)


def _contour(F, x0, x1, y0, y1, nx, ny):
    """Marching squares for F(x, y) = 0 on an nx-by-ny grid -> list of polylines."""
    xs = [x0 + (x1 - x0) * i / nx for i in range(nx + 1)]
    ys = [y0 + (y1 - y0) * j / ny for j in range(ny + 1)]
    V = [[F(x, y) for x in xs] for y in ys]
    pts, bad = {}, set()

    def cross(key):
        if key in pts or key in bad:
            return key not in bad
        kind, i, j = key
        if kind == "h":
            va, vb, xa, xb, ya, yb = V[j][i], V[j][i + 1], xs[i], xs[i + 1], ys[j], ys[j]
        else:
            va, vb, xa, xb, ya, yb = V[j][i], V[j + 1][i], xs[i], xs[i], ys[j], ys[j + 1]
        t = va / (va - vb) if va != vb else 0.5
        px, py = xa + t * (xb - xa), ya + t * (yb - ya)
        fv = F(px, py)
        if fv is None or abs(fv) > max(abs(va), abs(vb)):  # a pole, not a root
            bad.add(key)
            return False
        pts[key] = (px, py)
        return True

    adj = {}

    def link(k1, k2):
        if cross(k1) and cross(k2):
            adj.setdefault(k1, []).append(k2)
            adj.setdefault(k2, []).append(k1)

    for j in range(ny):
        for i in range(nx):
            c = (V[j][i], V[j][i + 1], V[j + 1][i + 1], V[j + 1][i])
            if None in c:
                continue
            sg = [v >= 0 for v in c]
            if all(sg) or not any(sg):
                continue
            E = {"b": ("h", i, j), "r": ("v", i + 1, j), "t": ("h", i, j + 1), "l": ("v", i, j)}
            # edges between corner k and k+1: 0-1 bottom, 1-2 right, 2-3 top, 3-0 left
            ce = [e for e, (p, q) in zip("brtl", ((0, 1), (1, 2), (2, 3), (3, 0))) if sg[p] != sg[q]]
            if len(ce) == 2:
                link(E[ce[0]], E[ce[1]])
            else:  # saddle: decide by the centre value
                vc = F((xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2)
                if vc is not None and (vc >= 0) == sg[0]:
                    link(E["b"], E["r"])
                    link(E["t"], E["l"])
                else:
                    link(E["l"], E["b"])
                    link(E["r"], E["t"])
    lines, seen = [], set()
    starts = [k for k, v in adj.items() if len(v) == 1] + list(adj)
    for st in starts:
        if st in seen:
            continue
        chain, prev, cur = [st], None, st
        seen.add(st)
        while True:
            nxt = next((k for k in adj[cur] if k != prev and k not in seen), None)
            if nxt is None:
                if len(chain) > 2 and st in adj[cur]:
                    chain.append(st)  # closed loop
                break
            chain.append(nxt)
            seen.add(nxt)
            prev, cur = cur, nxt
        if len(chain) >= 2:
            lines.append([pts[k] for k in chain])
    return lines


def _render_graph_new(it, ctx):
    xmin, xmax, ymin, ymax = ctx["xmin"], ctx["xmax"], ctx["ymin"], ctx["ymax"]
    W, H, band = ctx["W"], ctx["H"], ctx["band"]
    fills, draws, dots, nodes = ctx["fills"], ctx["draws"], ctx["dots"], ctx["nodes"]
    xr, yr = xmax - xmin, ymax - ymin
    t, o, color = it["type"], it["opts"], it["_color"]
    for f, c in it.get("_auto", []):
        ctx["add_curve"](f, "=", None, {}, c)

    def clamp(v):
        return min(max(v, band[0]), band[1])

    def region_point(top, bot, lo, hi):
        """Centre of the largest clear box inside the region (labels go there)."""
        K = 60
        xs_ = [lo + (hi - lo) * (k + 0.5) / K for k in range(K)]
        TB = []
        for xv in xs_:
            a, b = top(xv), bot(xv)
            TB.append(None if a is None or b is None else (min(clamp(a), clamp(b)), max(clamp(a), clamp(b))))
        cw = (hi - lo) / K / xr * W
        best, at = -1.0, None
        for k, tb in enumerate(TB):
            if tb is None:
                continue
            for frac in (0.5, 0.35, 0.65):
                yv = tb[0] + frac * (tb[1] - tb[0])
                vert = min(tb[1] - yv, yv - tb[0]) / yr * H
                jl = k
                while jl - 1 >= 0 and TB[jl - 1] and TB[jl - 1][0] <= yv <= TB[jl - 1][1]:
                    jl -= 1
                jr = k
                while jr + 1 < K and TB[jr + 1] and TB[jr + 1][0] <= yv <= TB[jr + 1][1]:
                    jr += 1
                horiz = (min(k - jl, jr - k) + 0.5) * cw
                score = min(vert, 0.6 * horiz)
                if score > best + 1e-9:
                    best, at = score, (xs_[k], yv)
        return at

    def label_at(pt, text):
        if pt and text:
            nodes.append(rf"\node[font=\small, text=black, inner sep=1pt] at ({_num(pt[0])},{_num(pt[1])}) "
                         f"{{{inline_format(text)}}};")

    def draw_path(pts, c, opts=o, dashed=False, extra=""):
        for p in _clip_y(pts, *band):
            draws.append(rf"\draw[{_line_style(opts, c, dashed)}{extra}] {_path(_simplify_any(p, xr, yr))};")

    def opt_num(key, default):
        if key not in o:
            return default
        v = o[key]
        return const_value(v) if isinstance(v, str) else default

    if t == "shade":
        f = it["fns"][0]
        gfn = it["fns"][1] if it["between"] else (lambda xv: 0.0)
        a, b = it["a"], it["b"]
        if a is None:  # between two curves, no interval: their outermost crossings
            h = lambda xv: None if f(xv) is None or gfn(xv) is None else f(xv) - gfn(xv)  # noqa: E731
            roots, prev = [], None
            for k in range(2001):
                xv = xmin + xr * k / 2000
                hv = h(xv)
                if hv is not None and prev is not None and (hv == 0 or (hv > 0) != (prev[1] > 0)):
                    lo_, hi_ = prev[0], xv
                    for _ in range(50):
                        mid = (lo_ + hi_) / 2
                        hm = h(mid)
                        if hm is None:
                            break
                        lo_, hi_ = (mid, hi_) if (hm > 0) == (prev[1] > 0) else (lo_, mid)
                    if not roots or abs(roots[-1] - lo_) > 1e-6 * xr:
                        roots.append((lo_ + hi_) / 2)
                prev = (xv, hv) if hv is not None and hv != 0 else (prev if hv == 0 else None)
            if len(roots) < 2:
                raise WorksheetError("the curves don't cross twice in the window — add 'from a to b'")
            a, b = roots[0], roots[-1]
        lo, hi = max(a, xmin), min(b, xmax)
        if lo >= hi:
            raise WorksheetError("the interval is outside the x window")
        N = 400
        runs, cur = [], []
        for k in range(N + 1):
            xv = lo + (hi - lo) * k / N
            ya, yb = f(xv), gfn(xv)
            if ya is None or yb is None:
                if len(cur) >= 2:
                    runs.append(cur)
                cur = []
                continue
            cur.append((xv, clamp(ya), clamp(yb)))
        if len(cur) >= 2:
            runs.append(cur)
        if not runs:
            raise WorksheetError("the curve is undefined over that whole interval")
        neg = "wsred" if color != "wsred" else "wsorange"  # 'signed': the part below the axis
        for run in runs:
            poly = (_simplify([(p[0], p[1]) for p in run], xr, yr)
                    + _simplify([(p[0], p[2]) for p in run], xr, yr)[::-1])
            path = _path(poly) + " -- cycle"
            if o.get("signed") and not it["between"]:
                for c, (c0, c1) in ((color, (0, band[1])), (neg, (band[0], 0))):
                    fills.append(r"\begin{scope}" + f"\\clip ({_num(xmin)},{_num(c0)}) rectangle "
                                 f"({_num(xmax)},{_num(c1)}); " + rf"\fill[{c}, fill opacity=0.22] {path};"
                                 + r"\end{scope}")
            else:
                fills.append(rf"\fill[{color}, fill opacity=0.22] {path};")
        if not o.get("noedges"):
            for xe in (a, b):
                if xmin <= xe <= xmax:
                    ya, yb = f(xe), gfn(xe)
                    if ya is not None and yb is not None and abs(ya - yb) > 1e-9 * yr:
                        draws.append(rf"\draw[draw={color}, line width=0.6pt] ({_num(xe)},{_num(clamp(yb))}) "
                                     f"-- ({_num(xe)},{_num(clamp(ya))});")
        label_at(region_point(f, gfn, lo, hi), o.get("label"))

    elif t == "riemann":
        f, a, b, n, meth = it["fns"][0], it["a"], it["b"], it["n"], it["method"]
        dx = (b - a) / n
        shapes, pts = [], []
        for i in range(n):
            x0, x1 = a + i * dx, a + (i + 1) * dx
            if meth == "trap":
                y0, y1 = f(x0), f(x1)
                if y0 is None or y1 is None:
                    raise WorksheetError(f"the curve is undefined at an endpoint of [{_num(x0)}, {_num(x1)}]")
                shapes.append(f"({_num(x0)},0) -- ({_num(x1)},0) -- ({_num(x1)},{_num(clamp(y1))}) -- "
                              f"({_num(x0)},{_num(clamp(y0))}) -- cycle")
                pts += [(x0, y0), (x1, y1)]
                continue
            if meth in ("upper", "lower"):
                vals = [(f(x0 + dx * k / 40), x0 + dx * k / 40) for k in range(41)]
                vals = [(v, xv) for v, xv in vals if v is not None]
                if not vals:
                    raise WorksheetError(f"the curve is undefined on [{_num(x0)}, {_num(x1)}]")
                h, xs_ = (max if meth == "upper" else min)(vals)
            else:
                xs_ = {"left": x0, "right": x1, "mid": (x0 + x1) / 2}[meth]
                h = f(xs_)
                if h is None:
                    raise WorksheetError(f"the curve is undefined at x = {_num(xs_)}")
            shapes.append(f"({_num(x0)},0) rectangle ({_num(x1)},{_num(clamp(h))})")
            pts.append((xs_, h))
        fills.append(rf"\filldraw[draw={color}, line width=0.75pt, line join=round, fill={color}, "
                     rf"fill opacity=0.2] " + " ".join(shapes) + ";")
        if o.get("dots"):
            for px, py in pts:
                if ymin <= py <= ymax:
                    dots.append(_dot(px, py, color, r="1.6pt"))
        label_at(region_point(f, lambda xv: 0.0, a, b), o.get("label"))

    elif t in ("slopefield", "solution"):
        rhs = it["rhs"]
        if t == "slopefield":
            dens = opt_num("density", 1.0)
            if dens <= 0:
                raise WorksheetError("density must be positive")
            sx = sy = opt_num("step", 0.0)
            if sx <= 0:
                sx, sy = ctx["xstep"] / dens, ctx["ystep"] / dens
            nseg = (xr / sx + 1) * (yr / sy + 1)
            if nseg > 2500:
                raise WorksheetError(f"that is {int(nseg)} segments — use a larger step (step: {_num(sx * 2)})")
            L = 0.36 * min(sx / xr * W, sy / yr * H)  # half-length, inches
            segs = []
            for i in range(math.ceil(xmin / sx + 0.3), math.floor(xmax / sx - 0.3) + 1):
                for j in range(math.ceil(ymin / sy + 0.3), math.floor(ymax / sy - 0.3) + 1):
                    px, py = i * sx, j * sy
                    m = rhs(px, py)
                    if m is None:
                        continue
                    ux, uy = W / xr, m * H / yr
                    nr = math.hypot(ux, uy)
                    ddx, ddy = ux / nr * L * xr / W, uy / nr * L * yr / H
                    segs.append(f"({_num(px - ddx)},{_num(py - ddy)}) -- ({_num(px + ddx)},{_num(py + ddy)})")
            if segs:
                draws.insert(0, rf"\draw[draw={color}, line width=0.6pt, line cap=round] "
                             + "\n    ".join(segs) + ";")
        h0 = xr / 500
        ratio = (H / yr) / (W / xr)
        for (x0, y0), c in zip(it["through"], it["_sol"]):
            if rhs(x0, y0) is None:
                raise WorksheetError(f"dy/dx is undefined at ({_num(x0)}, {_num(y0)})")
            sides = []
            for sgn in (-1, 1):
                x, y, run = x0, y0, [(x0, y0)]
                for _ in range(6000):
                    m = rhs(x, y)
                    if m is None:
                        break
                    sc = 1 / math.sqrt(1 + (m * ratio) ** 2)
                    if sc < 2e-3:
                        break  # vertical tangent: the solution y(x) ends here
                    hh = sgn * h0 * sc
                    k1 = m
                    k2 = rhs(x + hh / 2, y + hh / 2 * k1)
                    k3 = rhs(x + hh / 2, y + hh / 2 * k2) if k2 is not None else None
                    k4 = rhs(x + hh, y + hh * k3) if k3 is not None else None
                    if k4 is None:
                        break
                    x, y = x + hh, y + hh * (k1 + 2 * k2 + 2 * k3 + k4) / 6
                    run.append((x, y))
                    if not (xmin - h0 <= x <= xmax + h0) or not (ymin - yr <= y <= ymax + yr):
                        break
                sides.append(run)
            curve = sides[0][::-1] + sides[1][1:]
            co = dict(o)
            co.pop("color", None)
            draw_path(curve, c, co)
            if xmin <= x0 <= xmax and ymin <= y0 <= ymax:
                dots.append(_dot(x0, y0, c))
            if o.get("label") and t == "solution":
                ctx["curve_label"](_clip_y(curve, *band), c, o["label"])

    elif t in ("parametric", "polar"):
        if t == "parametric":
            fx, fy = it["fx"], it["fy"]
        else:
            fr = it["fr"]
            fx = lambda th, fr=fr: None if fr(th) is None else fr(th) * math.cos(th)  # noqa: E731
            fy = lambda th, fr=fr: None if fr(th) is None else fr(th) * math.sin(th)  # noqa: E731
        lo, hi = it["lo"], it["hi"]
        n = int(opt_num("samples", 1200))
        cx, cy = (xmin + xmax) / 2, (ymin + ymax) / 2
        runs, cur = [], []
        for k in range(n + 1):
            tv = lo + (hi - lo) * k / n
            x, y = fx(tv), fy(tv)
            if x is None or y is None or abs(x - cx) > 2 * xr or abs(y - cy) > 2 * yr or (
                    cur and math.hypot((x - cur[-1][0]) / xr, (y - cur[-1][1]) / yr) > 0.3):
                if len(cur) >= 2:
                    runs.append(cur)
                cur = [] if x is None or y is None or abs(x - cx) > 2 * xr or abs(y - cy) > 2 * yr else [(x, y)]
                continue
            cur.append((x, y))
        if len(cur) >= 2:
            runs.append(cur)
        if not runs:
            raise WorksheetError("nothing to draw — the curve is undefined or outside the window")
        pieces = []
        for run in runs:
            pieces.append(run)
            draws.append(rf"\draw[{_line_style(o, color)}] {_path(_simplify_any(run, xr, yr))};")
        allp = [q for r in runs for q in r]
        closed_ = math.hypot((runs[0][0][0] - runs[-1][-1][0]) / xr, (runs[0][0][1] - runs[-1][-1][1]) / yr) < 0.02
        ctx["curve_label"]([_simplify_any(r, xr, yr) for r in runs], color, o.get("label"),
                           (sum(q[0] for q in allp) / len(allp), sum(q[1] for q in allp) / len(allp))
                           if closed_ else None)
        if o.get("arrows"):
            ppts = [(p[0] / xr * W * 72.27, p[1] / yr * H * 72.27) for p in max(runs, key=len)]
            run = max(runs, key=len)
            seg = [math.dist(a_, b_) for a_, b_ in zip(ppts, ppts[1:])]
            total = sum(seg)
            closed = math.dist(ppts[0], ppts[-1]) < 1.0
            cnt = int(o["arrows"]) if isinstance(o["arrows"], str) and o["arrows"].isdigit() else (3 if closed else 2)
            cum = [0.0]
            for d in seg:
                cum.append(cum[-1] + d)
            for k in range(cnt):
                target = total * (k + 0.5) / cnt
                idx = next(i for i, cv in enumerate(cum) if cv >= target)
                back = next((i for i in range(idx, -1, -1) if cum[idx] - cum[i] >= 5), 0)
                if back == idx:
                    continue
                (x1, y1), (x2, y2) = run[back], run[idx]
                draws.append(rf"\draw[draw={color}, line width=1.1pt, -{{Stealth[length=7pt, width=5.5pt]}}] "
                             f"({_num(x1)},{_num(y1)}) -- ({_num(x2)},{_num(y2)});")
        if o.get("dots"):
            for px, py in (runs[0][0], runs[-1][-1]):
                if xmin <= px <= xmax and ymin <= py <= ymax:
                    dots.append(_dot(px, py, color))

    elif t == "implicit":
        aspect = W / H
        nx = int(220 if aspect >= 1 else 220 * aspect)
        ny = int(220 if aspect <= 1 else 220 / aspect)
        lines = _contour(it["F"], xmin - 0.003 * xr, xmax + 0.003 * xr,
                         ymin - 0.003 * yr, ymax + 0.003 * yr, max(nx, 40), max(ny, 40))
        if not lines:
            raise WorksheetError("the curve doesn't pass through the window")
        pieces = []
        for ln in lines:
            for p in _clip_y(ln, *band):
                p = _simplify_any(p, xr, yr)
                pieces.append(p)
                draws.append(rf"\draw[{_line_style(o, color)}] {_path(p)};")
        allp = [q for p in pieces for q in p]
        ctx["curve_label"](pieces, color, o.get("label"),
                           (sum(q[0] for q in allp) / len(allp), sum(q[1] for q in allp) / len(allp)))

    elif t in ("tangent", "secant"):
        f = it["fns"][0]
        if t == "tangent":
            a = it["a"]
            ya = f(a)
            hh = 1e-5 * max(1.0, abs(a))
            fp, fm = f(a + hh), f(a - hh)
            if ya is None or fp is None or fm is None:
                raise WorksheetError(f"the curve isn't defined around x = {_num(a)}")
            right, left = (fp - ya) / hh, (ya - fm) / hh
            if abs(right - left) > 1e-3 * (1 + abs(right) + abs(left)):
                raise WorksheetError(f"the curve has a corner or cusp at x = {_num(a)} — no tangent line")
            m = (fp - fm) / (2 * hh)
            pts_on = [(a, ya)]
        else:
            a, b = it["a"], it["b"]
            ya, yb = f(a), f(b)
            if ya is None or yb is None:
                raise WorksheetError("the curve is undefined at one of the two x-values")
            m = (yb - ya) / (b - a)
            pts_on = [(a, ya), (b, yb)]
        if "length" in o and t == "tangent":
            L = opt_num("length", xr)
            x1, x2 = a - L / 2, a + L / 2
        elif o.get("segment") and t == "secant":
            x1, x2 = it["a"], it["b"]
        else:
            x1, x2 = xmin, xmax
        line = [(x1, ya + m * (x1 - a)), (x2, ya + m * (x2 - a))]
        pieces = _clip_y(line, *band)
        for p in pieces:
            draws.append(rf"\draw[{_line_style(o, color)}] {_path(p)};")
        ctx["curve_label"](pieces, color, o.get("label"))
        for px, py in pts_on:
            if xmin <= px <= xmax and ymin <= py <= ymax:
                dots.append(_dot(px, py, color))


# ---------------------------------------------------------------------
# Geometry figures: [figure] ... [/figure]
#
# Unlike [graph] (a coordinate plane with axes), a figure is a plain
# geometry diagram: shapes are placed by exact coordinates or *constructed
# from measurements* (SSS / SAS / ASA triangles, rectangles by width and
# height, ...), every point is computed in a true-to-scale coordinate frame,
# and the whole drawing is then scaled uniformly to the requested size — so
# a 3-4-5 triangle really is a 3-4-5 triangle and a 60-degree angle really
# looks like 60 degrees. Annotations (side lengths / names, angle measures,
# congruence tick marks, congruent-angle arcs, right-angle squares,
# parallel arrows) are computed in paper units so they look identical at
# any figure size.
# ---------------------------------------------------------------------

FIGURE_OPEN_RE = re.compile(r"^\s*\[figure\]\s*$", re.IGNORECASE)
FIGURE_CLOSE_RE = re.compile(r"^\s*\[/figure\]\s*$", re.IGNORECASE)

_FIG_SIZE_IN = {"small": 1.6, "medium": 2.5, "large": 3.5}
_PT_IN = 1 / 72.27  # inches per TeX point

_PNAME = r"[A-Z](?:_?\d+)?'*"                     # A, B', P1, P_1, A1'
_PNAME_RUN_RE = re.compile(rf"(?:{_PNAME})+(?![A-Za-z])")
_PNAME_ONE_RE = re.compile(_PNAME)
_REF_FILLER = {"to", "and", "from", "through", "of", "on"}
_NUMTOK = r"[^\s,\]]+"
_FIG_SETTING_RE = re.compile(r"^(size|title|labels|grid|rotate|rotation)\s*:\s*(.*)$", re.IGNORECASE)
_FIG_KINDS = (
    "points", "point", "right triangle", "triangle", "rectangle", "square", "parallelogram",
    "rhombus", "trapezoid", "trapezium", "regular", "polygon", "quadrilateral", "pentagon",
    "hexagon", "circle", "arc", "sector", "segment", "line", "ray", "vector", "side",
    "right angle", "angle", "text",
)
_FIG_KIND_RE = re.compile(
    r"^(" + "|".join(k.replace(" ", r"\s+") for k in _FIG_KINDS) + r")\b\s*(.*)$", re.IGNORECASE
)


def _fig_name_tex(name: str) -> str:
    """'A' -> $A$, "A'" -> $A'$, 'P1' / 'P_1' -> $P_{1}$."""
    m = re.match(r"^([A-Z])_?(\d*)('*)$", name)
    if not m:
        return name
    sub = f"_{{{m.group(2)}}}" if m.group(2) else ""
    return f"${m.group(1)}{sub}{m.group(3)}$"


def _ang(dx: float, dy: float) -> float:
    return math.degrees(math.atan2(dy, dx))


def _fmt_len(v: float) -> str:
    """Pretty exact-ish length: 5, 4.5, $\\sqrt{34}$, $3\\sqrt{2}$, else 2 decimals."""
    if abs(v - round(v)) < 1e-6:
        return str(int(round(v)))
    sq = v * v
    if abs(sq - round(sq)) < 1e-6 and 1 < round(sq) <= 2000:
        n = int(round(sq))
        k = 1
        for f in range(int(math.isqrt(n)), 1, -1):
            if n % (f * f) == 0:
                k = f
                break
        m = n // (k * k)
        return f"${k if k > 1 else ''}\\sqrt{{{m}}}$"
    if abs(v * 10 - round(v * 10)) < 1e-6:
        return f"{v:.1f}"
    return f"{v:.2f}".rstrip("0").rstrip(".")


def _fmt_deg(v: float) -> str:
    s = str(int(round(v))) if abs(v - round(v)) < 0.05 else f"{v:.1f}"
    return f"${s}^{{\\circ}}$"


class _Figure:
    def __init__(self):
        self.pts = {}            # name -> (x, y)
        self.internal = set()    # auto-named anonymous coordinates (never labeled)
        self.hidden = set()
        self.dot = set()         # points that get a dot
        self.declared = set()    # points made with a 'point' line (always dotted)
        self.shown = []          # points that get a name label (in order)
        self.name_text = {}      # custom label text for a point
        self.nolabel = set()
        self.items = []
        self.polys = []          # vertex-name lists of every drawn polygon
        self.size = _FIG_SIZE_IN["medium"]
        self.title = None
        self.labels = True
        self.grid = None
        self.rotate = 0.0
        self._anon = 0
        self.size_set = False
        self.numberlines = []    # [figure] numberline from a to b (+ points/rays/segments on it)

    # -- points ---------------------------------------------------------
    def define(self, name, x, y):
        old = self.pts.get(name)
        if old is not None and math.dist(old, (x, y)) > 1e-7 * max(1.0, abs(x), abs(y)):
            raise WorksheetError(
                f"point {name} already exists at ({_num(old[0])}, {_num(old[1])}) — "
                f"use a new name (shapes that share a point must agree on where it is)")
        self.pts[name] = (float(x), float(y))

    def anon(self, x, y):
        self._anon += 1
        name = f"#{self._anon}"
        self.define(name, x, y)
        self.internal.add(name)
        return name

    def get(self, name):
        if name not in self.pts:
            raise WorksheetError(f"point {name} hasn't been defined yet — give it coordinates, "
                                 f"e.g. {name}(0, 0), or define it on an earlier line")
        return self.pts[name]

    def show(self, name, dot=False):
        if name in self.internal or name in self.hidden:
            return
        if name not in self.shown:
            self.shown.append(name)
        if dot:
            self.dot.add(name)

    # -- reference scanning ---------------------------------------------
    def refs(self, s: str):
        """Read leading point references: 'A(0,0) B (3, 4)', 'ABC', '(1, 2) to (3, 4)'.

        Returns (names, rest). Names given with coordinates are (re)defined;
        bare names may still be undefined (the caller decides). Stops at the
        first token that isn't a point reference ('AB=6', 'radius', '40°', ...).
        """
        names, i = [], 0
        while True:
            while i < len(s) and (s[i].isspace() or s[i] == ","):
                i += 1
            if i >= len(s):
                break
            if s[i] == "(":
                j = _match_paren(s, i)
                if len(_split_top(s[i + 1:j], ",")) != 2:
                    break  # '(2x+10)°' is label text, not a point
                x, y = self._pair(s[i + 1:j], s[i:j + 1])
                names.append(self.anon(x, y))
                i = j + 1
                continue
            w = re.match(r"[a-z]+\b", s[i:])
            if w and w.group() in _REF_FILLER:
                # only skip a filler word if a point reference follows it
                k = i + w.end()
                nxt = s[k:].lstrip()
                if nxt[:1] == "(" or _PNAME_RUN_RE.match(nxt):
                    i = k
                    continue
                break
            m = _PNAME_RUN_RE.match(s, i)
            if not m:
                break
            after = s[m.end():].lstrip()
            if after.startswith("=") and names:
                break  # 'AB=6' is a measurement, not a reference
            run = m.group()
            if after.startswith("("):
                if not re.fullmatch(_PNAME, run):
                    raise WorksheetError(f"'{run}(...)': give coordinates to one point at a time")
                k = s.index("(", m.end())
                j = _match_paren(s, k)
                self.define(run, *self._pair(s[k + 1:j], s[k:j + 1]))
                names.append(run)
                i = j + 1
                continue
            names += _PNAME_ONE_RE.findall(run)
            i = m.end()
        return names, s[i:].strip()

    @staticmethod
    def _pair(inner, whole):
        parts = _split_top(inner, ",")
        if len(parts) != 2:
            raise WorksheetError(f"expected a point like (2, -3), got '{whole}'")
        return const_value(parts[0]), const_value(parts[1])


def _kw(rest: str, *keys):
    """Value after a keyword: 'width 6', 'height: 4', 'radius=3' -> float or None."""
    for key in keys:
        m = re.search(rf"(?<![A-Za-z]){key}(?![A-Za-z])\s*[:=]?\s*({_NUMTOK})", rest, re.IGNORECASE)
        if m:
            return const_value(m.group(1).rstrip("°"))
    return None


def _solve_triangle(names, rest):
    """Solve a triangle from any determining set of sides/angles.

    names = [P, Q, R]; sides are written 'PQ=5', angles 'angle P=40'
    (also '∠P=40', 'm∠P = 40°'). 'sides 5 6 7' means PQ, QR, RP.
    Returns local coordinates with P at the origin and Q on the +x axis.
    """
    P, Q, R = names
    ang = {}
    rest2 = rest
    for m in re.finditer(rf"(?:\bangle\s*|m?∠\s*|\\angle\s*)({_PNAME})\s*[:=]\s*({_NUMTOK})", rest):
        if m.group(1) not in names:
            raise WorksheetError(f"angle {m.group(1)} isn't a vertex of triangle {P}{Q}{R}")
        ang[m.group(1)] = const_value(m.group(2).rstrip("°"))
        rest2 = rest2.replace(m.group(0), " ")
    opp = {frozenset((Q, R)): P, frozenset((P, R)): Q, frozenset((P, Q)): R}
    side = {}  # keyed by the OPPOSITE vertex
    for m in re.finditer(rf"\b({_PNAME})({_PNAME})\s*[:=]\s*({_NUMTOK})", rest2):
        key = frozenset((m.group(1), m.group(2)))
        if key not in opp:
            raise WorksheetError(f"{m.group(1)}{m.group(2)} isn't a side of triangle {P}{Q}{R}")
        side[opp[key]] = const_value(m.group(3))
    sm = re.search(rf"\bsides?\s*[:=]?\s*({_NUMTOK})[\s,]+({_NUMTOK})[\s,]+({_NUMTOK})", rest2)
    if sm:
        side[R], side[P], side[Q] = (const_value(sm.group(k)) for k in (1, 2, 3))
    if any(v <= 0 for v in side.values()) or any(not 0 < v < 180 for v in ang.values()):
        raise WorksheetError("side lengths must be positive and angles between 0 and 180")

    V = [P, Q, R]
    rad = math.radians
    for _ in range(6):
        if len(ang) == 2:
            missing = next(v for v in V if v not in ang)
            ang[missing] = 180 - sum(ang.values())
            if ang[missing] <= 0:
                raise WorksheetError("those angles add up to 180° or more")
        for v in V:  # SAS: angle with both adjacent sides -> opposite side
            o1, o2 = [w for w in V if w != v]
            if v in ang and v not in side and o1 in side and o2 in side:
                side[v] = math.sqrt(side[o1] ** 2 + side[o2] ** 2
                                    - 2 * side[o1] * side[o2] * math.cos(rad(ang[v])))
        if len(side) == 3:
            a, b, c = side[P], side[Q], side[R]
            if a + b <= c or a + c <= b or b + c <= a:
                raise WorksheetError(f"sides {_fmt_len(c)}, {_fmt_len(a)}, {_fmt_len(b)} "
                                     f"can't form a triangle (triangle inequality)")
            for v in V:
                o1, o2 = [w for w in V if w != v]
                cosv = (side[o1] ** 2 + side[o2] ** 2 - side[v] ** 2) / (2 * side[o1] * side[o2])
                ang.setdefault(v, math.degrees(math.acos(max(-1, min(1, cosv)))))
            break
        pair = next((v for v in V if v in ang and v in side), None)
        if pair:  # law of sines
            k = side[pair] / math.sin(rad(ang[pair]))
            for v in V:
                if v in ang and v not in side:
                    side[v] = k * math.sin(rad(ang[v]))
                elif v in side and v not in ang:
                    s = side[v] / k
                    if s > 1 + 1e-9:
                        raise WorksheetError("no triangle has those measurements (SSA with no solution)")
                    ang[v] = math.degrees(math.asin(min(1.0, s)))  # SSA: the acute choice
    if len(side) < 3 or len(ang) < 3:
        raise WorksheetError(
            f"not enough to pin down triangle {P}{Q}{R} — give 3 sides ({P}{Q}=5 {Q}{R}=6 {R}{P}=7), "
            f"2 sides and the angle between them, or 2 angles and a side "
            f"(or coordinates: triangle {P}(0,0) {Q}(4,0) {R}(1,3))")
    c, b, A = side[R], side[Q], rad(ang[P])
    return [(0.0, 0.0), (c, 0.0), (b * math.cos(A), b * math.sin(A))]


def _shape_local(kind, names, rest):
    """Local coordinates for a measured shape: first vertex at the origin,
    second on the +x axis, the rest above (counterclockwise)."""
    n = len(names)
    if kind == "triangle":
        return _solve_triangle(names, rest)
    if kind == "right triangle":
        legs = re.search(rf"\blegs?\s*[:=]?\s*({_NUMTOK})[\s,]+({_NUMTOK})", rest)
        if not legs:
            raise WorksheetError("right triangle needs its legs, e.g. right triangle ABC legs 3 4 "
                                 "(right angle at B: AB = 3 along the base, BC = 4 up)")
        a, b = const_value(legs.group(1)), const_value(legs.group(2))
        return [(0.0, 0.0), (a, 0.0), (a, b)]
    if kind == "rectangle":
        by = re.search(rf"({_NUMTOK})\s*(?:by|x|×)\s*({_NUMTOK})", rest)
        w = _kw(rest, "width", "length", "base")
        h = _kw(rest, "height")
        if by:
            w, h = const_value(by.group(1)), const_value(by.group(2))
        if w is None or h is None:
            raise WorksheetError("rectangle needs a size: rectangle ABCD width 6 height 4  (or 6 by 4)")
        return [(0, 0), (w, 0), (w, h), (0, h)]
    if kind == "square":
        s = _kw(rest, "side", "length")
        if s is None:
            raise WorksheetError("square needs a side: square ABCD side 4")
        return [(0, 0), (s, 0), (s, s), (0, s)]
    if kind in ("parallelogram", "rhombus"):
        b = _kw(rest, "base", "side", "length")
        s = b if kind == "rhombus" else _kw(rest, "slant", "side2", "leg", "other")
        a = _kw(rest, "angle")
        a = 60.0 if a is None else a
        h = _kw(rest, "height")
        if kind == "parallelogram" and s is None and h is not None:
            s = h / math.sin(math.radians(a))
        if kind == "parallelogram" and s is None:
            m = re.search(rf"\bside\s*[:=]?\s*({_NUMTOK})", rest)
            b2 = _kw(rest, "base")
            if m and b2 is not None:
                b, s = b2, const_value(m.group(1))
        if b is None or s is None:
            raise WorksheetError(f"{kind} needs its size, e.g. parallelogram ABCD base 6 side 4 angle 60 "
                                 f"(or rhombus ABCD side 5 angle 60)")
        dx, dy = s * math.cos(math.radians(a)), s * math.sin(math.radians(a))
        return [(0, 0), (b, 0), (b + dx, dy), (dx, dy)]
    if kind in ("trapezoid", "trapezium"):
        b = _kw(rest, "bottom", "base")
        t = _kw(rest, "top")
        h = _kw(rest, "height")
        if None in (b, t, h):
            raise WorksheetError("trapezoid needs bottom, top and height: trapezoid ABCD bottom 8 top 4 height 3")
        o = _kw(rest, "offset", "shift")
        o = (b - t) / 2 if o is None else o
        return [(0, 0), (b, 0), (o + t, h), (o, h)]
    if kind == "regular":
        if n < 3:
            raise WorksheetError("a regular polygon needs at least 3 vertex names: regular ABCDEF side 3")
        s = _kw(rest, "side", "length")
        r = _kw(rest, "radius", "circumradius")
        if s is None and r is not None:
            s = 2 * r * math.sin(math.pi / n)
        if s is None:
            raise WorksheetError("regular polygon needs a side (or radius): regular ABCDEF side 3")
        pts, x, y, h = [], 0.0, 0.0, 0.0
        for _ in range(n):
            pts.append((x, y))
            x, y = x + s * math.cos(h), y + s * math.sin(h)
            h += 2 * math.pi / n
        return pts
    raise WorksheetError(f"can't build a {kind} from measurements")


_MEASURED_COUNT = {"triangle": 3, "right triangle": 3, "rectangle": 4, "square": 4,
                   "parallelogram": 4, "rhombus": 4, "trapezoid": 4, "trapezium": 4}


def parse_figure(lines: list) -> _Figure:
    fig = _Figure()
    for raw in lines:
        line = raw.strip()
        if not line:
            continue
        try:
            _parse_figure_line(fig, line)
        except WorksheetError as e:
            raise WorksheetError(f"[figure] line '{line}': {e}") from None
    return fig


def _parse_figure_line(fig, line):
    sm = _FIG_SETTING_RE.match(line)
    if sm:
        key, val = sm.group(1).lower(), sm.group(2).strip()
        if key == "size":
            fig.size_set = True
            low = val.lower()
            if low in _FIG_SIZE_IN:
                fig.size = _FIG_SIZE_IN[low]
            else:
                m = re.match(r"^([\d.]+)\s*(in|cm)?$", low)
                if not m:
                    raise WorksheetError("size: use small, medium, large, or e.g. 3in")
                fig.size = float(m.group(1)) / (2.54 if m.group(2) == "cm" else 1)
        elif key == "title":
            fig.title = val
        elif key == "labels":
            fig.labels = _on_off(val, "labels")
        elif key == "grid":
            if re.match(r"^[\d.]+$", val):
                fig.grid = float(val)
            else:
                fig.grid = 1.0 if _on_off(val, "grid") else None
        else:
            fig.rotate = const_value(val.rstrip("°"))
        return

    body, opts = _split_opts(line, figure=True)
    if _numberline_line(fig, body, opts):
        return
    # 'A = (1, 2)' shorthand for a point
    pm = re.match(rf"^({_PNAME})\s*=\s*(\(.*\))\s*$", body)
    if pm:
        body = f"point {pm.group(1)} {pm.group(2)}"
    km = _FIG_KIND_RE.match(body)
    if not km:
        raise WorksheetError(
            "expected a setting (size: small) or one of: point, triangle, right triangle, rectangle, "
            "square, parallelogram, rhombus, trapezoid, regular, polygon, circle, arc, sector, "
            "segment, line, ray, vector, side, angle, right angle, text")
    kind = re.sub(r"\s+", " ", km.group(1).lower())
    rest = km.group(2).strip()
    item = {"kind": kind, "opts": opts}

    if kind in ("point", "points"):
        _parse_point(fig, kind, rest, opts)
        return

    if kind == "text":
        tm = re.match(rf"^\s*(\([^)]*\)|{_PNAME}(?:\s*\([^)]*\))?)\s*:?\s*(.*)$", rest)
        names, txt = (fig.refs(tm.group(1))[0], tm.group(2)) if tm else ([], "")
        if len(names) != 1 or not txt:
            raise WorksheetError("text needs a position and something to write: text (2, 3) Region $R$")
        item.update(at=names[0], text=txt.strip("\"'"))
        fig.items.append(item)
        return

    if kind in ("triangle", "right triangle", "rectangle", "square", "parallelogram", "rhombus",
                "trapezoid", "trapezium", "regular", "polygon", "quadrilateral", "pentagon", "hexagon"):
        names, rest = fig.refs(rest)
        names = list(dict.fromkeys(names))  # 'triangle XYZ X(0,0) Y(5,0) Z(1,3)' names each once
        if kind in ("polygon", "quadrilateral", "pentagon", "hexagon") or (
                kind == "triangle" and all(nm in fig.pts for nm in names) and not
                re.search(r"=|\bsides?\b", rest)):
            need = {"quadrilateral": 4, "pentagon": 5, "hexagon": 6, "triangle": 3}.get(kind)
            if (need and len(names) != need) or len(names) < 3:
                raise WorksheetError(f"{kind} needs {need or 'at least 3'} vertices, found {len(names)}")
            for nm in names:
                fig.get(nm)
            if rest:
                raise WorksheetError(f"didn't understand '{rest}'")
        else:
            need = _MEASURED_COUNT.get(kind)
            if need and len(names) != need:
                raise WorksheetError(f"{kind} needs {need} vertex names (e.g. {'ABCD'[:need]}), "
                                     f"found {len(names)}")
            _place_measured(fig, kind, names, rest, opts)
        fig.polys.append(names)
        item.update(kind="poly", names=names)
        fig.items.append(item)
        for nm in names:
            fig.show(nm)
        if opts.get("lengths"):
            for a, b in zip(names, names[1:] + names[:1]):
                fig.items.append({"kind": "side", "p": a, "q": b, "text": None, "measure": True,
                                  "opts": {}, "auto": True})
        if opts.get("angles"):
            for nm in names:
                fig.items.append({"kind": "angle", "abc": None, "vertex": nm, "text": None,
                                  "measure": True, "opts": {}, "auto": True})
        return

    if kind in ("circle", "arc", "sector"):
        names, rest = fig.refs(rest)
        if not names:
            raise WorksheetError(f"{kind} needs a center: {kind} O radius 3  (or {kind} (0, 0) radius 3)")
        c = names[0]
        if c not in fig.pts:
            fig.define(c, 0, 0)
        r = _kw(rest, "radius", "r")
        d = _kw(rest, "diameter", "d")
        if r is None and d is not None:
            r = d / 2
        if kind == "circle":
            through = names[1] if len(names) == 2 else None
            if r is None and through:
                r = math.dist(fig.pts[c], fig.get(through))
            if r is None or r <= 0:
                raise WorksheetError("circle needs a radius: circle O radius 3 (or diameter 6, or circle O through A)")
            item.update(center=c, r=r)
        else:
            if len(names) == 3:  # arc O from A to B
                cx, cy = fig.pts[c]
                (ax, ay), (bx, by) = fig.get(names[1]), fig.get(names[2])
                r = r or math.dist((cx, cy), (ax, ay))
                a0, a1 = _ang(ax - cx, ay - cy), _ang(bx - cx, by - cy)
                if a1 <= a0:
                    a1 += 360
            else:
                fm = re.search(rf"\bfrom\s*({_NUMTOK})\s*(?:to|-)\s*({_NUMTOK})", rest)
                if r is None or not fm:
                    raise WorksheetError(f"{kind} needs a radius and angles: {kind} O radius 3 from 0 to 120 "
                                         f"(or {kind} O from A to B)")
                a0, a1 = const_value(fm.group(1).rstrip("°")), const_value(fm.group(2).rstrip("°"))
            item.update(center=c, r=r, a0=a0, a1=a1)
        if not opts.get("nocenter"):
            fig.show(c, dot=True)
        fig.items.append(item)
        return

    if kind in ("segment", "line", "ray", "vector"):
        names, rest = fig.refs(rest)
        if len(names) != 2 or rest:
            raise WorksheetError(f"{kind} takes two points: {kind} A B  or  {kind} (0, 0) to (3, 4)"
                                 + (f" — didn't understand '{rest}'" if rest else ""))
        for nm in names:
            fig.get(nm)
        item.update(p=names[0], q=names[1])
        fig.items.append(item)
        dots = kind in ("segment", "line", "ray") and not opts.get("nodots")
        fig.show(names[0], dot=dots)
        fig.show(names[1], dot=dots and kind != "vector")
        if opts.get("lengths"):
            fig.items.append({"kind": "side", "p": names[0], "q": names[1], "text": None,
                              "measure": True, "opts": {}, "auto": True})
        return

    if kind == "side":
        names, txt = fig.refs(rest)
        if len(names) != 2:
            raise WorksheetError("side takes two points: side AB 5  or  side AB $x$ [ticks: 1]")
        for nm in names:
            fig.get(nm)
        txt = re.sub(r"^[=:]\s*", "", txt).strip()
        measure = txt.lower() in ("measure", "length", "?=", "auto")
        item.update(p=names[0], q=names[1], text=None if measure or not txt else txt.strip("\"'"),
                    measure=measure)
        fig.items.append(item)
        return

    if kind in ("angle", "right angle"):
        names, txt = fig.refs(rest)
        txt = re.sub(r"^[=:]\s*", "", txt).strip()
        right = kind == "right angle" or txt.lower() == "right"
        if txt.lower() == "right":
            txt = ""
        if len(names) == 3:
            for nm in names:
                fig.get(nm)
            item.update(abc=names, vertex=names[1])
        elif len(names) == 1:
            fig.get(names[0])
            item.update(abc=None, vertex=names[0])
        else:
            raise WorksheetError("angle takes three points with the vertex in the middle (angle ABC 40°), "
                                 "or one vertex of a shape (angle B 40°)")
        measure = txt.lower() in ("measure", "auto", "?=")
        item.update(kind="angle", right=right or opts.get("right", False),
                    text=None if measure or not txt else txt.strip("\"'"), measure=measure)
        fig.items.append(item)
        return


_NL_NUM = r"([-+]?[^\s\]]+)"


def _numberline_line(fig, body, opts) -> bool:
    """[figure] number-line items. True if the line was one of them:
    numberline from -5 to 5 [step 1] [at y = 0] [numbers off]
    closed point 3 · open point -2 · point 3 (on a number line) ·
    ray from 3 right|left · segment from -2 to 3."""
    low = body.strip().lower()
    m = re.match(r"^number\s*line\b\s*(.*)$", body.strip(), re.IGNORECASE)
    if m:
        rest = m.group(1)
        fm = re.search(rf"\bfrom\s+{_NL_NUM}\s+to\s+{_NL_NUM}", rest)
        if not fm:
            raise WorksheetError("numberline from -5 to 5  [step 1] [at y = -2] [numbers off]")
        lo, hi = const_value(fm.group(1)), const_value(fm.group(2))
        if not lo < hi:
            raise WorksheetError("numberline from A to B needs A < B")
        rest = rest[: fm.start()] + rest[fm.end():]
        step = _kw(rest, "step", "every")
        rest = re.sub(rf"\b(?:step|every)\s*[:=]?\s*{_NUMTOK}", " ", rest)
        if step is None:
            step = _auto_step(lo, hi)
        if step <= 0 or (hi - lo) / step > 60:
            raise WorksheetError("step: use a positive step with at most 60 ticks")
        am = re.search(rf"\bat\s*y\s*=\s*{_NL_NUM}", rest)
        y = const_value(am.group(1)) if am else 0.0
        if am:
            rest = rest[: am.start()] + rest[am.end():]
        nums = True
        nm = re.search(r"\b(?:numbers\s*(?:off|none|no)|no\s*numbers|blank)\b", rest, re.IGNORECASE)
        if nm:
            nums = False
            rest = rest[: nm.start()] + rest[nm.end():]
        if rest.strip():
            raise WorksheetError(f"didn't understand '{rest.strip()}' — numberline from -5 to 5 step 1")
        fig.numberlines.append({"lo": lo, "hi": hi, "step": step, "y": y, "numbers": nums,
                                "opts": opts, "marks": []})
        return True
    pm = re.match(rf"^(closed\s+|open\s+|filled\s+|solid\s+)?(?:point|dot)\s+{_NL_NUM}\s*$", body.strip(),
                  re.IGNORECASE)
    rm = re.match(rf"^ray\s+from\s+{_NL_NUM}\s+(right|left|up|down|positive|negative)\s*$", body.strip(), re.I)
    sm = re.match(rf"^segment\s+from\s+{_NL_NUM}\s+to\s+{_NL_NUM}\s*$", body.strip(), re.IGNORECASE)
    if not (pm or rm or sm):
        if re.match(r"^(closed|open)\s+point\b", low):
            raise WorksheetError("closed point 3 / open point -2  (a number on the number line above)")
        return False
    if any("," in (g or "") for m in (pm, rm, sm) if m for g in m.groups()):
        return False  # coordinates, so an ordinary figure item
    if pm and not pm.group(1) and re.match(rf"^{_PNAME}$", pm.group(2)):
        return False  # 'point A' — an ordinary figure point
    if not fig.numberlines:
        raise WorksheetError("put a 'numberline from -5 to 5' line first — points, rays and segments "
                             "written with plain numbers go on the number line")
    nl = fig.numberlines[-1]
    if pm:
        v = const_value(pm.group(2))
        nl["marks"].append({"kind": "point", "v": v, "open": (pm.group(1) or "").strip().lower() == "open",
                            "opts": opts})
    elif rm:
        v = const_value(rm.group(1))
        nl["marks"].append({"kind": "ray", "v": v, "dir": 1 if rm.group(2).lower() in ("right", "up", "positive")
                            else -1, "opts": opts})
    else:
        a, b = const_value(sm.group(1)), const_value(sm.group(2))
        nl["marks"].append({"kind": "segment", "v": min(a, b), "w": max(a, b), "opts": opts})
    return True


def _render_numberlines(fig, s, xy, strokes, marks, dots, nodes):
    """Draw the [figure]'s number lines (s = inches per unit)."""
    def u(pt):
        return pt * _PT_IN / s
    for nl in fig.numberlines:
        lo, hi, st, y = nl["lo"], nl["hi"], nl["step"], nl["y"]
        ext = max(0.6 * st, u(12))
        e0, e1 = lo - ext, hi + ext
        col = nl["opts"].get("color", "black")
        strokes.append(rf"\draw[draw={col}, line width=0.8pt, >={{Stealth[length=6pt, width=5pt]}}, <->] "
                       f"{xy((e0, y))} -- {xy((e1, y))};")
        k0, k1 = math.ceil(lo / st - 1e-9), math.floor(hi / st + 1e-9)
        ticks = [k * st for k in range(k0, k1 + 1)]
        chars = max(len(_num(v)) for v in ticks) if ticks else 1
        need = (0.06 * chars + 0.08)
        every = next((e for e in (1, 2, 4, 5, 10, 20) if st * s * e >= need), 20)
        tk = " ".join(f"{xy((v, y))} ++(0,{_num(u(4))}) -- ++(0,{_num(-u(8))})" for v in ticks)
        strokes.append(rf"\draw[draw={col}, line width=0.7pt] {tk};")
        if nl["numbers"]:
            for k, v in zip(range(k0, k1 + 1), ticks):
                if k % every == 0:
                    nodes.append(rf"\node[font=\small, anchor=north, inner sep=1pt] at "
                                 f"{xy((v, y - u(6)))} {{${_num(v)}$}};")
        for mk in nl["marks"]:
            o = mk["opts"]
            c = o.get("color", "wsnavy")
            if mk["kind"] == "ray":
                end = e1 if mk["dir"] > 0 else e0
                strokes.append(rf"\draw[draw={c}, line width=2.4pt, -{{Stealth[length=8pt, width=7.5pt]}}] "
                               f"{xy((mk['v'], y))} -- {xy((end, y))};")
            elif mk["kind"] == "segment":
                strokes.append(rf"\draw[draw={c}, line width=2.4pt] {xy((mk['v'], y))} -- {xy((mk['w'], y))};")
        for mk in nl["marks"]:
            o = mk["opts"]
            c = o.get("color", "wsnavy")
            if mk["kind"] == "point":
                if mk["open"]:
                    dots.append(rf"\filldraw[fill=white, draw={c}, line width=1.2pt] {xy((mk['v'], y))} "
                                f"circle[radius={_num(u(3.2))}];")
                else:
                    dots.append(rf"\fill[{c}] {xy((mk['v'], y))} circle[radius={_num(u(3.4))}];")
                if o.get("label"):
                    nodes.append(rf"\node[font=\small, anchor=south, text={c}, inner sep=1pt] at "
                                 f"{xy((mk['v'], y + u(6)))} {{{inline_format(o['label'])}}};")


def _place_measured(fig, kind, names, rest, opts):
    at = re.search(r"\bat\s*(\([^)]*\)|" + _PNAME + r")", rest)
    rot = _kw(rest, "rotate", "rotated", "turn", "turned")
    if at:
        rest = rest[: at.start()] + rest[at.end():]
    if rot is not None:
        rest = re.sub(rf"\b(?:rotate|rotated|turn|turned)\s*[:=]?\s*{_NUMTOK}", " ", rest)
    n0, n1 = names[0], names[1]
    if not at and n0 in fig.pts and n1 in fig.pts:
        have = math.dist(fig.pts[n0], fig.pts[n1])
        hv = f"{have:.12f}"
        if kind == "triangle" and not re.search(rf"\b(?:{n0}{n1}|{n1}{n0})\s*[:=]|\bsides?\b", rest):
            rest += f" {n0}{n1}={hv}"
        elif kind in ("square", "rhombus", "regular") and _kw(rest, "side", "length", "radius") is None:
            rest += f" side {hv}"
        elif kind == "rectangle" and _kw(rest, "width", "length", "base") is None and not re.search(r"\bby\b", rest):
            rest += f" width {hv}"
        elif kind == "parallelogram" and _kw(rest, "base") is None:
            rest += f" base {hv}"
        elif kind in ("trapezoid", "trapezium") and _kw(rest, "bottom", "base") is None:
            rest += f" bottom {hv}"
    local = _shape_local(kind, names, rest)
    if opts.get("flip"):
        local = [(x, -y) for x, y in local]
    origin, theta = (0.0, 0.0), 0.0
    if at:
        tok = at.group(1)
        origin = fig._pair(tok[1:-1], tok) if tok.startswith("(") else fig.get(tok)
    elif names[0] in fig.pts:
        origin = fig.pts[names[0]]
        if names[1] in fig.pts:
            (x0, y0), (x1, y1) = origin, fig.pts[names[1]]
            theta = math.atan2(y1 - y0, x1 - x0)
            built = math.dist(local[0], local[1])
            have = math.dist((x0, y0), (x1, y1))
            if abs(built - have) > 1e-6 * max(1, have):
                raise WorksheetError(f"{names[0]}{names[1]} is already {_fmt_len(have)} long, "
                                     f"but this {kind} makes it {_fmt_len(built)}")
    if rot is not None:
        theta += math.radians(rot)
    ct, st = math.cos(theta), math.sin(theta)
    for nm, (x, y) in zip(names, local):
        fig.define(nm, origin[0] + x * ct - y * st, origin[1] + x * st + y * ct)


def _parse_point(fig, kind, rest, opts):
    if kind == "points":
        names, left = fig.refs(rest)
        if left or not names:
            raise WorksheetError("points takes named coordinates: points A(0, 0) B(2, 3)")
        for nm in names:
            if opts.get("hidden"):
                fig.hidden.add(nm)
            else:
                fig.show(nm, dot=not opts.get("nodots"))
                fig.declared.add(nm)
        return
    m = re.match(rf"^({_PNAME})\s*(.*)$", rest)
    if not m:
        raise WorksheetError("point needs a capital-letter name: point A (2, 3)")
    name, how = m.group(1), m.group(2).strip()
    low = how.lower()
    if how.startswith("("):
        fig.refs(f"{name}{how}")
    elif low.startswith("midpoint"):
        ns, _ = fig.refs(re.sub(r"^midpoint\s*(of)?", "", how, flags=re.I))
        if len(ns) != 2:
            raise WorksheetError("point M midpoint A B")
        (ax, ay), (bx, by) = fig.get(ns[0]), fig.get(ns[1])
        fig.define(name, (ax + bx) / 2, (ay + by) / 2)
    elif low.startswith("foot"):
        ns, _ = fig.refs(re.sub(r"^foot\s*(of)?", "", how, flags=re.I))
        if len(ns) != 3:
            raise WorksheetError("point D foot C A B  (foot of the perpendicular from C to line AB)")
        (px, py), (ax, ay), (bx, by) = (fig.get(n) for n in ns)
        dx, dy = bx - ax, by - ay
        t = ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)
        fig.define(name, ax + t * dx, ay + t * dy)
    elif low.startswith("from"):
        fm = re.match(rf"^from\s*({_PNAME})\s*(?:distance\s*)?({_NUMTOK})\s*(?:at|angle|direction|heading)?\s*({_NUMTOK})",
                      how, re.I)
        if not fm:
            raise WorksheetError("point P from A 5 at 30  (5 units from A in the 30° direction)")
        ax, ay = fig.get(fm.group(1))
        d, a = const_value(fm.group(2)), math.radians(const_value(fm.group(3).rstrip("°")))
        fig.define(name, ax + d * math.cos(a), ay + d * math.sin(a))
    elif low.startswith("on"):
        om = re.match(rf"^on\s*(.*?)\s*(?:at\s*)?({_NUMTOK})$", how, re.I)
        ns = fig.refs(om.group(1))[0] if om else []
        if len(ns) != 2:
            raise WorksheetError("point P on A B 0.25  (a quarter of the way from A to B)")
        t = const_value(om.group(2))
        (ax, ay), (bx, by) = fig.get(ns[0]), fig.get(ns[1])
        fig.define(name, ax + t * (bx - ax), ay + t * (by - ay))
    elif low.startswith("intersect"):
        ns, _ = fig.refs(re.sub(r"^intersect(ion)?\s*(of)?", "", how, flags=re.I))
        if len(ns) != 4:
            raise WorksheetError("point X intersect A B C D  (where line AB meets line CD)")
        (x1, y1), (x2, y2), (x3, y3), (x4, y4) = (fig.get(n) for n in ns)
        den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
        if abs(den) < 1e-12:
            raise WorksheetError("those lines are parallel — they don't intersect")
        t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / den
        fig.define(name, x1 + t * (x2 - x1), y1 + t * (y2 - y1))
    elif not how:
        fig.get(name)
    else:
        raise WorksheetError("point A (2, 3) | point M midpoint A B | point D foot C A B | "
                             "point P from A 5 at 30 | point P on A B 0.25 | point X intersect A B C D")
    if opts.get("hidden"):
        fig.hidden.add(name)
        if name in fig.shown:
            fig.shown.remove(name)
        return
    fig.show(name, dot=not opts.get("nodots"))
    if not opts.get("nodots"):
        fig.declared.add(name)
    if opts.get("label"):
        fig.name_text[name] = opts["label"]
    if opts.get("nolabel"):
        fig.nolabel.add(name)


_LBL_BG = "fill=white, fill opacity=0.85, text opacity=1"  # keeps lines from striking through labels


def _fig_style(opts, color, base="0.9pt"):
    width = {"thick": "1.4pt", "thin": "0.55pt"}.get(opts.get("weight"), base)
    dash = {"dashed": ", dash pattern=on 4pt off 2.5pt",
            "dotted": ", dash pattern=on 0.9pt off 2.2pt"}.get(opts.get("style"), "")
    return f"draw={color}, line width={width}, line cap=round, line join=round{dash}"


def _est_label_pt(text: str):
    """Rough (half-width, half-height) of a \\small label, in pt."""
    vis = re.sub(r"\\[A-Za-z]+|[{}$^_\\]", "", text)
    w = 5.0 * max(1, len(vis)) + 2
    h = 12.0 if ("\\frac" in text or "\\sqrt" in text) else 9.0
    return w / 2, h / 2


def render_figure(lines: list) -> str:
    fig = parse_figure(lines)
    th = math.radians(fig.rotate)
    if th:
        ct, st = math.cos(th), math.sin(th)
        fig.pts = {k: (x * ct - y * st, x * st + y * ct) for k, (x, y) in fig.pts.items()}
        for it in fig.items:
            if "a0" in it:
                it["a0"] += fig.rotate
                it["a1"] += fig.rotate
    bb = _figure_bb(fig)
    if fig.numberlines and not fig.size_set:
        fig.size = 4.5  # a number line wants the width
    if not bb:
        raise WorksheetError("[figure] block has nothing to draw")
    xs, ys = [p[0] for p in bb], [p[1] for p in bb]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    if fig.grid:
        g = fig.grid
        x0, y0 = math.floor(x0 / g - 1e-9) * g, math.floor(y0 / g - 1e-9) * g
        x1, y1 = math.ceil(x1 / g + 1e-9) * g, math.ceil(y1 / g + 1e-9) * g
    bw, bh = max(x1 - x0, 1e-9), max(y1 - y0, 1e-9)
    W = fig.size
    if bw < 1e-6 and bh < 1e-6:
        bw = bh = 1.0
    s = min(W / bw if bw > 1e-6 else 1e9, W / bh if bh > 1e-6 else 1e9)  # inches per unit
    body = _figure_body(fig, s, (x0, y0, x1, y1))
    if fig.title:
        body.append(rf"\node[anchor=south, font=\small\bfseries, text=wsnavy, inner sep=0pt] "
                    rf"at ([yshift=7pt]current bounding box.north) {{{inline_format(fig.title)}}};")
    return (
        f"\\begin{{tikzpicture}}[x={s:.4f}in, y={s:.4f}in, baseline=(current bounding box.north)]\n"
        + "\n".join(body)
        + "\n\\end{tikzpicture}"
    )


def _figure_bb(fig) -> list:
    """Points (figure units) that the figure's drawing must contain."""
    P = fig.pts
    bb = []
    for it in fig.items:
        k = it["kind"]
        if k == "poly":
            bb += [P[n] for n in it["names"]]
        elif k in ("segment", "vector", "side"):
            bb += [P[it["p"]], P[it["q"]]]
        elif k in ("line", "ray"):
            (ax, ay), (bx, by) = P[it["p"]], P[it["q"]]
            ext = 0.22 if k == "line" else 0.35
            it["ends"] = ((ax - ext * (bx - ax), ay - ext * (by - ay)) if k == "line" else (ax, ay),
                          (bx + ext * (bx - ax), by + ext * (by - ay)))
            bb += list(it["ends"])
        elif k == "circle":
            (cx, cy), r = P[it["center"]], it["r"]
            bb += [(cx - r, cy - r), (cx + r, cy + r)]
        elif k in ("arc", "sector"):
            (cx, cy), r = P[it["center"]], it["r"]
            steps = max(8, int(abs(it["a1"] - it["a0"]) / 3))
            bb += [(cx + r * math.cos(math.radians(it["a0"] + (it["a1"] - it["a0"]) * j / steps)),
                    cy + r * math.sin(math.radians(it["a0"] + (it["a1"] - it["a0"]) * j / steps)))
                   for j in range(steps + 1)]
            if k == "sector":
                bb.append((cx, cy))
        elif k == "text":
            bb.append(P[it["at"]])
    bb += [P[n] for n in fig.shown]
    for nl in fig.numberlines:
        ext = 0.6 * nl["step"]
        bb += [(nl["lo"] - ext, nl["y"]), (nl["hi"] + ext, nl["y"])]
    return bb


def _figure_body(fig, s: float, frame) -> list:
    """TikZ lines for a parsed figure at scale s (inches per unit); frame = the
    (x0, y0, x1, y1) box the grid covers."""
    P = fig.pts
    x0, y0, x1, y1 = frame
    bb = [p for p in _figure_bb(fig)] or [(0.0, 0.0)]

    def u(pt):  # TeX points -> figure units
        return pt * _PT_IN / s

    def xy(p):
        return f"({_num(p[0])},{_num(p[1])})"

    grid, fills, strokes, marks, dots, nodes = [], [], [], [], [], []
    if fig.grid:
        grid.append(rf"\draw[black!16, line width=0.35pt, step={_num(fig.grid)}] "
                    f"({_num(x0)},{_num(y0)}) grid ({_num(x1)},{_num(y1)});")

    # edges for label placement: name -> list of directions (degrees) to neighbours
    incident = {}

    straight = []  # every drawn straight piece, for points lying in the middle of one
    sweeps = {}    # vertex -> [(start, delta, outer radius)] of its angle marks

    def add_edge(a, b):
        (ax, ay), (bx, by) = P[a], P[b]
        straight.append(((ax, ay), (bx, by)))
        if (ax, ay) != (bx, by):
            incident.setdefault(a, []).append(_ang(bx - ax, by - ay))
            incident.setdefault(b, []).append(_ang(ax - bx, ay - by))

    edges = set()
    circles = []
    all_poly_pts = [P[n] for poly in fig.polys for n in poly]
    fig_cx = sum(x for x, _ in (all_poly_pts or bb)) / len(all_poly_pts or bb)
    fig_cy = sum(y for _, y in (all_poly_pts or bb)) / len(all_poly_pts or bb)

    for it in fig.items:
        k, o = it["kind"], it["opts"]
        color = o.get("color", "black")
        if k == "poly":
            ns = it["names"]
            path = " -- ".join(xy(P[n]) for n in ns) + " -- cycle"
            if o.get("shade"):
                fills.append(rf"\fill[{color}, fill opacity=0.13] {path};")
            strokes.append(rf"\draw[{_fig_style(o, color)}] {path};")
            for a, b in zip(ns, ns[1:] + ns[:1]):
                add_edge(a, b)
                edges.add(frozenset((a, b)))
            if o.get("label"):
                cx = sum(P[n][0] for n in ns) / len(ns)
                cy = sum(P[n][1] for n in ns) / len(ns)
                nodes.append(rf"\node[font=\small, text={color}] at {xy((cx, cy))} {{{inline_format(o['label'])}}};")
        elif k in ("segment", "line", "ray", "vector"):
            a, b = P[it["p"]], P[it["q"]]
            if k == "segment":
                strokes.append(rf"\draw[{_fig_style(o, color)}] {xy(a)} -- {xy(b)};")
            elif k == "vector":
                strokes.append(rf"\draw[{_fig_style(o, color, '1.1pt')}, -{{Stealth[length=6pt, width=4.5pt]}}] "
                               f"{xy(a)} -- {xy(b)};")
            else:
                tips = "<->" if k == "line" else "->"
                e0, e1 = it["ends"]
                strokes.append(rf"\draw[{_fig_style(o, color)}, >={{Stealth[length=5pt, width=4pt]}}, {tips}] "
                               f"{xy(e0)} -- {xy(e1)};")
            add_edge(it["p"], it["q"])
            edges.add(frozenset((it["p"], it["q"])))
            fwd = _ang(b[0] - a[0], b[1] - a[1])
            if k in ("line", "ray"):
                incident.setdefault(it["q"], []).append(fwd)
            if k == "line":
                incident.setdefault(it["p"], []).append(fwd + 180)
            if o.get("label"):
                it2 = {"kind": "side", "p": it["p"], "q": it["q"], "text": o["label"], "measure": False,
                       "opts": {"color": color}, "auto": True, "vec": k == "vector"}
                fig.items.append(it2)
        elif k == "circle":
            c, r = P[it["center"]], it["r"]
            if o.get("shade"):
                fills.append(rf"\fill[{color}, fill opacity=0.13] {xy(c)} circle[radius={_num(r)}];")
            strokes.append(rf"\draw[{_fig_style(o, color)}] {xy(c)} circle[radius={_num(r)}];")
            circles.append((it["center"], c, r))
            if o.get("label"):
                a = math.radians(45)
                nodes.append(rf"\node[font=\small, text={color}, anchor=south west, inner sep=1.5pt] at "
                             f"{xy((c[0] + r * math.cos(a), c[1] + r * math.sin(a)))} {{{inline_format(o['label'])}}};")
        elif k in ("arc", "sector"):
            (cx, cy), r = P[it["center"]], it["r"]
            a0, a1 = it["a0"], it["a1"]
            start = (cx + r * math.cos(math.radians(a0)), cy + r * math.sin(math.radians(a0)))
            arc = f"arc[start angle={_num(a0)}, end angle={_num(a1)}, radius={_num(r)}]"
            if k == "sector":
                path = f"{xy((cx, cy))} -- {xy(start)} {arc} -- cycle"
                if o.get("shade", True):
                    fills.append(rf"\fill[{color}, fill opacity=0.13] {path};")
                strokes.append(rf"\draw[{_fig_style(o, color)}] {path};")
                end = (cx + r * math.cos(math.radians(a1)), cy + r * math.sin(math.radians(a1)))
                for e in (start, end):
                    incident.setdefault(it["center"], []).append(_ang(e[0] - cx, e[1] - cy))
            else:
                strokes.append(rf"\draw[{_fig_style(o, color)}] {xy(start)} {arc};")
            circles.append((it["center"], (cx, cy), r))
            if o.get("label"):
                am = math.radians((a0 + a1) / 2)
                nodes.append(rf"\node[font=\small, text={color}, anchor={_num((a0 + a1) / 2 + 180)}, "
                             f"inner sep=1.5pt] at {xy((cx + (r + u(3)) * math.cos(am), cy + (r + u(3)) * math.sin(am)))} "
                             f"{{{inline_format(o['label'])}}};")
        elif k == "text":
            nodes.append(rf"\node[font=\small, text={color}] at {xy(P[it['at']])} {{{inline_format(it['text'])}}};")

    # ---- side annotations: ticks, parallel arrows, length / name labels
    explicit_sides = {frozenset((it["p"], it["q"])) for it in fig.items
                      if it["kind"] == "side" and not it.get("auto")}
    label_spots = []
    for it in fig.items:
        if it["kind"] != "side":
            continue
        key = frozenset((it["p"], it["q"]))
        if it.get("auto") and it.get("measure") and key in explicit_sides:
            continue
        o = it["opts"]
        color = o.get("color", "black")
        (ax, ay), (bx, by) = P[it["p"]], P[it["q"]]
        L = math.hypot(bx - ax, by - ay)
        if L < 1e-12:
            raise WorksheetError(f"side {it['p']}{it['q']}: the two points are the same")
        if key not in edges and not it.get("auto"):
            strokes.append(rf"\draw[{_fig_style(o, color)}] {xy((ax, ay))} -- {xy((bx, by))};")
            edges.add(key)
            add_edge(it["p"], it["q"])
        dx, dy = (bx - ax) / L, (by - ay) / L
        mx, my = (ax + bx) / 2, (ay + by) / 2
        nx, ny = -dy, dx
        # outward = away from the polygon that owns this edge (else the figure centre)
        owner = next((poly for poly in fig.polys
                      if any(frozenset((p1, p2)) == key for p1, p2 in zip(poly, poly[1:] + poly[:1]))), None)
        if owner:
            # true outward normal (works for concave shapes too): the right-hand
            # normal of the edge as traversed counterclockwise
            ring = list(zip(owner, owner[1:] + owner[:1]))
            p1, p2 = next(e for e in ring if frozenset(e) == key)
            area = sum(P[p][0] * P[q][1] - P[q][0] * P[p][1] for p, q in ring)
            ex, ey = P[p2][0] - P[p1][0], P[p2][1] - P[p1][1]
            el = math.hypot(ex, ey)
            nx, ny = (ey / el, -ex / el) if area > 0 else (-ey / el, ex / el)
        else:
            if (mx - fig_cx) * nx + (my - fig_cy) * ny < -1e-9 or (
                    abs((mx - fig_cx) * nx + (my - fig_cy) * ny) <= 1e-9 and ny < 0):
                nx, ny = -nx, -ny
        if it.get("vec") and not o.get("flip"):
            nx, ny = -dy, dx  # vector names sit on the left of the arrow
        if o.get("flip"):
            nx, ny = -nx, -ny
        nt = int(o.get("ticks", 0))
        npar = int(o.get("parallel", 0))
        for i in range(nt):
            off = (i - (nt - 1) / 2) * u(2.6)
            tx, ty = mx + dx * off, my + dy * off
            marks.append(rf"\draw[draw={color}, line width=0.7pt] "
                         f"{xy((tx - nx * u(3.8), ty - ny * u(3.8)))} -- {xy((tx + nx * u(3.8), ty + ny * u(3.8)))};")
        if npar:
            shift = u(5 + 2.6 * nt) if nt else 0.0
            for i in range(npar):
                off = shift + (i - (npar - 1) / 2) * u(3.2) + u(1.8)
                tx, ty = mx + dx * off, my + dy * off
                bxp, byp = tx - dx * u(3.6), ty - dy * u(3.6)
                marks.append(rf"\draw[draw={color}, line width=0.7pt, line cap=round, line join=round] "
                             f"{xy((bxp + nx * u(2.6), byp + ny * u(2.6)))} -- {xy((tx, ty))} -- "
                             f"{xy((bxp - nx * u(2.6), byp - ny * u(2.6)))};")
        text = _fmt_len(L) if it.get("measure") else it.get("text")
        if text:
            gap = u(3.5 + (3.8 if nt else 0) + (2.6 if npar and not nt else 0))
            lx, ly = mx + nx * gap, my + ny * gap
            label_spots.append((lx, ly))
            nodes.append(rf"\node[font=\small, text={color}, anchor={_num(_ang(nx, ny) + 180)}, inner sep=1.2pt, {_LBL_BG}] "
                         f"at {xy((lx, ly))} {{{inline_format(text)}}};")

    # ---- angle annotations: arcs, right-angle squares, measures --------
    for it in fig.items:
        if it["kind"] != "angle":
            continue
        o = it["opts"]
        color = o.get("color", "black")
        B = it["vertex"]
        if it["abc"]:
            A, _, C = it["abc"]
            (bx, by), (ax, ay), (cx2, cy2) = P[B], P[A], P[C]
            a1, a2 = _ang(ax - bx, ay - by), _ang(cx2 - bx, cy2 - by)
            start, delta = a1, (a2 - a1) % 360
            if delta > 180:
                start, delta = a2, 360 - delta
            if o.get("reflex"):
                start, delta = (start + delta) % 360, 360 - delta
        else:
            poly = next((pl for pl in fig.polys if B in pl), None)
            if not poly:
                raise WorksheetError(f"angle {B}: {B} isn't a vertex of any shape — "
                                     f"name all three points instead (angle A{B}C)")
            i = poly.index(B)
            A, C = poly[i - 1], poly[(i + 1) % len(poly)]
            (bx, by), (ax, ay), (cx2, cy2) = P[B], P[A], P[C]
            area = sum(P[p][0] * P[q][1] - P[q][0] * P[p][1] for p, q in zip(poly, poly[1:] + poly[:1]))
            a_prev, a_next = _ang(ax - bx, ay - by), _ang(cx2 - bx, cy2 - by)
            if area > 0:  # counterclockwise: interior runs from next round to prev
                start, delta = a_next, (a_prev - a_next) % 360
            else:
                start, delta = a_prev, (a_next - a_prev) % 360
        la = math.hypot(ax - bx, ay - by)
        lc = math.hypot(cx2 - bx, cy2 - by)
        if min(la, lc) < 1e-12:
            raise WorksheetError(f"angle at {B}: one of its sides has zero length")
        short = min(la, lc)
        right = it.get("right")
        narcs = int(o.get("arcs", 0 if right else 1))
        r = min(u(12 if narcs <= 1 else 10), 0.38 * short)
        r_out = r
        if right:
            sq = min(u(7.5), 0.3 * short)
            e1 = (math.cos(math.radians(start)), math.sin(math.radians(start)))
            e2 = (math.cos(math.radians(start + delta)), math.sin(math.radians(start + delta)))
            p1 = (bx + e1[0] * sq, by + e1[1] * sq)
            p2 = (bx + (e1[0] + e2[0]) * sq, by + (e1[1] + e2[1]) * sq)
            p3 = (bx + e2[0] * sq, by + e2[1] * sq)
            marks.append(rf"\draw[draw={color}, line width=0.65pt] {xy(p1)} -- {xy(p2)} -- {xy(p3)};")
            r_out = sq * 1.42
        for j in range(narcs):
            rj = r + j * u(2.4)
            sx = bx + rj * math.cos(math.radians(start))
            sy = by + rj * math.sin(math.radians(start))
            marks.append(rf"\draw[draw={color}, line width=0.65pt] ({_num(sx)},{_num(sy)}) "
                         f"arc[start angle={_num(start)}, end angle={_num(start + delta)}, radius={_num(rj)}];")
            r_out = max(r_out, rj)
        text = _fmt_deg(delta) if it.get("measure") else it.get("text")
        if text:
            hw, hh = _est_label_pt(text)
            half = math.radians(min(delta, 180) / 2)
            need = u(max(hw, hh) + 1) / max(math.tan(half), 0.05)
            d = max(r_out + u(2.5), min(need, u(42)))
            bis = math.radians(start + delta / 2)
            lx, ly = bx + d * math.cos(bis), by + d * math.sin(bis)
            nodes.append(rf"\node[font=\small, text={color}, anchor={_num(math.degrees(bis) + 180)}, "
                         f"inner sep=1pt, {_LBL_BG}] at {xy((lx, ly))} {{{inline_format(text)}}};")
        if text or narcs or right:
            sweeps.setdefault(B, []).append((start, delta, r_out))
            # the vertex name must stay clear of the whole marked angle
            steps = max(1, math.ceil(delta / 30))
            incident.setdefault(B, []).extend(start + delta * j / steps for j in range(steps + 1))

    # ---- point dots and names ------------------------------------------
    for name in fig.shown:
        if name in fig.hidden:
            continue
        px, py = P[name]
        corner = any(name in poly for poly in fig.polys)
        if name in fig.dot and (not corner or name in fig.declared):  # no dots on shape corners
            dots.append(rf"\fill {xy((px, py))} circle[radius={_num(u(1.7))}];")
        if not fig.labels or name in fig.nolabel:
            continue
        dirs = list(incident.get(name, []))
        for cname, (cx, cy), r in circles:  # a point on a circle: label outside it
            if cname != name and abs(math.hypot(px - cx, py - cy) - r) < 1e-6 * max(1, r):
                dirs.append(_ang(cx - px, cy - py))
        for (ax, ay), (bx, by) in straight:  # a point partway along a drawn line
            L2 = (bx - ax) ** 2 + (by - ay) ** 2
            if L2 < 1e-18:
                continue
            t = ((px - ax) * (bx - ax) + (py - ay) * (by - ay)) / L2
            if 1e-6 < t < 1 - 1e-6 and abs((px - ax) * (by - ay) - (py - ay) * (bx - ax)) / math.sqrt(L2) < 1e-6:
                dirs += [_ang(bx - ax, by - ay), _ang(ax - bx, ay - by)]
        ds = sorted({round(d % 360, 6) % 360 for d in dirs})
        if not ds:
            vx, vy = px - fig_cx, py - fig_cy
            best = _ang(vx, vy) if math.hypot(vx, vy) > 1e-9 else 45.0
        elif len(ds) == 1:
            best = ds[0] + 180
        else:  # the middle of the widest empty wedge around the point
            gaps = [((ds[(i + 1) % len(ds)] - ds[i]) % 360, ds[i]) for i in range(len(ds))]
            gap, a = max(gaps)
            best = a + gap / 2
        best %= 360
        rad = math.radians(best)
        off = u(2.2 if name in fig.dot else 1.6)
        for st0, dl, ro in sweeps.get(name, []):  # boxed in by an angle mark: go past it
            if (best - st0) % 360 <= dl:
                off = max(off, ro + u(1.5))
        text = fig.name_text.get(name) or _fig_name_tex(name)
        nodes.append(rf"\node[font=\small, anchor={_num(best + 180)}, inner sep=1.4pt] at "
                     f"{xy((px + off * math.cos(rad), py + off * math.sin(rad)))} {{{inline_format(text)}}};")

    if fig.numberlines:
        _render_numberlines(fig, s, xy, strokes, marks, dots, nodes)
    return grid + fills + strokes + marks + dots + nodes


# ---------------------------------------------------------------------
# Physics diagrams: [diagram] ... [/diagram]
#
# Mechanics pictures built from real numbers: hatched ground / walls /
# ceilings, tables, inclines, blocks / balls / carts placed on them, pulleys
# with ropes tangent to the wheel, springs, pendulums, true projectile
# parabolas, circular paths, beams on a fulcrum, fluid tanks and pipes, and
# force / velocity arrows on any of them (with components and lever arms).
# Geometry is exact in the diagram's frame and scaled uniformly to `size`;
# arrowheads, hatching, spring coils, label text and marks have fixed paper
# sizes. [figure] items (point, segment, vector, text, angle, ...) work here
# too, through the figure renderer at the diagram's scale.
# ---------------------------------------------------------------------

DIAGRAM_OPEN_RE = re.compile(r"^\s*\[diagram\]\s*$", re.IGNORECASE)
DIAGRAM_CLOSE_RE = re.compile(r"^\s*\[/diagram\]\s*$", re.IGNORECASE)

_DG_SIZE_IN = {"small": 1.8, "medium": 3.0, "large": 4.2}
_DG_SETTING_RE = re.compile(r"^(size|title|fbd|free[\s-]*body)\s*:\s*(.*)$", re.IGNORECASE)
_DG_KINDS = ("ground", "floor", "wall", "ceiling", "table", "incline", "ramp", "block", "crate", "cart",
             "ball", "particle", "dot", "force", "velocity", "acceleration", "pulley", "rope", "string",
             "cord", "hanging", "spring", "pendulum", "projectile", "circle path", "object", "bar", "beam",
             "lever", "seesaw", "fluid tank", "tank", "pipe", "axes")
_DG_KIND_RE = re.compile(r"^(" + "|".join(k.replace(" ", r"\s+") for k in _DG_KINDS) + r")\b\s*(.*)$",
                         re.IGNORECASE)
_DG_OPTS = {"from surface": "from_surface", "from contact": "from_surface", "from edge": "from_edge",
            "push": "push", "components": "components", "component": "components", "angle": "angle",
            "lever arm": "lever", "lever": "lever", "under": "under", "over": "over", "left": "left",
            "compressed": "compressed", "stretched": "stretched", "swing": "swing", "range": "range",
            "height": "height", "vlabels": "vlabels", "labels": "labels", "flow": "flow",
            "flow arrows": "flow", "cw": "cw", "clockwise": "cw", "ccw": "ccw", "counterclockwise": "ccw",
            "vscale": "vscale", "coils": "coils", "nowheels": "nowheels"}
_DG_NAME_RE = re.compile(r"^([A-Za-z][A-Za-z0-9]*'*)(?![A-Za-z0-9(])")
_DG_RESERVED = {"on", "at", "in", "from", "to", "below", "under", "above", "width", "height", "radius",
                "length", "label", "with", "of", "angle", "base", "size", "floating", "depth", "level",
                "dir", "direction", "up", "down", "left", "right", "along", "normal", "toward", "towards",
                "away", "tangent", "v0", "coils", "pivot", "side", "mass", "into", "perpendicular"}
_DG_NUM = r"(-?[\d.]+(?:\s*[*/]\s*[\d.]+)?|-?pi|-?[\d.]*pi(?:/\d+)?)"
_DG_SYNTAX = {
    "ground": "ground  |  ground from (-4, 0) to (6, 0)  |  ground at y = -1",
    "wall": "wall at x = 0  [from y = 0 to 4]",
    "ceiling": "ceiling at y = 5  [from x = -2 to 2]",
    "table": "table from (-4, 2) to (0, 2)",
    "incline": "incline angle 30 base 6  [at (x, y)] [flip]  (or height 3 / length 7 instead of base)",
    "block": "block A [width 1.2 height 0.8] at (x, y)  |  on incline at 0.5  |  on ground at x = 2  |  "
             "on table at x = -2  |  on bar at 4  |  in fluid depth 0.5  |  floating 0.6  |  on path at 45",
    "ball": "ball A radius 0.3 at (x, y)  (or on ground at x = 2, on incline at 0.4, on path at 45)",
    "force": "force on A dir 90 length 2 label $F_N$  (directions: dir N, up, down, left, right, along incline "
             "up|down, normal to incline, into incline, toward B, away from B, toward center, along rope, tangent)",
    "pulley": "pulley P radius 0.4 at (x, y)  |  pulley P at top of incline  |  pulley P at end of table",
    "rope": "rope A to P  |  rope P to B  |  rope A to B  |  rope A to ceiling  |  rope A to (x, y)",
    "hanging": "hanging B below P length 2 [left|right]  |  hanging B below A length 1  |  hanging B from (x, y) length 2",
    "spring": "spring from (x1, y1) to (x2, y2) coils 8  |  spring A to wall  |  spring A to B  [compressed|stretched]",
    "pendulum": "pendulum B from (0, 4) length 3 angle 25  [label: $\\theta$, swing]",
    "projectile": "projectile v0 20 angle 40 [g 9.8] [from (0, 0)] [steps 6] [velocity at t = 0, 1.2, 2.4]",
    "circle path": "circle path O radius 3 [at (x, y)] [cw]",
    "object": "object B on path at 45 [radius 0.25]",
    "bar": "bar from (0, 0) to (6, 0) pivot at 2",
    "tank": "fluid tank width 4 height 3 level 2.2 [at (x, y)]",
    "pipe": "pipe from width 2 to width 1 [length 8] [at (x, y)] [rise 1] [flow]",
    "axes": "axes on A [along incline] [length 1.5]",
}
_DG_ALIAS = {"floor": "ground", "ramp": "incline", "crate": "block", "particle": "dot", "string": "rope",
             "cord": "rope", "beam": "bar", "lever": "bar", "seesaw": "bar", "fluid tank": "tank",
             "velocity": "force", "acceleration": "force"}


_BODY_KW_RE = re.compile(
    r"^(?:(?:width|height|radius|length|side|size|coils|turns|base|angle|thickness|steps|level|depth|"
    r"rise|top|slant|r|w|h)\s*[:=]?\s*-?[\d.][^\s,]*\s*)+$", re.IGNORECASE)


def _merge_brackets(line: str) -> str:
    """Diagram / solid / graph3d lines may carry several [...] groups anywhere
    ('block A [width 1 height 0.8] at (2, 0) [label: $m$]'). Size words inside a
    bracket ('width 1 height 0.8') become part of the line; everything else is
    gathered into one trailing option bracket."""
    groups, body, i, in_math = [], [], 0, False
    while i < len(line):
        c = line[i]
        if c == "$":
            in_math = not in_math
        if c == "[" and not in_math:
            j = line.find("]", i)
            if j < 0:
                raise WorksheetError(f"a '[' has no matching ']' in '{line}'")
            groups.append(line[i + 1:j])
            body.append(" ")
            i = j + 1
            continue
        body.append(c)
        i += 1
    if not groups:
        return line
    text, opts = "".join(body).strip(), []
    for g_ in groups:
        for piece in _split_top(g_, ","):
            if _BODY_KW_RE.match(piece.strip()) or re.match(r"^(?:slice|disc|disk|washer|shell)\s+at\b",
                                                             piece.strip(), re.IGNORECASE):
                text += " " + piece.strip()
            elif piece.strip():
                opts.append(piece.strip())
    return text + (f" [{', '.join(opts)}]" if opts else "")


def _dg_name_tex(name: str) -> str:
    if re.fullmatch(_PNAME, name):
        return _fig_name_tex(name)
    m = re.fullmatch(r"([A-Za-z]+)_?(\d+)('*)", name)
    if m:
        return f"${m.group(1)}_{{{m.group(2)}}}{m.group(3)}$"
    return f"${name}$" if len(name) <= 3 else name


def _unit(dx, dy):
    L = math.hypot(dx, dy)
    if L < 1e-12:
        raise WorksheetError("zero-length direction")
    return dx / L, dy / L


def _rot(v, deg):
    a = math.radians(deg)
    return v[0] * math.cos(a) - v[1] * math.sin(a), v[0] * math.sin(a) + v[1] * math.cos(a)


def _dg_take_pair(s: str):
    """First '(x, y)' in s -> ((x, y), s without it), or (None, s)."""
    i = s.find("(")
    if i < 0:
        return None, s
    j = _match_paren(s, i)
    parts = _split_top(s[i + 1:j], ",")
    if len(parts) != 2:
        raise WorksheetError(f"expected a point like (2, -3), got '{s[i:j + 1]}'")
    return (const_value(parts[0]), const_value(parts[1])), (s[:i] + " " + s[j + 1:]).strip()


def _dg_take_kw(s: str, *keys, num=True):
    """'width 1.2' / 'width: 1.2' / 'width = 1.2' -> (value, s without it)."""
    for key in keys:
        m = re.search(rf"(?<![A-Za-z]){key}(?![A-Za-z])\s*[:=]?\s*({_NUMTOK})", s, re.IGNORECASE)
        if m:
            v = m.group(1).rstrip("°")
            return (const_value(v) if num else v), (s[:m.start()] + " " + s[m.end():]).strip()
    return None, s


def _dg_take_label(s: str):
    """'... label $F_N$' -> ('$F_N$', '...')."""
    m = re.search(r"(?<![A-Za-z])label\s*[:=]?\s+(.+)$", s, re.IGNORECASE)
    if not m:
        return None, s
    return m.group(1).strip().strip("\"'"), s[:m.start()].strip()


class _Diagram:
    def __init__(self):
        self.size, self.size_set, self.title, self.fbd = _DG_SIZE_IN["medium"], False, None, False
        self.objs = {}       # name -> object dict (block / ball / dot / cart / pulley / bar / point)
        self.surfs = {}      # name -> surface dict (ground / wall / ceiling / table / incline / bar)
        self.draws = []      # structural things to draw, in source order
        self.forces = []
        self.ropes = []
        self.springs = []
        self.fig = _Figure()
        self.last = {}       # kind -> last name of that kind (incline, path, bar, tank, table)
        self._n = 0

    def anon(self, kind):
        self._n += 1
        return f"#{kind}{self._n}"

    def add_obj(self, o):
        if o["name"] in self.objs and not o["name"].startswith("#"):
            raise WorksheetError(f"there is already an object named {o['name']} — use a new name")
        self.objs[o["name"]] = o
        if re.fullmatch(_PNAME, o["name"]) and o["name"] not in self.fig.pts:
            # figure items (vector A to (3, 2), segment A B, ...) may use the object's centre
            self.fig.define(o["name"], *o["c"])
            self.fig.hidden.add(o["name"])
        return o

    def obj(self, name):
        if name not in self.objs:
            known = ", ".join(n for n in self.objs if not n.startswith("#")) or "none yet"
            raise WorksheetError(f"there is no object named {name} above this line (objects: {known})")
        return self.objs[name]

    def surf(self, kind, name=None):
        if name:
            if name not in self.surfs:
                raise WorksheetError(f"there is no {kind} named {name} above this line")
            return self.surfs[name]
        key = self.last.get(kind)
        if key is None:
            raise WorksheetError(f"put {'an' if kind[0] in 'aeiou' else 'a'} '{kind}' line above this one")
        return self.surfs[key]


def _obj_frame(o):
    a = o.get("ang", 0.0)
    return (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))


def _obj_boundary(o, d, u=None):
    """Point where the ray from the object's centre in direction d leaves it."""
    cx, cy = o["c"]
    t = o["type"]
    if t in ("block", "cart"):
        ex, ey = _obj_frame(o)
        lx, ly = d[0] * ex[0] + d[1] * ex[1], d[0] * ey[0] + d[1] * ey[1]
        k = min(o["w"] / 2 / abs(lx) if abs(lx) > 1e-12 else 1e18, o["h"] / 2 / abs(ly) if abs(ly) > 1e-12 else 1e18)
        return cx + d[0] * k, cy + d[1] * k
    if t in ("ball", "pulley"):
        return cx + d[0] * o["r"], cy + d[1] * o["r"]
    if t == "dot" and u is not None:
        return cx + d[0] * u(2.6), cy + d[1] * u(2.6)
    return cx, cy


def _obj_contact(o):
    """The point where the object rests on its surface (bottom centre in its own frame)."""
    cx, cy = o["c"]
    _, ey = _obj_frame(o)
    t = o["type"]
    if t == "block":
        return cx - ey[0] * o["h"] / 2, cy - ey[1] * o["h"] / 2
    if t == "cart":
        k = o["h"] / 2 + 2 * o["wr"]
        return cx - ey[0] * k, cy - ey[1] * k
    if t == "ball":
        return cx - ey[0] * o["r"], cy - ey[1] * o["r"]
    return cx, cy


def _surface_at(dg, which, rest):
    """'on incline [L] [at 0.5]' / 'on ground at x = 2' / 'on table at x = 2' / 'on bar at 4'
    -> (contact point, tangent unit, outward normal unit, surface name)."""
    if which == "incline":
        nm = re.match(r"^\s*([A-Z][A-Za-z0-9]*)\b", rest)
        sname = nm.group(1) if nm and nm.group(1) in dg.surfs else None
        sf = dg.surf("incline", sname)
        tm = re.search(rf"\bat\s*{_DG_NUM}", rest)
        t = const_value(tm.group(1)) if tm else 0.5
        if not 0 <= t <= 1:
            raise WorksheetError("'on incline at t': t is the fraction of the slope from its bottom (0 to 1)")
        p0, tan = sf["p0"], sf["tan"]
        return (p0[0] + tan[0] * t * sf["L"], p0[1] + tan[1] * t * sf["L"]), tan, sf["nrm"], sf["name"]
    if which in ("ground", "floor", "table"):
        kind = "table" if which == "table" else "ground"
        sf = dg.surf(kind)
        xm = re.search(rf"\bat\s*(?:x\s*=\s*)?{_DG_NUM}", rest)
        x = const_value(xm.group(1)) if xm else (
            (sf["p0"][0] + sf["p1"][0]) / 2 if sf.get("p0") and sf.get("p1") else 0.0)
        if sf.get("p0") and sf.get("p1") and abs(sf["p1"][0] - sf["p0"][0]) > 1e-12:
            (x0, y0), (x1, y1) = sf["p0"], sf["p1"]
            y = y0 + (y1 - y0) * (x - x0) / (x1 - x0)
            tan = _unit(x1 - x0, y1 - y0)
        else:
            y, tan = sf["y"], (1.0, 0.0)
        return (x, y), tan, (-tan[1], tan[0]), sf["name"]
    if which == "bar":
        sf = dg.surf("bar")
        dm = re.search(rf"\bat\s*{_DG_NUM}", rest)
        if not dm:
            raise WorksheetError("on bar at 4  (distance from the bar's start)")
        d = const_value(dm.group(1))
        b = dg.objs[sf["name"]]
        p = (b["p0"][0] + b["u"][0] * d, b["p0"][1] + b["u"][1] * d)
        return p, b["u"], (-b["u"][1], b["u"][0]), sf["name"]
    raise WorksheetError(f"can't put an object on '{which}'")


def _parse_dg_object(dg, kind, rest, opts):
    """block / cart / ball / dot / object lines."""
    t = {"object": "ball", "particle": "dot"}.get(kind, kind)
    nm = _DG_NAME_RE.match(rest)
    if nm and nm.group(1).lower() not in _DG_RESERVED:
        name, rest = nm.group(1), rest[nm.end():].strip()
    else:
        name = dg.anon(t)
    w, rest = _dg_take_kw(rest, "width", "w")
    h, rest = _dg_take_kw(rest, "height", "h")
    side, rest = _dg_take_kw(rest, "side", "size")
    r, rest = _dg_take_kw(rest, "radius", "r")
    if side is not None:
        w = h = side
    if t == "cart":
        w, h = w or 1.4, h or 0.5
    else:
        w, h = w or 1.2, h or 0.8
    r = r or (0.25 if kind == "object" else 0.3)
    if min(w, h, r) <= 0:
        raise WorksheetError("sizes must be positive")
    o = {"name": name, "type": t, "w": w, "h": h, "r": r, "ang": 0.0, "opts": opts, "surf": None,
         "label": opts.get("label"), "wr": 0.16 * h if t == "cart" else 0.0}
    ey = (0.0, 1.0)
    lift = {"block": h / 2, "cart": h / 2 + 2 * 0.16 * h, "ball": r, "dot": 0.0}[t]
    m = re.match(r"^on\s+(incline|ramp|ground|floor|table|bar|beam|path)\b\s*(.*)$", rest, re.IGNORECASE)
    fm = re.match(r"^(?:in\s+(?:fluid|tank|water)|submerged)\b\s*(.*)$", rest, re.IGNORECASE)
    flm = re.match(rf"^floating\s*{_DG_NUM}?\s*(.*)$", rest, re.IGNORECASE)
    if m:
        which = {"ramp": "incline", "floor": "ground", "beam": "bar"}.get(m.group(1).lower(), m.group(1).lower())
        if which == "path":
            pm = re.match(rf"^\s*([A-Z][A-Za-z0-9]*)?\s*(?:at\s*)?{_DG_NUM}\s*°?\s*$", m.group(2))
            if not pm:
                raise WorksheetError("on path at 45  (the angle around the path, degrees)")
            pname = pm.group(1) or dg.last.get("path")
            if pname not in dg.surfs:
                raise WorksheetError("put a 'circle path O radius 3' line above this one")
            pth = dg.surfs[pname]
            th = const_value(pm.group(2))
            o["c"] = (pth["c"][0] + pth["R"] * math.cos(math.radians(th)),
                      pth["c"][1] + pth["R"] * math.sin(math.radians(th)))
            o.update(path=pname, theta=th)
        else:
            cp, tan, nrm, sname = _surface_at(dg, which, m.group(2))
            o["ang"] = math.atan2(nrm[1], nrm[0]) - math.pi / 2
            o["c"] = (cp[0] + nrm[0] * lift, cp[1] + nrm[1] * lift)
            o["surf"] = sname
    elif fm or flm:
        tk = dg.surf("tank")
        sub = fm.group(1) if fm else flm.group(2)
        xm = re.search(rf"\bat\s*(?:x\s*=\s*)?{_DG_NUM}", sub)
        x = const_value(xm.group(1)) if xm else tk["x0"] + tk["w"] / 2
        size = r * 2 if t == "ball" else h
        if flm:
            frac = const_value(flm.group(1)) if flm.group(1) else 0.5
            if not 0 < frac <= 1:
                raise WorksheetError("floating 0.6 = 60% of the object below the surface (0 to 1)")
            top = tk["level"] + size * (1 - frac)
        else:
            dm = re.search(rf"\bdepth\s*[:=]?\s*{_DG_NUM}", sub)
            top = tk["level"] - (const_value(dm.group(1)) if dm else 0.5 * (tk["level"] - tk["y0"] - size))
        cy = top - size / 2
        if cy - size / 2 < tk["y0"] - 1e-9:
            raise WorksheetError("the object would sit below the bottom of the tank")
        o["c"] = (x, cy)
        o["surf"] = tk["name"]
    else:
        at, rest2 = _dg_take_pair(rest)
        if at is None:
            if rest.strip() and not re.match(r"^at\s*$", rest.strip()):
                raise WorksheetError(f"didn't understand '{rest}'")
            at = (0.0, 0.0)
        elif re.sub(r"\bat\b", "", rest2).strip():
            raise WorksheetError("didn't understand '" + re.sub(r"\bat\b", "", rest2).strip() + "'")
        # blocks and carts: 'at' is the bottom centre (where they rest); balls and dots: the centre
        o["c"] = (at[0], at[1] + (lift if t in ("block", "cart") else 0.0))
    return dg.add_obj(o)


def _dg_dir(dg, o, phrase, app):
    """Direction phrase -> unit vector."""
    p = re.sub(r"\s+", " ", phrase.strip().lower())
    p = re.sub(r"\bthe\b ?", "", p).strip()
    simple = {"up": 90, "upward": 90, "upwards": 90, "down": 270, "downward": 270, "downwards": 270,
              "left": 180, "right": 0}
    if p in simple:
        return _rot((1.0, 0.0), simple[p])
    m = re.match(rf"^(?:dir|direction|angle|at)?\s*[:=]?\s*{_DG_NUM}\s*°?$", p)
    if m:
        return _rot((1.0, 0.0), const_value(m.group(1)))
    def slope():
        """(tangent, outward normal) of the surface the object rests on (else the last incline)."""
        if o and o.get("surf") in dg.surfs and dg.surfs[o["surf"]]["kind"] == "incline":
            sf = dg.surfs[o["surf"]]
            return {"tan": sf["tan"], "nrm": sf["nrm"]}
        if o and o.get("surf") in dg.surfs and dg.surfs[o["surf"]]["kind"] in ("ground", "table", "bar"):
            ex, ey = _obj_frame(o)
            return {"tan": ex, "nrm": ey}
        if dg.last.get("incline"):
            sf = dg.surfs[dg.last["incline"]]
            return {"tan": sf["tan"], "nrm": sf["nrm"]}
        if o and o.get("surf"):
            ex, ey = _obj_frame(o)
            return {"tan": ex, "nrm": ey}
        raise WorksheetError("there is no incline (or surface) for this direction")
    m = re.match(r"^(?:along|parallel to) (?:incline|slope|ramp|surface)(?: [a-z0-9]+)? (up|down)$|"
                 r"^(up|down) (?:incline|slope|ramp)$|^(?:along|parallel to) (?:incline|slope|ramp|surface) (up|down)hill$", p)
    if m:
        sf = slope()
        sgn = 1 if (m.group(1) or m.group(2) or m.group(3)) == "up" else -1
        return sf["tan"][0] * sgn, sf["tan"][1] * sgn
    if re.match(r"^(?:normal|perpendicular)(?: to (?:incline|slope|ramp|surface))?$|^out of (?:incline|slope|surface)$", p):
        sf = slope()
        return sf["nrm"]
    if re.match(r"^into (?:incline|slope|ramp|surface)$", p):
        sf = slope()
        return -sf["nrm"][0], -sf["nrm"][1]
    m = re.match(r"^(toward|towards|away from) (.+)$", p)
    if m:
        target = m.group(2).strip()
        if target in ("center", "centre"):
            if not o or "path" not in o:
                raise WorksheetError("'toward center' needs an object on a circle path")
            q = dg.surfs[o["path"]]["c"]
        elif target == "pivot":
            if not o or "pivot" not in o:
                raise WorksheetError("'toward pivot' needs a pendulum bob")
            q = o["pivot"]
        elif target.startswith("("):
            q, _ = _dg_take_pair(target)
        else:
            orig = next((n for n in dg.objs if n.lower() == target), None)
            if orig is None:
                raise WorksheetError(f"there is no object named {target}")
            q = dg.objs[orig]["c"]
        d = _unit(q[0] - app[0], q[1] - app[1])
        return d if m.group(1) != "away from" else (-d[0], -d[1])
    if p in ("along rope", "along string", "along cord", "tension"):
        for rp in dg.ropes:
            if o and o["name"] in (rp["a"], rp["b"]):
                return ("rope", rp)
        raise WorksheetError("no rope is attached to this object")
    m = re.match(r"^tangent(?: (cw|ccw|clockwise|counterclockwise))?$", p)
    if m:
        if not o or "path" not in o:
            raise WorksheetError("'tangent' needs an object on a circle path")
        pth = dg.surfs[o["path"]]
        cw = (m.group(1) in ("cw", "clockwise")) if m.group(1) else pth["cw"]
        th = o["theta"] + (-90 if cw else 90)
        return _rot((1.0, 0.0), th)
    raise WorksheetError(f"can't read the direction '{phrase.strip()}'")


def parse_diagram(lines: list) -> _Diagram:
    dg = _Diagram()
    for raw in lines:
        line = raw.strip()
        if not line:
            continue
        try:
            _parse_diagram_line(dg, line)
        except WorksheetError as e:
            km = _DG_KIND_RE.match(line)
            kind = _DG_ALIAS.get(re.sub(r"\s+", " ", km.group(1).lower()), re.sub(r"\s+", " ", km.group(1).lower())) if km else None
            hint = f" — syntax: {_DG_SYNTAX[kind]}" if kind in _DG_SYNTAX and "syntax:" not in str(e) else ""
            raise WorksheetError(f"[diagram] line '{line}': {e}{hint}") from None
    return dg


def _parse_diagram_line(dg, line):
    sm = _DG_SETTING_RE.match(line)
    if sm:
        key, val = sm.group(1).lower(), sm.group(2).strip()
        if key == "size":
            dg.size_set = True
            low = val.lower()
            if low in _DG_SIZE_IN:
                dg.size = _DG_SIZE_IN[low]
            else:
                m = re.match(r"^([\d.]+)\s*(in|cm)?$", low)
                if not m:
                    raise WorksheetError("size: use small, medium, large, or e.g. 3in")
                dg.size = float(m.group(1)) / (2.54 if m.group(2) == "cm" else 1)
        elif key == "title":
            dg.title = val
        else:
            dg.fbd = _on_off(val, "fbd")
        return
    km = _DG_KIND_RE.match(line)
    if not km:
        if _FIG_KIND_RE.match(line) or re.match(rf"^{_PNAME}\s*=\s*\(", line):
            _parse_figure_line(dg.fig, line)  # point / segment / vector / text / angle / ...
            return
        raise WorksheetError(
            "expected a setting (size, title, fbd) or one of: ground, wall, ceiling, table, incline, "
            "block, cart, ball, dot, force, velocity, acceleration, pulley, rope, hanging, spring, pendulum, "
            "projectile, circle path, object, bar, fluid tank, pipe, axes — or a [figure] item "
            "(point, segment, vector, text, angle, ...)")
    raw_kind = re.sub(r"\s+", " ", km.group(1).lower())
    body, opts = _split_opts(_merge_brackets(line), figure=True, extra=_DG_OPTS)
    rest = _DG_KIND_RE.match(body).group(2).strip()
    kind = _DG_ALIAS.get(raw_kind, raw_kind)

    if kind == "ground":
        sname = "ground"
        p0 = p1 = None
        if re.search(r"\bfrom\b", rest):
            p0, rest2 = _dg_take_pair(rest)
            p1, rest2 = _dg_take_pair(rest2)
            if p0 is None or p1 is None:
                raise WorksheetError("ground from (-4, 0) to (6, 0)")
        ym = re.search(rf"\bat\s*y\s*=\s*{_DG_NUM}", rest)
        y = const_value(ym.group(1)) if ym else (p0[1] if p0 else 0.0)
        sf = {"kind": "ground", "name": sname, "p0": p0, "p1": p1, "y": y, "opts": opts}
        dg.surfs[sname] = sf
        dg.last["ground"] = sname
        dg.draws.append(sf)
        return
    if kind in ("wall", "ceiling"):
        axis = "x" if kind == "wall" else "y"
        am = re.search(rf"\bat\s*{axis}?\s*=?\s*{_DG_NUM}", rest)
        if not am:
            raise WorksheetError(_DG_SYNTAX[kind])
        rng = re.search(rf"\bfrom\s*(?:[xy]\s*=\s*)?{_DG_NUM}\s*to\s*(?:[xy]\s*=\s*)?{_DG_NUM}", rest)
        sf = {"kind": kind, "name": kind, "at": const_value(am.group(1)), "opts": opts,
              "range": (const_value(rng.group(1)), const_value(rng.group(2))) if rng else None}
        n = sum(1 for k in dg.surfs if k.startswith(kind))
        sf["name"] = kind if n == 0 else f"{kind}{n + 1}"
        dg.surfs[sf["name"]] = sf
        dg.last[kind] = sf["name"]
        dg.draws.append(sf)
        return
    if kind == "table":
        p0, r2 = _dg_take_pair(rest)
        p1, r2 = _dg_take_pair(r2)
        if p0 is None or p1 is None or abs(p0[1] - p1[1]) > 1e-9:
            raise WorksheetError("table from (-4, 2) to (0, 2)  (a level table top)")
        if p1[0] < p0[0]:
            p0, p1 = p1, p0
        sf = {"kind": "table", "name": "table", "p0": p0, "p1": p1, "y": p0[1], "opts": opts}
        dg.surfs["table"] = sf
        dg.last["table"] = "table"
        dg.draws.append(sf)
        return
    if kind == "incline":
        nm = re.match(r"^([A-Z][A-Za-z0-9]*)\b(?!\s*\()", rest)
        sname = nm.group(1) if nm else ("incline" if "incline" not in dg.surfs else f"incline{len(dg.surfs)}")
        if nm:
            rest = rest[nm.end():]
        a, rest = _dg_take_kw(rest, "angle")
        if a is None or not 0 < a < 90:
            raise WorksheetError("give the angle (between 0 and 90): incline angle 30 base 6")
        b, rest = _dg_take_kw(rest, "base", "width")
        hh, rest = _dg_take_kw(rest, "height", "rise")
        L, rest = _dg_take_kw(rest, "length", "slope")
        ta = math.tan(math.radians(a))
        if b is None:
            b = hh / ta if hh is not None else (L * math.cos(math.radians(a)) if L is not None else None)
        if b is None or b <= 0:
            raise WorksheetError("give its size: base 6, height 3 or length 7 (the slope)")
        at, rest = _dg_take_pair(rest)
        x0, y0 = at or (0.0, 0.0)
        h = b * ta
        if opts.get("flip"):
            A, B, C = (x0 + b, y0), (x0, y0), (x0, y0 + h)
        else:
            A, B, C = (x0, y0), (x0 + b, y0), (x0 + b, y0 + h)
        tan = _unit(C[0] - A[0], C[1] - A[1])
        nrm = (-tan[1], tan[0])
        if (B[0] - A[0]) * nrm[0] + (B[1] - A[1]) * nrm[1] > 0:
            nrm = (-nrm[0], -nrm[1])
        sf = {"kind": "incline", "name": sname, "tri": (A, B, C), "p0": A, "tan": tan, "nrm": nrm,
              "L": math.dist(A, C), "angle": a, "opts": opts}
        dg.surfs[sname] = sf
        dg.last["incline"] = sname
        dg.draws.append(sf)
        return
    if kind in ("block", "cart", "ball", "dot", "object", "particle"):
        o = _parse_dg_object(dg, kind, rest, opts)
        dg.draws.append({"kind": "object", "name": o["name"]})
        return
    if kind == "pulley":
        nm = _DG_NAME_RE.match(rest)
        name = nm.group(1) if nm and nm.group(1).lower() not in _DG_RESERVED else dg.anon("pulley")
        if nm and not name.startswith("#"):
            rest = rest[nm.end():].strip()
        r, rest = _dg_take_kw(rest, "radius", "r")
        r = r or 0.35
        mount = None
        tm = re.search(r"\bat\s+(?:the\s+)?top\s+of\s+(?:the\s+)?(?:incline|ramp)(?:\s+([A-Z][A-Za-z0-9]*))?", rest, re.I)
        em = re.search(r"\bat\s+(?:the\s+)?(?:(left|right)\s+)?(?:end|edge)\s+of\s+(?:the\s+)?table", rest, re.I)
        if tm:
            sf = dg.surf("incline", tm.group(1))
            hb = next((o["h"] for o in dg.objs.values() if o.get("surf") == sf["name"] and o["type"] == "block"), 0.8)
            A, _, C = sf["tri"]
            tan, nrm = sf["tan"], sf["nrm"]
            c = (C[0] + tan[0] * r * 1.05 + nrm[0] * (hb / 2 - r), C[1] + tan[1] * r * 1.05 + nrm[1] * (hb / 2 - r))
            mount = C
        elif em:
            sf = dg.surf("table")
            right = (em.group(1) or "right").lower() == "right"
            hb = next((o["h"] for o in dg.objs.values() if o.get("surf") == "table" and o["type"] == "block"), 0.8)
            ex = sf["p1"][0] if right else sf["p0"][0]
            c = (ex + (r if right else -r) * 1.05, sf["y"] + hb / 2 - r)
            mount = (ex, sf["y"])
        else:
            c, r2 = _dg_take_pair(rest)
            if c is None:
                raise WorksheetError(_DG_SYNTAX["pulley"])
        o = dg.add_obj({"name": name, "type": "pulley", "c": c, "r": r, "opts": opts, "mount": mount,
                        "label": opts.get("label"), "ang": 0.0})
        dg.draws.append({"kind": "object", "name": o["name"]})
        return
    if kind == "rope":
        m = re.match(r"^(.+?)\s+to\s+(.+)$", rest)
        if not m:
            raise WorksheetError(_DG_SYNTAX["rope"])
        a, b = m.group(1).strip(), m.group(2).strip()
        for end in (a, b):
            if not (end.startswith("(") or end.lower() in ("ceiling", "wall", "ground") or end in dg.objs):
                dg.obj(end)
        dg.ropes.append({"a": a, "b": b, "opts": opts})
        return
    if kind == "hanging":
        nm = _DG_NAME_RE.match(rest)
        name = nm.group(1) if nm and nm.group(1).lower() not in _DG_RESERVED else dg.anon("block")
        if not name.startswith("#"):
            rest = rest[nm.end():].strip()
        L, rest = _dg_take_kw(rest, "length")
        w, rest = _dg_take_kw(rest, "width")
        h, rest = _dg_take_kw(rest, "height")
        w, h = w or 0.9, h or 0.9
        if L is None or L <= 0:
            raise WorksheetError("give the rope length: hanging B below P length 2")
        side = "left" if (opts.get("left") or re.search(r"\bleft\b", rest)) else (
            "right" if (opts.get("right") or re.search(r"\bright\b", rest)) else None)
        rest = re.sub(r"\b(left|right)\b", " ", rest).strip()
        bm = re.match(r"^(?:below|under|from)\s+(.+)$", rest)
        if not bm:
            raise WorksheetError(_DG_SYNTAX["hanging"])
        ref = bm.group(1).strip()
        cm = re.match(rf"^ceiling\s*(?:at\s*(?:x\s*=\s*)?{_DG_NUM})?$", ref)
        if ref.startswith("("):
            top_pt, _ = _dg_take_pair(ref)
            x, y_top, anchor = top_pt[0], top_pt[1] - L, ref
        elif cm:
            sf = dg.surf("ceiling")
            x = const_value(cm.group(1)) if cm.group(1) else 0.0
            x, y_top, anchor = x, sf["at"] - L, f"({x}, {sf['at']})"
        else:
            p = dg.obj(ref)
            if p["type"] == "pulley":
                if side is None:  # the first free side: left, then right (Atwood machines)
                    used = {rp.get("side") for rp in dg.ropes if ref in (rp["a"], rp["b"])}
                    for rp in dg.ropes:
                        if ref in (rp["a"], rp["b"]):
                            other = rp["b"] if rp["a"] == ref else rp["a"]
                            if other in dg.objs:
                                used.add("left" if dg.objs[other]["c"][0] < p["c"][0] else "right")
                    side = "left" if "left" not in used else "right"
                x = p["c"][0] + (p["r"] if side == "right" else -p["r"])
                y_top = p["c"][1] - L
            else:
                x, y_top = p["c"][0], _obj_boundary(p, (0.0, -1.0))[1] - L
            anchor = ref
        o = dg.add_obj({"name": name, "type": "block", "w": w, "h": h, "r": 0.3, "ang": 0.0,
                        "c": (x, y_top - h / 2), "opts": opts, "label": opts.get("label"), "surf": None,
                        "wr": 0.0})
        dg.ropes.append({"a": name, "b": anchor, "opts": {}, "side": side})
        dg.draws.append({"kind": "object", "name": o["name"]})
        return
    if kind == "spring":
        coils, rest = _dg_take_kw(rest, "coils", "turns")
        if coils is None and opts.get("coils") not in (None, True):
            coils = const_value(opts["coils"])
        coils = int(coils or 8)
        if not 2 <= coils <= 40:
            raise WorksheetError("coils: use 2 to 40")
        m = re.match(r"^(?:from\s+)?(.+?)\s+to\s+(.+)$", rest)
        if not m:
            raise WorksheetError(_DG_SYNTAX["spring"])
        dg.springs.append({"a": m.group(1).strip(), "b": m.group(2).strip(), "coils": coils, "opts": opts})
        return
    if kind == "pendulum":
        nm = _DG_NAME_RE.match(rest)
        name = nm.group(1) if nm and nm.group(1).lower() not in _DG_RESERVED else dg.anon("bob")
        if not name.startswith("#"):
            rest = rest[nm.end():].strip()
        piv, rest = _dg_take_pair(rest)
        L, rest = _dg_take_kw(rest, "length")
        a, rest = _dg_take_kw(rest, "angle")
        if piv is None or L is None or a is None:
            raise WorksheetError(_DG_SYNTAX["pendulum"])
        if not -90 < a < 90:
            raise WorksheetError("angle from the vertical: use -90 to 90 (positive = bob to the right)")
        rb = 0.075 * L
        r_opt, _ = _dg_take_kw(rest, "radius")
        rb = r_opt or rb
        c = (piv[0] + L * math.sin(math.radians(a)), piv[1] - L * math.cos(math.radians(a)))
        o = dg.add_obj({"name": name, "type": "ball", "r": rb, "c": c, "ang": 0.0, "opts": {}, "surf": None,
                        "label": None, "pivot": piv})
        dg.draws.append({"kind": "pendulum", "bob": o["name"], "pivot": piv, "L": L, "a": a, "opts": opts})
        dg.draws.append({"kind": "object", "name": o["name"]})
        return
    if kind == "projectile":
        v0, rest = _dg_take_kw(rest, "v0", "speed", "v")
        a, rest = _dg_take_kw(rest, "angle")
        gv, rest = _dg_take_kw(rest, "g")
        steps, rest = _dg_take_kw(rest, "steps", "dots")
        lm = re.search(rf"\b(?:land|lands|to)\s*(?:at\s*)?y\s*=\s*{_DG_NUM}", rest)
        vm = re.search(r"\bvelocit(?:y|ies)\s+at\s+t\s*=\s*([-\d.,\s]+)", rest)
        frm = re.search(r"\bfrom\s*\(", rest)
        x0, y0 = (0.0, 0.0)
        if frm:
            (x0, y0), _ = _dg_take_pair(rest[frm.start():])
        if v0 is None or a is None:
            raise WorksheetError(_DG_SYNTAX["projectile"])
        g = gv or 9.8
        if v0 <= 0 or g <= 0 or not -90 < a < 90:
            raise WorksheetError("v0 and g must be positive and the angle between -90 and 90")
        yl = const_value(lm.group(1)) if lm else (0.0 if y0 >= 0 else y0)
        vx, vy = v0 * math.cos(math.radians(a)), v0 * math.sin(math.radians(a))
        disc = vy * vy + 2 * g * (y0 - yl)
        if disc < 0:
            raise WorksheetError(f"the projectile never comes back down to y = {_num(yl)}")
        T = (vy + math.sqrt(disc)) / g
        if T <= 1e-9:
            raise WorksheetError("the projectile starts below its landing level")
        times = [const_value(t) for t in vm.group(1).replace(",", " ").split()] if vm else []
        for tv in times:
            if not -1e-9 <= tv <= T + 1e-9:
                raise WorksheetError(f"t = {_num(tv)} is after the landing time t = {T:.3g} s")
        comps = bool(opts.get("components") or re.search(r"\bcomponents\b", rest))
        dg.draws.append({"kind": "projectile", "x0": x0, "y0": y0, "vx": vx, "vy": vy, "g": g, "T": T,
                         "yl": yl, "steps": int(steps) if steps else 0, "times": times, "comps": comps,
                         "v0": v0, "a": a, "opts": opts})
        return
    if kind == "circle path":
        nm = re.match(r"^([A-Z][A-Za-z0-9]*)\b(?!\s*\()", rest)
        name = nm.group(1) if nm else "path"
        if nm:
            rest = rest[nm.end():]
        R, rest = _dg_take_kw(rest, "radius", "r")
        at, rest = _dg_take_pair(rest)
        if R is None or R <= 0:
            raise WorksheetError(_DG_SYNTAX["circle path"])
        cw = bool(opts.get("cw") or re.search(r"\b(cw|clockwise)\b", rest))
        sf = {"kind": "path", "name": name, "c": at or (0.0, 0.0), "R": R, "cw": cw, "opts": opts,
              "named": bool(nm)}
        dg.surfs[name] = sf
        dg.last["path"] = name
        dg.draws.append(sf)
        if nm and re.fullmatch(_PNAME, name) and name not in dg.fig.pts:
            dg.fig.define(name, *sf["c"])
            dg.fig.hidden.add(name)
        return
    if kind == "bar":
        nm = re.match(r"^([A-Z][A-Za-z0-9]*)\b(?!\s*\()", rest)
        name = nm.group(1) if nm else "bar"
        if nm:
            rest = rest[nm.end():]
        p0, r2 = _dg_take_pair(rest)
        p1, r2 = _dg_take_pair(r2)
        if p0 is None or p1 is None:
            raise WorksheetError(_DG_SYNTAX["bar"])
        u = _unit(p1[0] - p0[0], p1[1] - p0[1])
        pv, _ = _dg_take_kw(r2, "pivot at", "pivot", "fulcrum at", "fulcrum")
        th, _ = _dg_take_kw(r2, "thickness")
        o = dg.add_obj({"name": name, "type": "bar", "p0": p0, "p1": p1, "u": u, "len": math.dist(p0, p1),
                        "c": ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2), "pivot": pv, "thick": th,
                        "opts": opts, "ang": math.atan2(u[1], u[0]), "label": opts.get("label")})
        if pv is not None and not -1e-9 <= pv <= o["len"] + 1e-9:
            raise WorksheetError(f"pivot at {_num(pv)} is off the bar (length {_fmt_len(o['len'])})")
        dg.surfs[name] = {"kind": "bar", "name": name}
        dg.last["bar"] = name
        dg.draws.append({"kind": "object", "name": name})
        return
    if kind == "tank":
        nm = re.match(r"^([A-Z][A-Za-z0-9]*)\b(?!\s*\()", rest)
        name = nm.group(1) if nm else "tank"
        if nm:
            rest = rest[nm.end():]
        w, rest = _dg_take_kw(rest, "width")
        h, rest = _dg_take_kw(rest, "height")
        lv, rest = _dg_take_kw(rest, "level", "depth", "fill")
        at, rest = _dg_take_pair(rest)
        if None in (w, h, lv) or not 0 < lv <= h:
            raise WorksheetError(_DG_SYNTAX["tank"] + " (level between 0 and the height)")
        x0, y0 = at or (0.0, 0.0)
        sf = {"kind": "tank", "name": name, "x0": x0, "y0": y0, "w": w, "h": h, "level": y0 + lv,
              "opts": opts}
        dg.surfs[name] = sf
        dg.last["tank"] = name
        dg.draws.append(sf)
        return
    if kind == "pipe":
        m = re.search(rf"\bwidth\s*{_DG_NUM}\s*to\s*(?:width\s*)?{_DG_NUM}", rest)
        if not m:
            raise WorksheetError(_DG_SYNTAX["pipe"])
        w1, w2 = const_value(m.group(1)), const_value(m.group(2))
        r2 = rest[:m.start()] + " " + rest[m.end():]
        L, r2 = _dg_take_kw(r2, "length")
        rise, r2 = _dg_take_kw(r2, "rise")
        at, r2 = _dg_take_pair(r2)
        L = L or 4 * max(w1, w2)
        flow = bool(opts.get("flow") or re.search(r"\bflow\b", rest))
        dg.draws.append({"kind": "pipe", "w1": w1, "w2": w2, "L": L, "rise": rise or 0.0,
                         "at": at or (0.0, 0.0), "flow": flow, "opts": opts})
        return
    if kind == "axes":
        om = re.search(r"\bon\s+([A-Za-z][A-Za-z0-9]*)", rest)
        o = dg.obj(om.group(1)) if om else None
        L, rest = _dg_take_kw(rest, "length")
        tilt = bool(re.search(r"\balong\s+(?:the\s+)?(?:incline|slope|ramp)\b", rest))
        dg.draws.append({"kind": "axes", "obj": o["name"] if o else None, "L": L, "tilt": tilt,
                         "opts": opts})
        return
    if kind == "force":
        default_color = {"force": "wsnavy", "velocity": "wsgreen", "acceleration": "wspurple"}[raw_kind]
        label, rest = _dg_take_label(rest)
        label = opts.get("label") or label
        L, rest = _dg_take_kw(rest, "length", "size", "magnitude")
        om = re.match(r"^on\s+(\([^)]*\)|[A-Za-z][A-Za-z0-9]*'*)\s*(.*)$", rest)
        if not om:
            raise WorksheetError(_DG_SYNTAX["force"])
        ref, phrase = om.group(1), om.group(2).strip()
        if ref.startswith("("):
            p, _ = _dg_take_pair(ref)
            o = dg.add_obj({"name": dg.anon("pt"), "type": "point", "c": p, "ang": 0.0, "opts": {},
                            "label": None})
        else:
            o = dg.obj(ref)
        at = None
        if o["type"] == "bar":
            am = re.search(rf"\bat\s*{_DG_NUM}", phrase)
            if not am:
                raise WorksheetError("say where on the bar: force on bar at 5 down length 1.5")
            at = const_value(am.group(1))
            if not -1e-9 <= at <= o["len"] + 1e-9:
                raise WorksheetError(f"at {_num(at)} is off the bar (length {_fmt_len(o['len'])})")
            phrase = (phrase[:am.start()] + " " + phrase[am.end():]).strip()
            app = (o["p0"][0] + o["u"][0] * at, o["p0"][1] + o["u"][1] * at)
        else:
            app = o["c"]
        if not phrase:
            if "path" in o and raw_kind == "velocity":
                phrase = "tangent"
            else:
                raise WorksheetError("give a direction (dir 90, up, down, along incline up, toward B, ...)")
        d = _dg_dir(dg, o, phrase, app)
        f = {"obj": o["name"], "dir": d, "L": L if L is not None else 1.5, "label": label, "opts": opts,
             "at": at, "color": opts.get("color", default_color), "kind": raw_kind, "app": app}
        if L is not None and L <= 0:
            raise WorksheetError("length must be positive")
        dg.forces.append(f)
        return
    raise WorksheetError(f"'{kind}' isn't supported here")


# ---- rendering ---------------------------------------------------------

def _pulley_tangent(c, r, q, under=False):
    """Tangent point on circle (c, r) for a rope coming from q (over the top by default)."""
    dx, dy = q[0] - c[0], q[1] - c[1]
    d = math.hypot(dx, dy)
    if d <= r * (1 + 1e-9):
        raise WorksheetError("a rope end is inside the pulley")
    phi, alpha = math.atan2(dy, dx), math.acos(r / d)
    cands = [(c[0] + r * math.cos(phi + s * alpha), c[1] + r * math.sin(phi + s * alpha)) for s in (1, -1)]
    return (min if under else max)(cands, key=lambda p: p[1])


def _rect_corners(o):
    ex, ey = _obj_frame(o)
    cx, cy = o["c"]
    w, h = o["w"] / 2, o["h"] / 2
    return [(cx + sx * w * ex[0] + sy * h * ey[0], cy + sx * w * ex[1] + sy * h * ey[1])
            for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


def _seg_hits_box(q0, q1, cx, cy, hw, hh) -> bool:
    """Does segment q0-q1 cross the box |x - cx| <= hw, |y - cy| <= hh? (Liang-Barsky)"""
    t0, t1 = 0.0, 1.0
    dx, dy = q1[0] - q0[0], q1[1] - q0[1]
    for p_, q_ in ((-dx, q0[0] - (cx - hw)), (dx, (cx + hw) - q0[0]),
                   (-dy, q0[1] - (cy - hh)), (dy, (cy + hh) - q0[1])):
        if abs(p_) < 1e-12:
            if q_ < 0:
                return False
            continue
        r = q_ / p_
        if p_ < 0:
            t0 = max(t0, r)
        else:
            t1 = min(t1, r)
        if t0 > t1:
            return False
    return True


def _fmt_num(v: float) -> str:
    if abs(v - round(v)) < 1e-9:
        return str(int(round(v)))
    return f"{v:.3g}" if abs(v) < 100 else f"{v:.1f}"


def render_diagram(lines: list) -> str:
    dg = parse_diagram(lines)
    objs, surfs = dg.objs, dg.surfs

    # ---- resolve ropes (pulley tangents) and springs, in figure units -----
    def surface_ref(ref, other):
        """'wall' / 'wall2' / 'ceiling' / 'ground' -> that surface (a bare 'wall' = the nearest one)."""
        low = ref.lower()
        base = re.sub(r"\d+$", "", low)
        if low != base:
            if low not in surfs:
                raise WorksheetError(f"there is no {ref}")
            return surfs[low]
        cands = [sf for sf in surfs.values() if sf["kind"] == base]
        if not cands:
            raise WorksheetError(f"put {'an' if base[0] in 'aeiou' else 'a'} '{base}' line above this one")
        if other is None or base == "ground":
            return cands[0]
        return min(cands, key=lambda sf: abs(sf["at"] - (other[0] if base == "wall" else other[1])))

    def end_kind(ref):
        low = ref.lower()
        if ref.startswith("("):
            return "point"
        if re.sub(r"\d+$", "", low) in ("ceiling", "wall", "ground"):
            return "surface"
        o = dg.obj(ref)
        return "pulley" if o["type"] == "pulley" else "object"

    def end_update(ref, kind, other, under=False):
        """Attachment point of one end of a rope/spring, given the other end's point."""
        if kind == "point":
            return _dg_take_pair(ref)[0]
        if kind == "surface":
            if other is None:
                raise WorksheetError(f"a rope/spring can't run from {ref} to another surface")
            sf = surface_ref(ref, other)
            return {"ceiling": (other[0], sf.get("at", 0)), "wall": (sf.get("at", 0), other[1]),
                    "ground": (other[0], sf.get("y", 0))}[sf["kind"]]
        o = dg.obj(ref)
        if other is None:
            return o["c"]
        if kind == "pulley":
            return _pulley_tangent(o["c"], o["r"], other, under)
        if math.dist(other, o["c"]) < 1e-12:
            return o["c"]
        return _obj_boundary(o, _unit(other[0] - o["c"][0], other[1] - o["c"][1]))

    def resolve(a, b, under=False):
        ka, kb = end_kind(a), end_kind(b)
        if ka == kb == "surface":
            raise WorksheetError(f"[diagram] {a} to {b}: one end must be an object or a point")
        init = lambda ref, k: (_dg_take_pair(ref)[0] if k == "point" else  # noqa: E731
                               None if k == "surface" else dg.obj(ref)["c"])
        pa, pb = init(a, ka), init(b, kb)
        for _ in range(4):
            pa = end_update(a, ka, pb, under)
            pb = end_update(b, kb, pa, under)
        return pa, pb, ka, kb

    wraps = {}  # pulley name -> [(tangent point, under)]
    rope_segs = []
    for rp in dg.ropes:
        under = bool(rp["opts"].get("under"))
        try:
            pa, pb, ka, kb = resolve(rp["a"], rp["b"], under)
        except WorksheetError as e:
            raise WorksheetError(f"[diagram] rope {rp['a']} to {rp['b']}: {e}") from None
        for ref, k, pt in ((rp["a"], ka, pa), (rp["b"], kb, pb)):
            if k == "pulley":
                wraps.setdefault(ref, []).append((pt, under))
        rp["pts"] = (pa, pb)
        rope_segs.append((pa, pb, rp["opts"]))

    spring_segs = []
    for sp in dg.springs:
        if "pulley" in (end_kind(sp["a"]), end_kind(sp["b"])):
            raise WorksheetError(f"[diagram] spring {sp['a']} to {sp['b']}: a spring can't attach to a pulley")
        try:
            pa, pb, _, _ = resolve(sp["a"], sp["b"])
        except WorksheetError as e:
            raise WorksheetError(f"[diagram] spring {sp['a']} to {sp['b']}: {e}") from None
        if math.dist(pa, pb) < 1e-9:
            raise WorksheetError(f"[diagram] spring {sp['a']} to {sp['b']} has zero length")
        spring_segs.append((pa, pb, sp))

    # ---- bounding box ---------------------------------------------------
    bb = []
    for o in objs.values():
        t = o["type"]
        if t in ("block", "cart"):
            bb += _rect_corners(o)
            if t == "cart":
                bb.append(_obj_contact(o))
        elif t in ("ball", "pulley"):
            bb += [(o["c"][0] - o["r"], o["c"][1] - o["r"]), (o["c"][0] + o["r"], o["c"][1] + o["r"])]
        elif t == "bar":
            bb += [o["p0"], o["p1"]]
        else:
            bb.append(o["c"])
    for it in dg.draws:
        k = it["kind"]
        if k == "incline":
            bb += list(it["tri"])
        elif k == "table":
            bb += [it["p0"], it["p1"], (it["p0"][0], min(0.0, it["y"])), (it["p1"][0], min(0.0, it["y"]))]
        elif k == "ground" and it["p0"]:
            bb += [it["p0"], it["p1"]]
        elif k == "path":
            bb += [(it["c"][0] - it["R"], it["c"][1] - it["R"]), (it["c"][0] + it["R"], it["c"][1] + it["R"])]
        elif k == "tank":
            bb += [(it["x0"], it["y0"]), (it["x0"] + it["w"], it["y0"] + it["h"])]
        elif k == "pipe":
            (x, y), wmax = it["at"], max(it["w1"], it["w2"])
            bb += [(x, y - wmax / 2), (x + it["L"], y + it["rise"] + wmax / 2)]
        elif k == "pendulum":
            px, py = it["pivot"]
            bb += [(px, py), (px, py - it["L"])]
        elif k == "projectile":
            T = it["T"]
            for j in range(41):
                tv = T * j / 40
                bb.append((it["x0"] + it["vx"] * tv, it["y0"] + it["vy"] * tv - it["g"] * tv * tv / 2))
        elif k in ("wall", "ceiling") and it["range"]:
            a0, a1 = it["range"]
            bb += [(it["at"], a0), (it["at"], a1)] if k == "wall" else [(a0, it["at"]), (a1, it["at"])]
    for pa, pb, _ in rope_segs + spring_segs:
        bb += [pa, pb]
    for f in dg.forces:
        app = f["app"]
        sgn = -1 if f["opts"].get("push") else 1
        bb += [app] if f["dir"][0] == "rope" else \
            [app, (app[0] + sgn * f["dir"][0] * f["L"], app[1] + sgn * f["dir"][1] * f["L"])]
    bb += _figure_bb(dg.fig) if dg.fig.items or dg.fig.shown else []
    # projectile velocity arrows are part of the picture too
    proj_scale = {}
    for it in dg.draws:
        if it["kind"] == "projectile":
            R = it["vx"] * it["T"]
            Hm = max(it["y0"] + (it["vy"] ** 2 / (2 * it["g"]) if it["vy"] > 0 else 0) - it["yl"], 1e-9)
            vs = const_value(it["opts"]["vscale"]) if isinstance(it["opts"].get("vscale"), str) else \
                0.2 * max(abs(R), 2 * Hm) / it["v0"]
            proj_scale[id(it)] = vs
            for tv in it["times"]:
                x = it["x0"] + it["vx"] * tv
                y = it["y0"] + it["vy"] * tv - it["g"] * tv * tv / 2
                bb.append((x + it["vx"] * vs, y + (it["vy"] - it["g"] * tv) * vs))
    # walls / ceilings / auto ground take the scene's extent
    for it in dg.draws:
        if it["kind"] in ("wall", "ceiling") and not it["range"]:
            bb.append((it["at"], bb[0][1] if bb else 0) if it["kind"] == "wall" else (bb[0][0] if bb else 0, it["at"]))
    if not bb:
        raise WorksheetError("[diagram] block has nothing to draw")
    xs, ys = [p[0] for p in bb], [p[1] for p in bb]
    X0, X1, Y0, Y1 = min(xs), max(xs), min(ys), max(ys)
    span = max(X1 - X0, Y1 - Y0, 1e-6)
    for it in dg.draws:
        if it["kind"] == "ground" and not it["p0"]:
            m_ = 0.12 * span
            it["p0"], it["p1"] = (X0 - m_, it["y"]), (X1 + m_, it["y"])
            Y0, Y1 = min(Y0, it["y"]), max(Y1, it["y"])
            X0, X1 = X0 - m_, X1 + m_
        if it["kind"] == "wall" and not it["range"]:
            g_ = surfs.get("ground")
            lo = g_["y"] if g_ else Y0
            it["range"] = (min(lo, Y0), Y1 + 0.1 * span)
        if it["kind"] == "ceiling" and not it["range"]:
            it["range"] = (X0 - 0.1 * span, X1 + 0.1 * span)
    for it in dg.draws:
        if it["kind"] == "wall":
            Y0, Y1 = min(Y0, it["range"][0]), max(Y1, it["range"][1])
            X0, X1 = min(X0, it["at"]), max(X1, it["at"])
        if it["kind"] == "ceiling":
            X0, X1 = min(X0, it["range"][0]), max(X1, it["range"][1])
            Y0, Y1 = min(Y0, it["at"]), max(Y1, it["at"])
    bw, bh = max(X1 - X0, 1e-9), max(Y1 - Y0, 1e-9)
    if bw < 1e-6 and bh < 1e-6:
        bw = bh = 1.0
    W = dg.size
    s = min(W / bw if bw > 1e-6 else 1e9, W / bh if bh > 1e-6 else 1e9)
    scx, scy = (X0 + X1) / 2, (Y0 + Y1) / 2

    def u(pt):
        return pt * _PT_IN / s

    def xy(p):
        return f"({_num(p[0])},{_num(p[1])})"

    def P(p):  # figure units -> paper pt (for label collision tests)
        return p[0] * s * 72.27, p[1] * s * 72.27

    layer = {k: [] for k in ("back", "fill", "rope", "obj", "wrap", "water", "path", "fig", "force", "label")}
    obstacles = []   # paper-pt segments that labels should avoid
    boxes = []       # paper-pt label boxes already placed (cx, cy, hw, hh)
    stroke = "line width=0.9pt, line cap=round, line join=round"
    fbd = dg.fbd

    def hatch(p0, p1, side, color="black"):
        """A surface line p0-p1 with short hatch strokes on the given side (unit normal)."""
        L = math.dist(p0, p1)
        if L < 1e-12:
            return
        t = _unit(p1[0] - p0[0], p1[1] - p0[1])
        layer["back"].append(rf"\draw[draw={color}, line width=1pt] {xy(p0)} -- {xy(p1)};")
        n = max(1, int(L / u(5.5)))
        segs = []
        for k in range(n + 1):
            q = (p0[0] + t[0] * L * k / n, p0[1] + t[1] * L * k / n)
            e = (q[0] + side[0] * u(4.5) - t[0] * u(3.2), q[1] + side[1] * u(4.5) - t[1] * u(3.2))
            segs.append(f"{xy(q)} -- {xy(e)}")
        layer["back"].append(rf"\draw[draw={color}!70, line width=0.45pt] " + " ".join(segs) + ";")
        obstacles.append((P(p0), P(p1)))
        off = (side[0] * u(4), side[1] * u(4))  # the hatched strip repels labels too
        obstacles.append((P((p0[0] + off[0], p0[1] + off[1])), P((p1[0] + off[0], p1[1] + off[1]))))

    block_labels, arrow_segs, late_labels = [], [], []

    def arrow(a, b, color, width="1.2pt", head=(7, 5.5), extra=""):
        arrow_segs.append((P(a), P(b)))
        layer["force"].append(rf"\draw[draw={color}, line width={width}, line cap=round, "
                              rf"-{{Stealth[length={head[0]}pt, width={head[1]}pt]}}{extra}] {xy(a)} -- {xy(b)};")
        obstacles.append((P(a), P(b)))

    def place_label(text, cands, color="black"):
        """cands: [(anchor point, unit direction to push the label away)] in figure units."""
        hw, hh = _est_label_pt(text)
        best, best_c = None, None
        for k, (pt, d) in enumerate(cands):
            px, py = P(pt)
            ext = abs(d[0]) * hw + abs(d[1]) * hh + 2.0
            cx, cy = px + d[0] * ext, py + d[1] * ext
            score = k * 0.01
            for (bx, by, bhw, bhh) in boxes:
                ox = min(cx + hw, bx + bhw) - max(cx - hw, bx - bhw)
                oy = min(cy + hh, by + bhh) - max(cy - hh, by - bhh)
                if ox > 0 and oy > 0:
                    score += 10 + ox * oy / 10
            for (q0, q1) in obstacles:
                if _seg_hits_box(q0, q1, cx, cy, hw + 0.5, hh + 0.5):
                    score += 1
            if best is None or score < best:
                best, best_c = score, (cx, cy)
        boxes.append((best_c[0], best_c[1], hw, hh))
        layer["label"].append(rf"\node[font=\small, text={color}, inner sep=0.8pt, {_LBL_BG}] at "
                              f"({_num(best_c[0] / 72.27 / s)},{_num(best_c[1] / 72.27 / s)}) "
                              f"{{{inline_format(text)}}};")

    # ---- structures ------------------------------------------------------
    for it in dg.draws:
        k = it["kind"]
        o_ = it.get("opts", {})
        col = o_.get("color", "black")
        if fbd and k not in ("object", "axes"):
            continue
        if k == "ground":
            p0, p1 = it["p0"], it["p1"]
            t = _unit(p1[0] - p0[0], p1[1] - p0[1])
            side = (t[1], -t[0])
            if o_.get("flip"):
                side = (-side[0], -side[1])
            hatch(p0, p1, side, col)
        elif k in ("wall", "ceiling"):
            a0, a1 = it["range"]
            if k == "wall":
                p0, p1 = (it["at"], a0), (it["at"], a1)
                side = (-1.0, 0.0) if scx >= it["at"] else (1.0, 0.0)
            else:
                p0, p1 = (a0, it["at"]), (a1, it["at"])
                side = (0.0, 1.0) if scy <= it["at"] else (0.0, -1.0)
            if o_.get("flip"):
                side = (-side[0], -side[1])
            hatch(p0, p1, side, col)
        elif k == "table":
            (x0, y), (x1, _) = it["p0"], it["p1"]
            th = min(u(5), 0.25 * abs(y) if y > 0 else u(5))
            layer["back"].append(rf"\filldraw[fill=black!12, draw={col}, line width=0.8pt] "
                                 f"({_num(x0)},{_num(y - th)}) rectangle ({_num(x1)},{_num(y)});")
            if y > 3 * th:
                inset = min(0.12 * (x1 - x0), u(10))
                layer["back"].append(rf"\draw[draw={col}, line width=1.6pt] ({_num(x0 + inset)},{_num(y - th)}) -- "
                                     f"({_num(x0 + inset)},0) ({_num(x1 - inset)},{_num(y - th)}) -- ({_num(x1 - inset)},0);")
            obstacles.append((P((x0, y)), P((x1, y))))
        elif k == "incline":
            A, B, C = it["tri"]
            layer["back"].append(rf"\filldraw[fill=black!7, draw={col}, {stroke}] {xy(A)} -- {xy(B)} -- {xy(C)} -- cycle;")
            obstacles += [(P(A), P(C)), (P(A), P(B)), (P(B), P(C))]
            a = it["angle"]
            start = 0.0 if not o_.get("flip") else 180.0 - a
            r = min(u(16), 0.3 * math.dist(A, B))
            sp = (A[0] + r * math.cos(math.radians(start)), A[1] + r * math.sin(math.radians(start)))
            layer["back"].append(rf"\draw[draw={col}, line width=0.65pt] {xy(sp)} arc[start angle={_num(start)}, "
                                 f"end angle={_num(start + a)}, radius={_num(r)}];")
            txt = o_.get("label") or _fmt_deg(a)
            bis = math.radians(start + a / 2)
            hw, hh = _est_label_pt(txt)
            need = u(max(hw, hh) + 1) / max(math.tan(math.radians(a / 2)), 0.05)
            dd = max(r + u(3), min(need, u(40)))
            lp = (A[0] + dd * math.cos(bis), A[1] + dd * math.sin(bis))
            layer["label"].append(rf"\node[font=\small, anchor={_num(math.degrees(bis) + 180)}, inner sep=1pt] "
                                  f"at {xy(lp)} {{{inline_format(txt)}}};")
            boxes.append((*P(lp), hw, hh))
        elif k == "path":
            c, R = it["c"], it["R"]
            layer["back"].append(rf"\draw[draw={o_.get('color', 'black!55')}, line width=0.7pt, dash pattern=on 4pt off 2.5pt] "
                                 f"{xy(c)} circle[radius={_num(R)}];")
            if it["named"]:
                layer["back"].append(rf"\fill {xy(c)} circle[radius={_num(u(1.7))}];")
                layer["label"].append(rf"\node[font=\small, anchor=north east, inner sep=1.4pt] at {xy(c)} "
                                      f"{{{_dg_name_tex(it['name'])}}};")
        elif k == "tank":
            x0, y0, w, h, lv = it["x0"], it["y0"], it["w"], it["h"], it["level"]
            layer["water"].append(rf"\fill[wsblue, fill opacity=0.22] ({_num(x0)},{_num(y0)}) rectangle "
                                  f"({_num(x0 + w)},{_num(lv)});")
            layer["water"].append(rf"\draw[draw=wsblue, line width=0.8pt] ({_num(x0)},{_num(lv)}) -- ({_num(x0 + w)},{_num(lv)});")
            tx = x0 + 0.8 * w
            layer["water"].append(rf"\draw[draw=wsblue, line width=0.6pt] ({_num(tx - u(3.5))},{_num(lv + u(5))}) -- "
                                  f"({_num(tx + u(3.5))},{_num(lv + u(5))}) -- ({_num(tx)},{_num(lv)}) -- cycle;")
            layer["back"].append(rf"\draw[draw={col}, line width=1.4pt, line join=round] ({_num(x0)},{_num(y0 + h)}) -- "
                                 f"({_num(x0)},{_num(y0)}) -- ({_num(x0 + w)},{_num(y0)}) -- ({_num(x0 + w)},{_num(y0 + h)});")
            obstacles += [(P((x0, y0)), P((x0, y0 + h))), (P((x0 + w, y0)), P((x0 + w, y0 + h)))]
        elif k == "pipe":
            (x, y), L, w1, w2, rise = it["at"], it["L"], it["w1"], it["w2"], it["rise"]
            a1, a2 = x + 0.4 * L, x + 0.6 * L
            top = [(x, y + w1 / 2), (a1, y + w1 / 2), (a2, y + rise + w2 / 2), (x + L, y + rise + w2 / 2)]
            bot = [(x, y - w1 / 2), (a1, y - w1 / 2), (a2, y + rise - w2 / 2), (x + L, y + rise - w2 / 2)]
            layer["fill"].append(rf"\fill[wsblue, fill opacity=0.18] " + " -- ".join(xy(p) for p in top + bot[::-1]) + " -- cycle;")
            for line_ in (top, bot):
                layer["back"].append(rf"\draw[draw={col}, line width=1.3pt, line join=round] " + " -- ".join(xy(p) for p in line_) + ";")
                obstacles += [(P(a_), P(b_)) for a_, b_ in zip(line_, line_[1:])]
            layer["back"].append(rf"\draw[draw={col}!55, line width=0.5pt, dash pattern=on 2pt off 2pt] "
                                 f"{xy(top[0])} -- {xy(bot[0])} {xy(top[-1])} -- {xy(bot[-1])};")
            labs = [t_.strip() for t_ in str(o_.get("labels", "")).split("|")] if isinstance(o_.get("labels"), str) else []
            if it["flow"]:
                v1, v2 = 1 / w1 ** 2, 1 / w2 ** 2
                k_ = 0.3 * L / max(v1, v2)
                for (cx_, cy_), v, ln in (((x + 0.2 * L, y), v1, 0), ((x + 0.8 * L, y + rise), v2, 1)):
                    ln_ = v * k_
                    a_, b_ = (cx_ - ln_ / 2, cy_), (cx_ + ln_ / 2, cy_)
                    arrow(a_, b_, "wsnavy")
                    if ln < len(labs) and labs[ln]:
                        place_label(labs[ln], [(((a_[0] + b_[0]) / 2, cy_ + u(3)), (0.0, 1.0)),
                                               (((a_[0] + b_[0]) / 2, cy_ - u(3)), (0.0, -1.0))], "wsnavy")
            elif labs:
                for (cx_, cy_), ln in (((x + 0.2 * L, y), 0), ((x + 0.8 * L, y + rise), 1)):
                    if ln < len(labs) and labs[ln]:
                        place_label(labs[ln], [((cx_, cy_), (0.0, 0.0))])
        elif k == "pendulum":
            (px, py), L, a = it["pivot"], it["L"], it["a"]
            bob = objs[it["bob"]]
            hw_ = u(13)
            hatch((px - hw_, py), (px + hw_, py), (0.0, 1.0))
            layer["rope"].append(rf"\draw[draw=black!55, line width=0.6pt, dash pattern=on 3pt off 2pt] "
                                 f"{xy((px, py))} -- {xy((px, py - L))};")
            d = _unit(bob["c"][0] - px, bob["c"][1] - py)
            end = (bob["c"][0] - d[0] * bob["r"], bob["c"][1] - d[1] * bob["r"])
            layer["rope"].append(rf"\draw[draw=black, line width=0.8pt] {xy((px, py))} -- {xy(end)};")
            obstacles += [(P((px, py)), P(end)), (P((px, py)), P((px, py - L)))]
            if o_.get("swing"):
                layer["rope"].append(rf"\draw[draw=black!45, line width=0.6pt, dash pattern=on 0.9pt off 2.2pt] "
                                     f"{xy((px + L * math.sin(math.radians(-abs(a))), py - L * math.cos(math.radians(a))))} "
                                     f"arc[start angle={_num(270 - abs(a))}, end angle={_num(270 + abs(a))}, radius={_num(L)}];")
            if abs(a) > 0.5:
                r = min(u(18), 0.35 * L)
                st = 270.0 if a > 0 else 270.0 + a
                sp = (px + r * math.cos(math.radians(st)), py + r * math.sin(math.radians(st)))
                layer["rope"].append(rf"\draw[draw=black, line width=0.65pt] {xy(sp)} arc[start angle={_num(st)}, "
                                     f"end angle={_num(st + abs(a))}, radius={_num(r)}];")
                txt = o_.get("label") or _fmt_deg(abs(a))
                bis = math.radians(st + abs(a) / 2)
                hw, hh = _est_label_pt(txt)
                need = u(max(hw, hh) + 1) / max(math.tan(math.radians(abs(a) / 2)), 0.05)
                dd = max(r + u(3), min(need, u(40)))
                lp = (px + dd * math.cos(bis), py + dd * math.sin(bis))
                layer["label"].append(rf"\node[font=\small, anchor={_num(math.degrees(bis) + 180)}, inner sep=1pt] "
                                      f"at {xy(lp)} {{{inline_format(txt)}}};")
                boxes.append((*P(lp), hw, hh))
        elif k == "projectile":
            x0, y0, vx, vy, g, T = it["x0"], it["y0"], it["vx"], it["vy"], it["g"], it["T"]
            pos = lambda tv: (x0 + vx * tv, y0 + vy * tv - g * tv * tv / 2)  # noqa: E731
            pts = [pos(T * j / 120) for j in range(121)]
            layer["path"].append(rf"\draw[draw={o_.get('color', 'black')}, line width=0.9pt"
                                 + (", dash pattern=on 4pt off 2.5pt" if o_.get("style") == "dashed" else "")
                                 + "] " + " -- ".join(xy(p) for p in pts) + ";")
            obstacles += [(P(a_), P(b_)) for a_, b_ in zip(pts[::10], pts[10::10])]
            if it["steps"]:
                for j in range(it["steps"] + 1):
                    layer["path"].append(rf"\fill[black] {xy(pos(T * j / it['steps']))} circle[radius={_num(u(2.1))}];")
            vs = proj_scale[id(it)]
            vlabels = [t_.strip() for t_ in it["opts"]["vlabels"].split("|")] if isinstance(it["opts"].get("vlabels"), str) else []
            for j, tv in enumerate(it["times"]):
                p = pos(tv)
                v = (vx, vy - g * tv)
                tip = (p[0] + v[0] * vs, p[1] + v[1] * vs)
                layer["path"].append(rf"\fill[black] {xy(p)} circle[radius={_num(u(2.1))}];")
                if it["comps"]:
                    for cv in ((v[0], 0.0), (0.0, v[1])):
                        if math.hypot(*cv) * vs > u(4):
                            arrow(p, (p[0] + cv[0] * vs, p[1] + cv[1] * vs), "wsgreen!80!black", "0.8pt", (5, 4),
                                  ", dash pattern=on 3pt off 2pt")
                arrow(p, tip, "wsgreen")
                if j < len(vlabels) and vlabels[j]:
                    d = _unit(*v)
                    place_label(vlabels[j], [(tip, d), (tip, (-d[1], d[0])), (tip, (d[1], -d[0]))], "wsgreen!70!black")
                if abs(tv) < 1e-12 and abs(it["a"]) > 0.5:
                    r = u(18)
                    st = 0.0 if it["a"] > 0 else it["a"]
                    sp = (p[0] + r * math.cos(math.radians(st)), p[1] + r * math.sin(math.radians(st)))
                    layer["path"].append(rf"\draw[draw=black!60, line width=0.5pt, dash pattern=on 2pt off 1.5pt] "
                                         f"{xy(p)} -- {xy((p[0] + u(28), p[1]))};")
                    layer["path"].append(rf"\draw[draw=black, line width=0.6pt] {xy(sp)} arc[start angle={_num(st)}, "
                                         f"end angle={_num(st + abs(it['a']))}, radius={_num(r)}];")
                    bis = math.radians(st + abs(it["a"]) / 2)
                    lp = (p[0] + (r + u(4)) * math.cos(bis), p[1] + (r + u(4)) * math.sin(bis))
                    txt = _fmt_deg(it["a"])
                    layer["label"].append(rf"\node[font=\small, anchor={_num(math.degrees(bis) + 180)}, inner sep=1pt] "
                                          f"at {xy(lp)} {{{inline_format(txt)}}};")
                    boxes.append((*P(lp), *_est_label_pt(txt)))
            unit = " m" if abs(g - 9.8) < 0.06 or abs(g - 10) < 1e-9 else (" ft" if abs(g - 32) < 0.3 else "")
            R = vx * T
            if o_.get("range"):
                yd = it["yl"] - u(16)
                txt = o_["range"] if isinstance(o_["range"], str) else f"$R = {_fmt_num(R)}${unit}"
                layer["path"].append(rf"\draw[draw=black, line width=0.6pt, <->, >={{Stealth[length=4.5pt, width=3.6pt]}}] "
                                     f"{xy((x0, yd))} -- {xy((x0 + R, yd))};")
                layer["path"].append(rf"\draw[draw=black!60, line width=0.4pt] {xy((x0, it['yl']))} -- {xy((x0, yd - u(3)))} "
                                     f"{xy((x0 + R, it['yl']))} -- {xy((x0 + R, yd - u(3)))};")
                layer["label"].append(rf"\node[font=\small, fill=white, inner sep=1.2pt] at {xy((x0 + R / 2, yd))} "
                                      f"{{{inline_format(txt)}}};")
            if o_.get("height") and vy > 0:
                ta = vy / g
                xa, ya = pos(ta)
                Hm = ya - it["yl"]
                txt = o_["height"] if isinstance(o_["height"], str) else f"$H = {_fmt_num(Hm)}${unit}"
                layer["path"].append(rf"\draw[draw=black, line width=0.6pt, dash pattern=on 3pt off 2pt] "
                                     f"{xy((xa, it['yl']))} -- {xy((xa, ya))};")
                lp = (xa + u(3), it["yl"] + Hm / 2)
                layer["label"].append(rf"\node[font=\small, anchor=west, {_LBL_BG}, inner sep=1.2pt] at {xy(lp)} "
                                      f"{{{inline_format(txt)}}};")
                boxes.append((*P(lp), *_est_label_pt(txt)))
        elif k == "axes":
            o = objs[it["obj"]] if it["obj"] else None
            c = o["c"] if o else (0.0, 0.0)
            ex = (1.0, 0.0)
            if it["tilt"]:
                sname = o.get("surf") if o and o.get("surf") in surfs and surfs[o["surf"]]["kind"] == "incline" \
                    else dg.last.get("incline")
                if not sname:
                    raise WorksheetError("[diagram] axes along incline: there is no incline")
                ex = surfs[sname]["tan"]
            ey = (-ex[1], ex[0])
            L = it["L"] or (1.0 if not o else max(o.get("w", 0.6), o.get("h", 0.6), 2 * o.get("r", 0.3)) * 1.4)
            labs = [t_.strip() for t_ in it["opts"]["labels"].split("|")] if isinstance(it["opts"].get("labels"), str) \
                else ["$x$", "$y$"]
            for e, lab in ((ex, labs[0] if labs else "$x$"), (ey, labs[1] if len(labs) > 1 else "$y$")):
                a_, b_ = (c[0] - e[0] * L, c[1] - e[1] * L), (c[0] + e[0] * L, c[1] + e[1] * L)
                layer["fill"].append(rf"\draw[draw=black!55, line width=0.6pt, dash pattern=on 3pt off 2pt, "
                                     rf"-{{Stealth[length=5pt, width=4pt]}}] {xy(a_)} -- {xy(b_)};")
                obstacles.append((P(a_), P(b_)))
                layer["label"].append(rf"\node[font=\small, text=black!70, anchor={_num(math.degrees(math.atan2(e[1], e[0])) + 180)}, "
                                      f"inner sep=1.5pt] at {xy(b_)} {{{inline_format(lab)}}};")
                boxes.append((*P((b_[0] + e[0] * u(5), b_[1] + e[1] * u(5))), *_est_label_pt(lab)))

    # ---- ropes, springs, pulleys, objects --------------------------------
    if not fbd:
        for pa, pb, ro in rope_segs:
            layer["rope"].append(rf"\draw[draw={ro.get('color', 'black!80')}, line width=0.9pt] {xy(pa)} -- {xy(pb)};")
            obstacles.append((P(pa), P(pb)))
        for pname, tps in wraps.items():
            pl = objs[pname]
            if len(tps) >= 2:
                c, r = pl["c"], pl["r"]
                (t1, und), (t2, _) = tps[0], tps[1]
                a1 = math.degrees(math.atan2(t1[1] - c[1], t1[0] - c[0])) % 360
                a2 = math.degrees(math.atan2(t2[1] - c[1], t2[0] - c[0])) % 360
                mid = 270.0 if und else 90.0
                lo_, hi_ = sorted((a1, a2))
                if lo_ <= mid <= hi_:
                    st, en = lo_, hi_
                else:
                    st, en = hi_, lo_ + 360
                sp = (c[0] + r * math.cos(math.radians(st)), c[1] + r * math.sin(math.radians(st)))
                layer["wrap"].append(rf"\draw[draw=black!80, line width=0.9pt] {xy(sp)} arc[start angle={_num(st)}, "
                                     f"end angle={_num(en)}, radius={_num(r)}];")
        for pa, pb, sp in spring_segs:
            L = math.dist(pa, pb)
            t = _unit(pb[0] - pa[0], pb[1] - pa[1])
            n = (-t[1], t[0])
            o_ = sp["opts"]
            amp, lead = u(4.5), 0.14
            if o_.get("compressed"):
                amp, lead = u(5.5), 0.06
            elif o_.get("stretched"):
                amp, lead = u(3.4), 0.1
            lead = min(lead * L, max(u(4), lead * L))
            coil = L - 2 * lead
            N = sp["coils"]
            pts = [pa, (pa[0] + t[0] * lead, pa[1] + t[1] * lead)]
            for j in range(N):
                for frac, sg in ((0.25, 1), (0.75, -1)):
                    d = lead + coil * (j + frac) / N
                    pts.append((pa[0] + t[0] * d + n[0] * amp * sg, pa[1] + t[1] * d + n[1] * amp * sg))
            pts += [(pb[0] - t[0] * lead, pb[1] - t[1] * lead), pb]
            layer["rope"].append(rf"\draw[draw={o_.get('color', 'black')}, line width=0.8pt, line join=round] "
                                 + " -- ".join(xy(p) for p in pts) + ";")
            obstacles.append((P(pa), P(pb)))
            if o_.get("label"):
                mid = ((pa[0] + pb[0]) / 2, (pa[1] + pb[1]) / 2)
                nn = n if n[1] > 1e-9 or (abs(n[1]) <= 1e-9 and n[0] < 0) else (-n[0], -n[1])
                place_label(o_["label"], [((mid[0] + nn[0] * amp, mid[1] + nn[1] * amp), nn),
                                          ((mid[0] - nn[0] * amp, mid[1] - nn[1] * amp), (-nn[0], -nn[1]))])
    for it in dg.draws:
        if it["kind"] != "object":
            continue
        o = objs[it["name"]]
        t = o["type"]
        o_ = o["opts"]
        col = o_.get("color", "black")
        if fbd and t in ("block", "cart", "ball", "dot"):
            layer["obj"].append(rf"\fill[black] {xy(o['c'])} circle[radius={_num(u(2.6))}];")
            if o["label"] or not o["name"].startswith("#"):
                txt = o["label"] or _dg_name_tex(o["name"])
                if not o_.get("nolabel"):
                    late_labels.append((txt, [(o["c"], (-0.7071, -0.7071)), (o["c"], (0.7071, -0.7071)),
                                              (o["c"], (-0.7071, 0.7071)), (o["c"], (0.7071, 0.7071)),
                                              (o["c"], (-1.0, 0.0)), (o["c"], (1.0, 0.0))], "black"))
            continue
        if fbd:
            continue
        fill = "wsnavy!13" if not o_.get("color") else f"{col}!15"
        if t in ("block", "cart"):
            cs = _rect_corners(o)
            layer["obj"].append(rf"\filldraw[fill={fill}, draw={col}, {stroke}] " + " -- ".join(xy(p) for p in cs) + " -- cycle;")
            obstacles += [(P(a_), P(b_)) for a_, b_ in zip(cs, cs[1:] + cs[:1])]
            if t == "cart" and not o_.get("nowheels"):
                ex, ey = _obj_frame(o)
                for sx in (-0.3, 0.3):
                    wc = (o["c"][0] + ex[0] * sx * o["w"] - ey[0] * (o["h"] / 2 + o["wr"]),
                          o["c"][1] + ex[1] * sx * o["w"] - ey[1] * (o["h"] / 2 + o["wr"]))
                    layer["obj"].append(rf"\filldraw[fill=white, draw={col}, line width=0.8pt] {xy(wc)} "
                                        f"circle[radius={_num(o['wr'])}];")
            if not o_.get("nolabel") and (o["label"] or not o["name"].startswith("#")):
                block_labels.append((o, o["label"] or _dg_name_tex(o["name"])))
        elif t == "ball":
            layer["obj"].append(rf"\filldraw[fill={fill if o_.get('color') else 'wsnavy!22'}, draw={col}, {stroke}] "
                                f"{xy(o['c'])} circle[radius={_num(o['r'])}];")
            if not o_.get("nolabel") and (o["label"] or not o["name"].startswith("#")):
                txt = o["label"] or _dg_name_tex(o["name"])
                hw, hh = _est_label_pt(txt)
                centred = any(f["obj"] == o["name"] and not (f["opts"].get("from_edge") or f["opts"].get("push")
                                                             or f["opts"].get("from_surface")) for f in dg.forces)
                if centred and o["r"] * s * 72.27 >= 2.2 * max(hw, hh):
                    block_labels.append((o, txt))  # inside, but off the arrows
                elif o["r"] * s * 72.27 > max(hw, hh) + 1.5 and not centred:
                    layer["label"].append(rf"\node[font=\small] at {xy(o['c'])} {{{inline_format(txt)}}};")
                    boxes.append((*P(o["c"]), hw, hh))
                else:  # a small ball (or one with arrows from its centre): name outside it
                    cands = [((o["c"][0] + dx * o["r"], o["c"][1] + dy * o["r"]), (dx, dy))
                             for dx, dy in ((0.7071, 0.7071), (-0.7071, 0.7071), (0.7071, -0.7071),
                                            (-0.7071, -0.7071), (1.0, 0.0), (-1.0, 0.0))]
                    late_labels.append((txt, cands, "black"))
        elif t == "dot":
            layer["obj"].append(rf"\fill[{col}] {xy(o['c'])} circle[radius={_num(u(2.4))}];")
            if not o_.get("nolabel") and (o["label"] or not o["name"].startswith("#")):
                txt = o["label"] or _dg_name_tex(o["name"])
                place_label(txt, [(o["c"], (-0.7071, 0.7071)), (o["c"], (0.7071, 0.7071)),
                                  (o["c"], (-0.7071, -0.7071))])
        elif t == "pulley":
            c, r = o["c"], o["r"]
            if o.get("mount"):
                layer["fill"].append(rf"\draw[draw=black, line width=1.4pt, line cap=round] {xy(c)} -- {xy(o['mount'])};")
            else:
                ce = next((sf for sf in surfs.values() if sf["kind"] == "ceiling" and sf["at"] > c[1]), None)
                if ce:
                    layer["fill"].append(rf"\draw[draw=black, line width=1.4pt] {xy(c)} -- {xy((c[0], ce['at']))};")
            layer["obj"].append(rf"\filldraw[fill=black!10, draw={col}, line width=0.9pt] {xy(c)} circle[radius={_num(r)}];")
            layer["obj"].append(rf"\filldraw[fill=white, draw={col}, line width=0.6pt] {xy(c)} circle[radius={_num(min(u(2.2), 0.25 * r))}];")
            if o["label"]:
                place_label(o["label"], [((c[0] + r * 0.7071, c[1] + r * 0.7071), (0.7071, 0.7071)),
                                         ((c[0] - r * 0.7071, c[1] + r * 0.7071), (-0.7071, 0.7071))])
        elif t == "bar":
            th = o["thick"] if o["thick"] else u(6)
            p0, p1, uu = o["p0"], o["p1"], o["u"]
            nn = (-uu[1], uu[0])
            cs = [(p0[0] - nn[0] * th / 2, p0[1] - nn[1] * th / 2), (p1[0] - nn[0] * th / 2, p1[1] - nn[1] * th / 2),
                  (p1[0] + nn[0] * th / 2, p1[1] + nn[1] * th / 2), (p0[0] + nn[0] * th / 2, p0[1] + nn[1] * th / 2)]
            layer["obj"].append(rf"\filldraw[fill=wsgold!35, draw={col}, line width=0.8pt] " + " -- ".join(xy(p) for p in cs) + " -- cycle;")
            obstacles += [(P(cs[0]), P(cs[1])), (P(cs[2]), P(cs[3]))]
            o["th"] = th
            if o["pivot"] is not None:
                q = (p0[0] + uu[0] * o["pivot"], p0[1] + uu[1] * o["pivot"])
                bot = q[1] - th / 2 * abs(nn[1]) - th / 2 * abs(uu[1]) * 0
                apex = (q[0], q[1] - th / 2 / max(abs(nn[1]), 0.3))
                hgt, half = u(14), u(8)
                tri = [apex, (apex[0] - half, apex[1] - hgt), (apex[0] + half, apex[1] - hgt)]
                layer["obj"].append(rf"\filldraw[fill=black!25, draw=black, line width=0.8pt, line join=round] "
                                    + " -- ".join(xy(p) for p in tri) + " -- cycle;")
                hatch((apex[0] - 1.6 * half, apex[1] - hgt), (apex[0] + 1.6 * half, apex[1] - hgt), (0.0, -1.0))
                o["pivot_pt"] = q
            if o["label"]:
                place_label(o["label"], [(((p0[0] + p1[0]) / 2 + nn[0] * th, (p0[1] + p1[1]) / 2 + nn[1] * th), nn)])
    # fluid drawn over objects in a tank (they look submerged)
    # ---- figure items at the diagram's scale -----------------------------
    if dg.fig.items or [n for n in dg.fig.shown if n not in dg.fig.hidden]:
        layer["fig"] += _figure_body(dg.fig, s, (X0, Y0, X1, Y1))

    # ---- forces ------------------------------------------------------------
    pending = []
    for f in dg.forces:
        o = objs[f["obj"]]
        o_ = f["opts"]
        col = f["color"]
        d = f["dir"]
        if d[0] == "rope":
            rp = d[1]
            pa, pb = rp["pts"]
            mine, other = (pa, pb) if rp["a"] == o["name"] else (pb, pa)
            d = _unit(other[0] - mine[0], other[1] - mine[1])
        L = f["L"]
        if o["type"] == "bar":
            th = o.get("th", u(6))
            app = f["app"]
            nn = (-o["u"][1], o["u"][0])
            side = 1 if d[0] * nn[0] + d[1] * nn[1] >= 0 else -1
            surf_off = th / 2
            if o_.get("push"):
                tip = (app[0] - nn[0] * side * surf_off, app[1] - nn[1] * side * surf_off)
                tail = (tip[0] - d[0] * L, tip[1] - d[1] * L)
            else:
                tail = (app[0] + nn[0] * side * surf_off, app[1] + nn[1] * side * surf_off)
                tip = (tail[0] + d[0] * L, tail[1] + d[1] * L)
        else:
            if fbd:
                tail = o["c"]
                if o_.get("push"):
                    tip = _obj_boundary(o, (-d[0], -d[1]), u)
                    tail = (tip[0] - d[0] * L, tip[1] - d[1] * L)
            elif o_.get("push"):
                tip = _obj_boundary(o, (-d[0], -d[1]), u)
                tail = (tip[0] - d[0] * L, tip[1] - d[1] * L)
            elif o_.get("from_surface"):
                tail = _obj_contact(o)
            elif o_.get("from_edge"):
                tail = _obj_boundary(o, d, u)
            else:
                tail = o["c"]
            if not o_.get("push"):
                tip = (tail[0] + d[0] * L, tail[1] + d[1] * L)
        width = {"thick": "1.6pt", "thin": "0.8pt"}.get(o_.get("weight"), "1.2pt")
        dash = {"dashed": ", dash pattern=on 4pt off 2.5pt", "dotted": ", dash pattern=on 0.9pt off 2.2pt"}.get(o_.get("style"), "")
        arrow(tail, tip, col, width, extra=dash)
        if f["label"]:
            nrm = (-d[1], d[0])
            q3 = (tail[0] + 0.72 * (tip[0] - tail[0]), tail[1] + 0.72 * (tip[1] - tail[1]))
            mid = ((tail[0] + tip[0]) / 2, (tail[1] + tip[1]) / 2)
            far = (tip[0] + d[0] * u(7), tip[1] + d[1] * u(7))
            if o_.get("push"):  # the arrow points at the object: label by the tail, outside it
                q1 = (tail[0] + 0.28 * (tip[0] - tail[0]), tail[1] + 0.28 * (tip[1] - tail[1]))
                cands = [(tail, (-d[0], -d[1])), (q1, nrm), (q1, (-nrm[0], -nrm[1])), (mid, nrm),
                         (mid, (-nrm[0], -nrm[1]))]
            else:
                cands = [(tip, d), (tip, nrm), (tip, (-nrm[0], -nrm[1])), (q3, nrm), (q3, (-nrm[0], -nrm[1])),
                         (mid, nrm), (mid, (-nrm[0], -nrm[1])), (far, d)]
            pending.append((f["label"], cands, col))
        if o_.get("components"):
            cm = o_["components"]
            mode_xy = isinstance(cm, str) and cm.strip().lower() in ("xy", "x y", "axes", "x/y")
            clabels = [] if not isinstance(cm, str) or mode_xy else [c_.strip() for c_ in cm.split("|")]
            sname = o.get("surf") if o.get("surf") in surfs and surfs[o["surf"]]["kind"] == "incline" else None
            if sname and not mode_xy:
                e1 = surfs[sname]["tan"]
            else:
                e1 = (1.0, 0.0)
            e2 = (-e1[1], e1[0])
            F = (d[0] * L, d[1] * L)
            comps = []
            for e in (e1, e2):
                k_ = F[0] * e[0] + F[1] * e[1]
                comps.append((e[0] * k_, e[1] * k_))
            ctips = []
            for j, cv in enumerate(comps):
                if math.hypot(*cv) < u(3):
                    ctips.append(None)
                    continue
                ct = (tail[0] + cv[0], tail[1] + cv[1])
                arrow(tail, ct, col, "0.8pt", (5, 4), ", dash pattern=on 3pt off 2pt")
                layer["force"].append(rf"\draw[draw={col}!60, line width=0.4pt, dash pattern=on 0.9pt off 1.6pt] "
                                      f"{xy(ct)} -- {xy(tip)};")
                ctips.append(ct)
                if j < len(clabels) and clabels[j]:
                    dd = _unit(*cv)
                    pending.append((clabels[j], [(ct, dd), (ct, (-dd[1], dd[0])), (ct, (dd[1], -dd[0]))], col))
            if o_.get("angle"):
                # the angle between the force and its nearer component
                best = None
                for cv in comps:
                    if math.hypot(*cv) < u(3):
                        continue
                    a_ = abs((math.degrees(math.atan2(cv[1], cv[0]) - math.atan2(d[1], d[0])) + 180) % 360 - 180)
                    if best is None or a_ < best[0]:
                        best = (a_, cv)
                if best and best[0] > 0.5:
                    a_f = math.degrees(math.atan2(d[1], d[0]))
                    a_c = math.degrees(math.atan2(best[1][1], best[1][0]))
                    st = a_f if (a_c - a_f) % 360 < 180 else a_c
                    r = min(u(17), 0.45 * L)
                    sp = (tail[0] + r * math.cos(math.radians(st)), tail[1] + r * math.sin(math.radians(st)))
                    layer["force"].append(rf"\draw[draw={col}, line width=0.6pt] {xy(sp)} arc[start angle={_num(st)}, "
                                          f"end angle={_num(st + best[0])}, radius={_num(r)}];")
                    txt = o_["angle"] if isinstance(o_["angle"], str) else _fmt_deg(best[0])
                    bis = math.radians(st + best[0] / 2)
                    hw, hh = _est_label_pt(txt)
                    need = u(max(hw, hh) + 1) / max(math.tan(math.radians(best[0] / 2)), 0.05)
                    dd = max(r + u(3), min(need, u(36)))
                    lp = (tail[0] + dd * math.cos(bis), tail[1] + dd * math.sin(bis))
                    layer["label"].append(rf"\node[font=\small, text={col}, anchor={_num(math.degrees(bis) + 180)}, "
                                          f"inner sep=1pt] at {xy(lp)} {{{inline_format(txt)}}};")
                    boxes.append((*P(lp), hw, hh))
        if o_.get("lever"):
            if o["type"] != "bar" or o.get("pivot_pt") is None:
                raise WorksheetError("[diagram] 'lever arm' needs a force on a bar with a pivot")
            Q, A = o["pivot_pt"], f["app"]
            Fp = (A[0] + d[0] * ((Q[0] - A[0]) * d[0] + (Q[1] - A[1]) * d[1]),
                  A[1] + d[1] * ((Q[0] - A[0]) * d[0] + (Q[1] - A[1]) * d[1]))
            arm = math.dist(Q, Fp)
            txt = o_["lever"] if isinstance(o_["lever"], str) else _fmt_len(arm)
            uu = o["u"]
            nn = (-uu[1], uu[0])
            if arm > 1e-9 and abs(d[0] * uu[0] + d[1] * uu[1]) < 1e-6:
                side = -1 if d[0] * nn[0] + d[1] * nn[1] > 0 else 1
                off = o.get("th", u(6)) / 2 + u(10)
                a_ = (Q[0] + nn[0] * side * off, Q[1] + nn[1] * side * off)
                b_ = (Fp[0] + nn[0] * side * off, Fp[1] + nn[1] * side * off)
                layer["force"].append(rf"\draw[draw=black, line width=0.55pt, <->, >={{Stealth[length=4.5pt, width=3.6pt]}}] "
                                      f"{xy(a_)} -- {xy(b_)};")
                for e_ in (Q, Fp):
                    layer["force"].append(rf"\draw[draw=black!55, line width=0.4pt] "
                                          f"{xy((e_[0] + nn[0] * side * (off - u(4)), e_[1] + nn[1] * side * (off - u(4))))} -- "
                                          f"{xy((e_[0] + nn[0] * side * (off + u(3)), e_[1] + nn[1] * side * (off + u(3))))};")
                mid = ((a_[0] + b_[0]) / 2, (a_[1] + b_[1]) / 2)
                pending.append((txt, [(mid, (nn[0] * side, nn[1] * side))], "black"))
            elif arm > 1e-9:
                ahead = (Fp[0] - A[0]) * d[0] + (Fp[1] - A[1]) * d[1] > 0
                far = (Fp[0] + d[0] * u(10) * (1 if ahead else -1), Fp[1] + d[1] * u(10) * (1 if ahead else -1))
                layer["force"].append(rf"\draw[draw={col}!70, line width=0.5pt, dash pattern=on 3pt off 2pt] {xy(A)} -- {xy(far)};")
                layer["force"].append(rf"\draw[draw=black, line width=0.6pt] {xy(Q)} -- {xy(Fp)};")
                obstacles += [(P(A), P(far)), (P(Q), P(Fp))]
                e1 = _unit(Q[0] - Fp[0], Q[1] - Fp[1])
                e2 = _unit(A[0] - Fp[0], A[1] - Fp[1]) if math.dist(A, Fp) > 1e-9 else (-d[0], -d[1])
                sq = u(5)
                layer["force"].append(rf"\draw[draw=black, line width=0.5pt] {xy((Fp[0] + e1[0] * sq, Fp[1] + e1[1] * sq))} -- "
                                      f"{xy((Fp[0] + (e1[0] + e2[0]) * sq, Fp[1] + (e1[1] + e2[1]) * sq))} -- "
                                      f"{xy((Fp[0] + e2[0] * sq, Fp[1] + e2[1] * sq))};")
                mid = ((Q[0] + Fp[0]) / 2, (Q[1] + Fp[1]) / 2)
                nq = (-e1[1], e1[0])
                pending.append((txt, [(mid, nq), (mid, (-nq[0], -nq[1]))], "black"))
    for o, txt in block_labels:  # inside the block, in the spot farthest from any arrow
        ex, ey = _obj_frame(o)
        cx, cy = o["c"]
        spots = [(0, 0), (-0.25, 0.22), (0.25, 0.22), (-0.25, -0.22), (0.25, -0.22)]
        hw, hh = _est_label_pt(txt)

        def clearance(pt):
            px, py = P(pt)
            best_ = 1e9
            for (q0, q1) in arrow_segs:
                for j in range(21):
                    qx = q0[0] + (q1[0] - q0[0]) * j / 20
                    qy = q0[1] + (q1[1] - q0[1]) * j / 20
                    best_ = min(best_, max(abs(qx - px) - hw, abs(qy - py) - hh))
            return best_
        ow, oh = (o["w"], o["h"]) if o["type"] in ("block", "cart") else (1.6 * o["r"], 1.6 * o["r"])
        pts = [(cx + ex[0] * a * ow + ey[0] * b * oh, cy + ex[1] * a * ow + ey[1] * b * oh)
               for a, b in spots]
        cl = [clearance(pt) for pt in pts]
        pick = 0 if cl[0] > 1.5 else max(range(len(pts)), key=lambda k: cl[k])
        layer["label"].append(rf"\node[font=\small, inner sep=0.5pt] at {xy(pts[pick])} {{{inline_format(txt)}}};")
        boxes.append((*P(pts[pick]), hw, hh))
    for text, cands, col in pending + late_labels:
        place_label(text, cands, col)

    body = (layer["back"] + layer["fill"] + layer["rope"] + layer["obj"] + layer["wrap"] + layer["water"] + layer["path"]
            + layer["fig"] + layer["force"] + layer["label"])
    if dg.title:
        body.append(rf"\node[anchor=south, font=\small\bfseries, text=wsnavy, inner sep=0pt] "
                    rf"at ([yshift=7pt]current bounding box.north) {{{inline_format(dg.title)}}};")
    return (f"\\begin{{tikzpicture}}[x={s:.4f}in, y={s:.4f}in, baseline=(current bounding box.north)]\n"
            + "\n".join(body) + "\n\\end{tikzpicture}")


# ---------------------------------------------------------------------
# 3-D solids: [solid] ... [/solid]
#
# One solid per block, built from its real dimensions in a frame with x to
# the right, y going back (depth) and z up, then drawn in a parallel
# projection: `oblique` (cabinet: depth at 40 degrees, half length),
# `isometric`, or an orthographic `azimuth, elevation`. Polyhedra get exact
# hidden-edge detection (a face is visible when its outward normal faces the
# viewer; an edge is hidden only when both of its faces are). Round solids
# use their analytic silhouette (where the surface normal is perpendicular to
# the viewing direction), so the visible and hidden halves of every rim are
# exact. `net` draws the flattened net instead.
# ---------------------------------------------------------------------

SOLID_OPEN_RE = re.compile(r"^\s*\[solid\]\s*$", re.IGNORECASE)
SOLID_CLOSE_RE = re.compile(r"^\s*\[/solid\]\s*$", re.IGNORECASE)

_SOLID_SIZE_IN = {"small": 1.6, "medium": 2.2, "large": 3.2}
_SOLID_SETTING_RE = re.compile(r"^(size|title|view|labels)\s*:\s*(.*)$", re.IGNORECASE)
_SOLID_KIND_RE = re.compile(
    r"^(rectangular\s+prism|cuboid|box|cube|prism|pyramid|cylinder|cone|sphere|hemisphere|frustum)\b\s*(.*)$",
    re.IGNORECASE)
_SOLID_SYNTAX = {
    "box": "box length 4 width 3 height 2",
    "cube": "cube side 3",
    "prism": "prism base triangle 3 4 5 height 6  |  prism base regular 6 side 2 height 5  |  "
             "prism base square 3 height 5  |  prism base rectangle 4 3 height 5",
    "pyramid": "pyramid base square 4 height 5  |  base rectangle 4 3  |  base regular 6 side 2  |  base triangle 3 4 5",
    "cylinder": "cylinder radius 2 height 5",
    "cone": "cone radius 2 height 4",
    "sphere": "sphere radius 3",
    "hemisphere": "hemisphere radius 3",
    "frustum": "frustum radius 3 top 1.5 height 4",
    "label": "label height $h$ | label radius 2 cm | label slant $\\ell$ | label edge AB 5 | label length 4 | "
             "label width 3 | label side 3 | label diameter 6 | label top 1.5",
}
_SOLID_COLORS = {"top": "wsnavy!7", "side": "wsnavy!15", "front": "wsnavy!11"}


def _vsub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _vdot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _vcross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _vnorm(a):
    L = math.sqrt(_vdot(a, a))
    return (a[0] / L, a[1] / L, a[2] / L) if L > 1e-15 else (0.0, 0.0, 0.0)


def _view_proj(view):
    """view -> (project(p3) -> (x, y), unit vector toward the viewer).
    ('oblique',) | ('ortho', az, el); az/el in degrees (pgfplots convention:
    az 0, el 0 looks at the x-z plane from the front, x to the right)."""
    if view[0] == "oblique":
        a, k = math.radians(40), 0.5
        v = _vnorm((k * math.cos(a), -1.0, k * math.sin(a)))
        return (lambda p: (p[0] + k * p[1] * math.cos(a), p[2] + k * p[1] * math.sin(a))), v
    az, el = math.radians(view[1]), math.radians(view[2])
    r = (math.cos(az), math.sin(az), 0.0)
    up = (-math.sin(az) * math.sin(el), math.cos(az) * math.sin(el), math.cos(el))
    v = (math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))
    return (lambda p: (_vdot(p, r), _vdot(p, up))), v


def _parse_view(val: str):
    low = val.strip().lower()
    if low in ("oblique", "cabinet"):
        return ("oblique",)
    if low in ("isometric", "iso"):
        return ("ortho", 45.0, math.degrees(math.asin(1 / math.sqrt(3))))
    if low in ("front", "auto"):
        return ("ortho", 0.0, 20.0) if low == "front" else None
    m = re.match(r"^\s*(-?[\d.]+)\s*[, ]\s*(-?[\d.]+)\s*$", low)
    if not m:
        raise WorksheetError("view: oblique | isometric | front | 30, 20 (azimuth, elevation in degrees)")
    el = float(m.group(2))
    if not -90 <= el <= 90:
        raise WorksheetError("view: the elevation must be between -90 and 90")
    return ("ortho", float(m.group(1)), el)


def _base_polygon(rest):
    """'base triangle 3 4 5' / 'base regular 6 side 2' / 'base square 4' / 'base rectangle 4 3'
    -> (2-D points counterclockwise, first edge along +x; rest of the line)."""
    m = re.search(rf"\bbase\s+(triangle|regular|square|rectangle|rectangular|hexagon|pentagon|octagon)\b\s*(.*)$",
                  rest, re.IGNORECASE)
    if not m:
        raise WorksheetError("give the base: base square 4 | base rectangle 4 3 | base triangle 3 4 5 | "
                             "base regular 6 side 2")
    kind, tail = m.group(1).lower(), m.group(2)
    nums = re.findall(rf"(?<![A-Za-z]){_NUMTOK}", tail)
    hm = re.search(rf"\bheight\s*[:=]?\s*({_NUMTOK})", tail)
    if hm:
        tail_wo_h = tail[:hm.start()] + tail[hm.end():]
    else:
        tail_wo_h = tail
    vals = [const_value(x) for x in re.findall(rf"(?<![A-Za-z])(-?[\d.]+(?:/[\d.]+)?|pi)", tail_wo_h)]
    if kind == "triangle":
        if len(vals) < 3:
            raise WorksheetError("base triangle a b c  (its three sides, e.g. base triangle 3 4 5)")
        pts = _solve_triangle(["A", "B", "C"], f"sides {vals[0]} {vals[1]} {vals[2]}")
    elif kind == "square":
        if not vals:
            raise WorksheetError("base square 4  (its side)")
        a = vals[0]
        pts = [(0, 0), (a, 0), (a, a), (0, a)]
    elif kind in ("rectangle", "rectangular"):
        if len(vals) < 2:
            raise WorksheetError("base rectangle 4 3  (length, then width)")
        pts = [(0, 0), (vals[0], 0), (vals[0], vals[1]), (0, vals[1])]
    else:
        n = {"hexagon": 6, "pentagon": 5, "octagon": 8}.get(kind)
        sm = re.search(rf"\bside\s*[:=]?\s*({_NUMTOK})", tail_wo_h)
        if n is None:
            nm = re.match(r"^\s*(\d+)", tail_wo_h)
            if not nm:
                raise WorksheetError("base regular 6 side 2  (number of sides, then the side length)")
            n = int(nm.group(1))
        if not 3 <= n <= 12 or not sm:
            raise WorksheetError("base regular 6 side 2  (3 to 12 sides, and the side length)")
        pts = _shape_local("regular", list("ABCDEFGHIJKL"[:n]), f"side {sm.group(1)}")
    if any(v <= 0 for v in vals[:3]):
        raise WorksheetError("base sizes must be positive")
    return [(float(x), float(y)) for x, y in pts], tail


def _solid_model(kind, rest):
    """Geometry of one solid."""
    kind = {"cuboid": "box", "rectangular prism": "box"}.get(kind, kind)
    kw = lambda *keys: _kw(rest, *keys)  # noqa: E731
    if kind in ("box", "cube"):
        if kind == "cube":
            a = kw("side", "edge", "length")
            if a is None:
                raise WorksheetError("give the side length")
            L = W = H = a
        else:
            L, W, H = kw("length", "l"), kw("width", "w"), kw("height", "h")
            if None in (L, W, H):
                raise WorksheetError("give all three: length, width and height")
        base = [(0, 0), (L, 0), (L, W), (0, W)]
        m = _prism_model(base, H)
        m.update(kind=kind, L=L, Wd=W, H=H)
        return m
    if kind == "prism":
        base, tail = _base_polygon(rest)
        h = _kw(tail, "height", "h")
        if h is None:
            raise WorksheetError("give the prism's height: ... height 6")
        m = _prism_model(base, h)
        m.update(kind="prism", H=h)
        return m
    if kind == "pyramid":
        base, tail = _base_polygon(rest)
        h = _kw(tail, "height", "h")
        if h is None:
            raise WorksheetError("give the pyramid's height: ... height 5")
        cx = sum(p[0] for p in base) / len(base)
        cy = sum(p[1] for p in base) / len(base)
        verts = [(x, y, 0.0) for x, y in base] + [(cx, cy, h)]
        n = len(base)
        faces = [list(range(n))[::-1]] + [[i, (i + 1) % n, n] for i in range(n)]
        return {"type": "poly", "kind": "pyramid", "verts": verts, "faces": faces, "n": n, "H": h,
                "base": list(range(n)), "apex": n, "bc": (cx, cy, 0.0), "base2d": base}
    r = kw("radius", "r")
    d = kw("diameter", "d")
    if r is None and d is not None:
        r = d / 2
    if r is None or r <= 0:
        raise WorksheetError("give a positive radius (or diameter)")
    if kind in ("sphere", "hemisphere"):
        return {"type": "round", "kind": kind, "r": r, "r2": r, "H": r}
    h = kw("height", "h")
    if h is None or h <= 0:
        raise WorksheetError("give a positive height")
    if kind == "frustum":
        r2 = kw("top", "top radius", "r2")
        if r2 is None or r2 < 0:
            raise WorksheetError("give the top radius: top 1.5")
        return {"type": "round", "kind": "frustum", "r": r, "r2": r2, "H": h}
    return {"type": "round", "kind": kind, "r": r, "r2": r if kind == "cylinder" else 0.0, "H": h}


def _prism_model(base, h):
    n = len(base)
    verts = [(x, y, 0.0) for x, y in base] + [(x, y, float(h)) for x, y in base]
    faces = [list(range(n))[::-1], list(range(n, 2 * n))]
    faces += [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]
    cx = sum(p[0] for p in base) / n
    cy = sum(p[1] for p in base) / n
    return {"type": "poly", "verts": verts, "faces": faces, "n": n, "base": list(range(n)),
            "top": list(range(n, 2 * n)), "bc": (cx, cy, 0.0), "base2d": base}


def _vertex_names(m):
    n = len(m["verts"])
    if n > 26:
        raise WorksheetError("too many vertices to name")
    return [chr(ord("A") + i) for i in range(n)]


def parse_solid(lines):
    sd = {"size": _SOLID_SIZE_IN["medium"], "title": None, "view": None, "labels": False,
          "model": None, "notes": [], "net": False, "src": None}
    for raw in lines:
        line = raw.strip()
        if not line:
            continue
        try:
            sm = _SOLID_SETTING_RE.match(line)
            if sm:
                key, val = sm.group(1).lower(), sm.group(2).strip()
                if key == "size":
                    low = val.lower()
                    if low in _SOLID_SIZE_IN:
                        sd["size"] = _SOLID_SIZE_IN[low]
                    else:
                        mm = re.match(r"^([\d.]+)\s*(in|cm)?$", low)
                        if not mm:
                            raise WorksheetError("size: use small, medium, large, or e.g. 3in")
                        sd["size"] = float(mm.group(1)) / (2.54 if mm.group(2) == "cm" else 1)
                elif key == "title":
                    sd["title"] = val
                elif key == "view":
                    sd["view"] = _parse_view(val)
                else:
                    sd["labels"] = _on_off(val, "labels")
                continue
            body, opts = _split_opts(_merge_brackets(line), figure=True)
            km = _SOLID_KIND_RE.match(body)
            if km:
                if sd["model"] is not None:
                    raise WorksheetError("one solid per [solid] block — put the next one in its own block "
                                         "(blocks separated by a blank line sit side by side)")
                kind = re.sub(r"\s+", " ", km.group(1).lower())
                sd["model"] = _solid_model(kind, km.group(2))
                sd["model"]["opts"] = opts
                continue
            low = body.lower().strip()
            if low == "net" or low == "show net" or low == "draw net":
                sd["net"] = True
                continue
            lm = re.match(r"^label\s+(edge\s+([A-Z])([A-Z])|height|radius|diameter|slant(?:\s+height)?|length|"
                          r"width|side|top(?:\s+radius)?|base|edge)\b\s*(.*)$", body, re.IGNORECASE)
            if lm:
                what = lm.group(1).lower()
                if what.startswith("edge") and not lm.group(2):
                    raise WorksheetError("label edge AB 5  (two vertex names; 'labels: on' shows them)")
                what = "edge" if what.startswith("edge") else what.split()[0]
                text = lm.group(4).strip().strip("\"'") or opts.get("label") or ""
                sd["notes"].append({"kind": "label", "what": what, "edge": (lm.group(2), lm.group(3)) if lm.group(2) else None,
                                    "text": text, "opts": opts})
                continue
            if re.match(r"^right\s+angle(?:\s+at\s+(?:the\s+)?(?:base|center|centre|foot))?$", low):
                sd["notes"].append({"kind": "right", "opts": opts})
                continue
            if re.match(r"^(?:dashed|show|draw)\s+(?:height|altitude|axis)$|^(?:height|altitude)\s+dashed$", low):
                sd["notes"].append({"kind": "altitude", "opts": opts})
                continue
            cm = re.match(rf"^cross[\s-]*section\s+at\s+(?:height\s*|z\s*=\s*)?({_NUMTOK})\s*$", body, re.IGNORECASE)
            if cm:
                sd["notes"].append({"kind": "section", "z": const_value(cm.group(1)), "opts": opts})
                continue
            raise WorksheetError(
                "expected a setting (view, size, title, labels) or a solid (box, cube, prism, pyramid, cylinder, "
                "cone, sphere, hemisphere, frustum), label ..., right angle at base, dashed height, "
                "cross section at height 2, or net")
        except WorksheetError as e:
            hint = ""
            km = _SOLID_KIND_RE.match(line)
            if km:
                k = {"cuboid": "box", "rectangular prism": "box"}.get(re.sub(r"\s+", " ", km.group(1).lower()),
                                                                      km.group(1).lower())
                hint = f" — syntax: {_SOLID_SYNTAX.get(k, '')}" if "syntax" not in str(e) and k in _SOLID_SYNTAX else ""
            elif line.lower().startswith("label"):
                hint = f" — syntax: {_SOLID_SYNTAX['label']}"
            raise WorksheetError(f"[solid] line '{line}': {e}{hint}") from None
    if sd["model"] is None:
        raise WorksheetError("[solid] block needs a solid: box, cube, prism, pyramid, cylinder, cone, sphere, "
                             "hemisphere or frustum")
    return sd


def _arc_pts(c, r, z, t0, t1, n=96):
    return [(c[0] + r * math.cos(t0 + (t1 - t0) * k / n), c[1] + r * math.sin(t0 + (t1 - t0) * k / n), z)
            for k in range(n + 1)]


def render_solid(lines):
    sd = parse_solid(lines)
    m = sd["model"]
    if sd["net"]:
        return _render_net(sd)
    view = sd["view"] or (("oblique",) if m["type"] == "poly" else ("ortho", 0.0, 20.0))
    proj, v = _view_proj(view)
    o_ = m.get("opts", {})
    col = o_.get("color", "black")
    fills, hidden, visible, marks, labels = [], [], [], [], []   # 3-D point lists, styled at the end
    geo = []           # every 3-D point of the drawing (for the bounding box)
    seg_vis = []       # (p, q, visible) edges for label avoidance
    names = []
    centre3 = None

    def tone(n):
        """Face fill: lighter for faces turned up, darker for faces turned sideways."""
        return "wsnavy!7" if n[2] > 0.7 else ("wsnavy!13" if n[2] > -0.2 else "wsnavy!18")

    if m["type"] == "poly":
        V = m["verts"]
        names = _vertex_names(m)
        c3 = tuple(sum(p[k] for p in V) / len(V) for k in range(3))
        centre3 = c3
        normals = []
        for f in m["faces"]:
            n = _vnorm(_vcross(_vsub(V[f[1]], V[f[0]]), _vsub(V[f[2]], V[f[0]])))
            fc = tuple(sum(V[i][k] for i in f) / len(f) for k in range(3))
            if _vdot(n, _vsub(fc, c3)) < 0:
                n = (-n[0], -n[1], -n[2])
            normals.append(n)
        vis_face = [_vdot(n, v) > 1e-9 for n in normals]
        edge_faces = {}
        for fi, f in enumerate(m["faces"]):
            for a, b in zip(f, f[1:] + f[:1]):
                edge_faces.setdefault(frozenset((a, b)), []).append(fi)
        for fi, f in enumerate(m["faces"]):
            if vis_face[fi]:
                fills.append(([V[i] for i in f], tone(normals[fi])))
        for e, fs in edge_faces.items():
            a, b = sorted(e)
            seen = any(vis_face[fi] for fi in fs)
            (visible if seen else hidden).append([V[a], V[b]])
            seg_vis.append((V[a], V[b], seen))
        geo += V
    else:
        kind, r, r2, H = m["kind"], m["r"], m["r2"], m["H"]
        c0 = (0.0, 0.0, 0.0)
        centre3 = (0.0, 0.0, H / 2 if kind not in ("sphere",) else 0.0)
        if kind in ("cylinder", "cone", "frustum"):
            # outward normal of the side at angle t: (H cos t, H sin t, r - r2)
            def side_vis(t):
                return _vdot((H * math.cos(t), H * math.sin(t), r - r2), v) > 1e-12
            ts = [2 * math.pi * k / 240 for k in range(241)]
            # silhouette angles: H (vx cos t + vy sin t) + (r - r2) vz = 0
            A_, B_ = H * v[0], H * v[1]
            C_ = (r - r2) * v[2]
            R_ = math.hypot(A_, B_)
            sil = []
            if R_ > 1e-12 and abs(C_) <= R_:
                phi = math.atan2(B_, A_)
                dlt = math.acos(-C_ / R_)
                sil = [phi + dlt, phi - dlt]
            bottom_up = v[2] < 0   # looking from below: the bottom disc faces the viewer
            top_vis = v[2] > 0
            # rims: visible where the side or the disc on that rim faces the viewer
            for z, rr, disc_vis in ((0.0, r, bottom_up), (H, r2, top_vis)):
                if rr <= 1e-12:
                    continue
                for k in range(240):
                    t0, t1 = ts[k], ts[k + 1]
                    seen = disc_vis or side_vis((t0 + t1) / 2)
                    seg = [(rr * math.cos(t0), rr * math.sin(t0), z), (rr * math.cos(t1), rr * math.sin(t1), z)]
                    (visible if seen else hidden).append(seg)
                    seg_vis.append((seg[0], seg[1], seen))
            for t in sil:
                p, q = (r * math.cos(t), r * math.sin(t), 0.0), (r2 * math.cos(t), r2 * math.sin(t), H)
                visible.append([p, q])
                seg_vis.append((p, q, True))
            # fills: the front of the side, then the visible disc
            if sil:
                a0, a1 = sorted(sil)
                mid = (a0 + a1) / 2
                if not side_vis(mid):
                    a0, a1 = a1, a0 + 2 * math.pi
                front_b = _arc_pts(c0, r, 0.0, a0, a1)
                front_t = _arc_pts(c0, r2, H, a0, a1) if r2 > 1e-12 else [(0.0, 0.0, H)]
                fills.append((front_b + front_t[::-1], "wsnavy!13"))
            elif any(side_vis(t) for t in ts[:-1]):
                fills.append((_arc_pts(c0, r, 0.0, 0, 2 * math.pi), "wsnavy!13"))
            if top_vis and r2 > 1e-12:
                fills.append((_arc_pts(c0, r2, H, 0, 2 * math.pi), "wsnavy!6"))
            if bottom_up:
                fills.append((_arc_pts(c0, r, 0.0, 0, 2 * math.pi), "wsnavy!6"))
            geo += _arc_pts(c0, r, 0.0, 0, 2 * math.pi, 48) + (
                _arc_pts(c0, r2, H, 0, 2 * math.pi, 48) if r2 > 1e-12 else [(0.0, 0.0, H)])
        else:  # sphere / hemisphere
            # silhouette: the great circle perpendicular to v
            e1 = _vnorm(_vcross(v, (0.0, 0.0, 1.0))) if abs(v[2]) < 0.999 else (1.0, 0.0, 0.0)
            e2 = _vcross(v, e1)
            sil = [(r * (math.cos(t) * e1[0] + math.sin(t) * e2[0]),
                    r * (math.cos(t) * e1[1] + math.sin(t) * e2[1]),
                    r * (math.cos(t) * e1[2] + math.sin(t) * e2[2])) for t in
                   [2 * math.pi * k / 240 for k in range(241)]]
            if kind == "sphere":
                fills.append((sil, "ball"))
                for a_, b_ in zip(sil, sil[1:]):
                    visible.append([a_, b_])
                    seg_vis.append((a_, b_, True))
                geo += sil
            else:
                dome = [p for p in sil if p[2] >= -1e-12]
                # order the dome outline: keep the silhouette arc above the base
                arc = []
                for a_, b_ in zip(sil, sil[1:]):
                    if a_[2] >= -1e-12 and b_[2] >= -1e-12:
                        visible.append([a_, b_])
                        seg_vis.append((a_, b_, True))
                start = next((k for k in range(240) if sil[k][2] < 0 <= sil[k + 1][2]), 0)
                arc = [sil[(start + k) % 240] for k in range(241) if sil[(start + k) % 240][2] >= -1e-9]
                for k in range(240):
                    t0, t1 = 2 * math.pi * k / 240, 2 * math.pi * (k + 1) / 240
                    p, q = (r * math.cos(t0), r * math.sin(t0), 0.0), (r * math.cos(t1), r * math.sin(t1), 0.0)
                    seen = v[2] < 0 or _vdot((math.cos((t0 + t1) / 2), math.sin((t0 + t1) / 2), 0.0), v) > 0
                    (visible if seen else hidden).append([p, q])
                    seg_vis.append((p, q, seen))
                tf = math.atan2(v[1], v[0]) if math.hypot(v[0], v[1]) > 1e-9 else -math.pi / 2
                front = _arc_pts((0.0, 0.0), r, 0.0, tf - math.pi / 2, tf + math.pi / 2, 120)
                if arc and math.dist(arc[-1], front[0]) > math.dist(arc[-1], front[-1]):
                    front = front[::-1]
                fills.append((arc + front, "ball"))
                geo += dome + [(r * math.cos(2 * math.pi * k / 48), r * math.sin(2 * math.pi * k / 48), 0.0)
                               for k in range(48)]
            if kind == "sphere":
                # dashed equator: front half solid, back half dashed
                for k in range(240):
                    t0, t1 = 2 * math.pi * k / 240, 2 * math.pi * (k + 1) / 240
                    p, q = (r * math.cos(t0), r * math.sin(t0), 0.0), (r * math.cos(t1), r * math.sin(t1), 0.0)
                    seen = _vdot((math.cos((t0 + t1) / 2), math.sin((t0 + t1) / 2), 0.0), v) > 0
                    (marks if seen else hidden).append([p, q])
                    seg_vis.append((p, q, seen))

    # ---- annotations (3-D geometry; label text placed in paper space) ----
    ann_lines = []     # (points, style) style: solid | dashed
    ann_labels = []    # (3-D anchor point, text, 3-D direction hint or None)
    rights = []
    kind = m["kind"]
    H = m["H"]

    def apex_and_centre():
        if m["type"] == "poly":
            if kind == "pyramid":
                return m["verts"][m["apex"]], m["bc"]
            return (m["bc"][0], m["bc"][1], H), m["bc"]
        if kind in ("sphere", "hemisphere"):
            return (0.0, 0.0, m["r"]), (0.0, 0.0, 0.0)
        return (0.0, 0.0, H), (0.0, 0.0, 0.0)

    def front_angle():
        """Angle of a rim point facing the viewer, turned 40 degrees toward the right of the page."""
        tf = math.atan2(v[1], v[0]) if math.hypot(v[0], v[1]) > 1e-9 else -math.pi / 2
        return max((tf + math.radians(40), tf - math.radians(40)),
                   key=lambda t: proj((math.cos(t), math.sin(t), 0.0))[0])

    def rightmost_visible_edge(cands):
        best = None
        for p, q in cands:
            x = (proj(p)[0] + proj(q)[0]) / 2
            if best is None or x > best[0]:
                best = (x, p, q)
        return best[1], best[2]

    def label_seg(p, q, text):
        ann_labels.append(((tuple((p[k] + q[k]) / 2 for k in range(3))), text, (p, q)))

    drawn_alt = drawn_rad = False
    for nt in sd["notes"]:
        k = nt["kind"]
        if k == "altitude" or (k == "label" and nt["what"] == "height" and (kind in ("cone", "pyramid", "frustum"))) \
                or (k == "right" and kind in ("cone", "pyramid", "frustum", "cylinder", "hemisphere")):
            if not drawn_alt:
                if kind in ("box", "cube", "prism") and k == "altitude":
                    raise WorksheetError("[solid] dashed height: a prism's height is already an edge — "
                                         "use 'label height $h$'")
                if kind == "sphere" and k == "altitude":
                    raise WorksheetError("[solid] dashed height: a sphere has no height — use 'label radius'")
                ap, bc = apex_and_centre()
                if m["type"] == "round" and kind not in ("sphere",):
                    ap = (0.0, 0.0, H if kind != "hemisphere" else m["r"])
                ann_lines.append(([bc, ap], "dashed"))
                marks.append([bc, bc])  # keeps the centre in the picture
                ann_labels.append((bc, "__dot__", None))
                drawn_alt = True
    for nt in sd["notes"]:
        k = nt["kind"]
        if k == "label":
            what, text = nt["what"], nt["text"]
            if what == "edge":
                a, b = nt["edge"]
                if m["type"] != "poly":
                    raise WorksheetError("[solid] label edge: only polyhedra have named edges")
                if a not in names or b not in names:
                    raise WorksheetError(f"[solid] label edge {a}{b}: vertices are {', '.join(names)} "
                                         "('labels: on' shows them)")
                ia, ib = names.index(a), names.index(b)
                if not any(frozenset((ia, ib)) == frozenset((f[j], f[(j + 1) % len(f)]))
                           for f in m["faces"] for j in range(len(f))):
                    raise WorksheetError(f"[solid] label edge {a}{b}: {a}{b} isn't an edge of this solid")
                p, q = m["verts"][ia], m["verts"][ib]
                label_seg(p, q, text or _fmt_len(math.dist(p, q)))
            elif what == "height":
                if kind in ("cone", "pyramid", "frustum"):
                    ap, bc = apex_and_centre()
                    if m["type"] == "round":
                        ap = (0.0, 0.0, H)
                    label_seg(bc, ap, text or _fmt_len(H))
                elif kind in ("box", "cube", "prism"):
                    n = m["n"]
                    cands = [(m["verts"][i], m["verts"][n + i]) for i in range(n)
                             if any(s_[2] and {s_[0], s_[1]} == {m["verts"][i], m["verts"][n + i]} for s_ in seg_vis)]
                    p, q = rightmost_visible_edge(cands or [(m["verts"][0], m["verts"][n])])
                    label_seg(p, q, text or _fmt_len(H))
                elif kind == "cylinder":
                    cands = [(p, q) for p, q, s_ in seg_vis if s_ and abs(p[2] - q[2]) > 1e-9]
                    p, q = rightmost_visible_edge(cands) if cands else ((m["r"], 0, 0), (m["r"], 0, H))
                    label_seg(p, q, text or _fmt_len(H))
                else:
                    raise WorksheetError(f"[solid] label height: a {kind} has no height — use 'label radius'")
            elif what in ("radius", "diameter", "top"):
                if m["type"] == "poly":
                    raise WorksheetError(f"[solid] label {what}: use label edge / height / length / width / side "
                                         "for a polyhedron")
                rr = m["r2"] if what == "top" else m["r"]
                if what == "top" and kind != "frustum":
                    raise WorksheetError("[solid] label top: only a frustum has a top radius")
                z = H if (what == "top" or kind == "cylinder") else 0.0
                t = front_angle()
                c = (0.0, 0.0, z)
                p = (rr * math.cos(t), rr * math.sin(t), z)
                on_hidden = (z == 0.0 and v[2] > 0 and kind in ("cone", "frustum", "hemisphere"))
                if what == "diameter":
                    q = (-p[0], -p[1], z)
                    ann_lines.append(([q, p], "dashed" if on_hidden else "solid"))
                    label_seg(q, p, text or _fmt_len(2 * rr))
                else:
                    ann_lines.append(([c, p], "dashed" if on_hidden else "solid"))
                    ann_labels.append((c, "__dot__", None))
                    label_seg(c, p, text or _fmt_len(rr))
                drawn_rad = True
            elif what == "slant":
                if kind in ("cone", "frustum"):
                    cands = [(p, q) for p, q, s_ in seg_vis if s_ and abs(p[2] - q[2]) > 1e-9]
                    if not cands:
                        raise WorksheetError("[solid] label slant: no slant edge is visible in this view")
                    p, q = rightmost_visible_edge(cands)
                    label_seg(p, q, text or _fmt_len(math.dist(p, q)))
                elif kind == "pyramid":
                    V = m["verts"]
                    n = m["n"]
                    ap = V[m["apex"]]
                    best = None
                    for i in range(n):
                        a_, b_ = V[i], V[(i + 1) % n]
                        mid = tuple((a_[j] + b_[j]) / 2 for j in range(3))
                        fn = _vcross(_vsub(b_, a_), _vsub(ap, a_))
                        score = _vdot(_vnorm(fn), v) if _vdot(fn, _vsub(mid, m["bc"])) >= 0 else -_vdot(_vnorm(fn), v)
                        if best is None or score > best[0]:
                            best = (score, mid)
                    ann_lines.append(([best[1], ap], "solid" if best[0] > 0 else "dashed"))
                    label_seg(best[1], ap, text or _fmt_len(math.dist(best[1], ap)))
                    sd["_slant_foot"] = best[1]
                else:
                    raise WorksheetError("[solid] label slant: only cones, frustums and pyramids have a slant height")
            elif what in ("length", "width", "side", "base"):
                if m["type"] != "poly":
                    raise WorksheetError(f"[solid] label {what}: use label radius / height for a round solid")
                V = m["verts"]
                idx = {"length": (0, 1), "side": (0, 1), "base": (0, 1), "width": (1, 2)}[what]
                p, q = V[idx[0]], V[idx[1]]
                label_seg(p, q, text or _fmt_len(math.dist(p, q)))
        elif k == "right":
            if kind in ("box", "cube", "prism"):
                raise WorksheetError("[solid] right angle at base: for cones, cylinders, pyramids and frustums")
            ap, bc = apex_and_centre()
            if m["type"] == "round":
                if not drawn_rad:
                    t = front_angle()
                    z = H if kind == "cylinder" else 0.0
                    p = (m["r"] * math.cos(t), m["r"] * math.sin(t), z)
                    ann_lines.append(([(0.0, 0.0, z), p], "dashed" if (z == 0.0 and v[2] > 0) else "solid"))
                    drawn_rad = True
                t = front_angle()
                z = H if kind == "cylinder" else 0.0
                e1 = (math.cos(t), math.sin(t), 0.0)
                e2 = (0.0, 0.0, -1.0 if kind == "cylinder" else 1.0)
                rights.append(((0.0, 0.0, z), e1, e2))
            else:
                foot = sd.get("_slant_foot")
                if foot is None:
                    V = m["verts"]
                    foot = tuple((V[0][j] + V[1][j]) / 2 for j in range(3))
                    ann_lines.append(([bc, foot], "dashed"))
                else:
                    ann_lines.append(([bc, foot], "dashed"))
                rights.append((bc, _vnorm(_vsub(foot, bc)), (0.0, 0.0, 1.0)))
        elif k == "section":
            z = nt["z"]
            lo, hi = (-m["r"], m["r"]) if kind == "sphere" else (0.0, H)
            if not lo < z < hi:
                raise WorksheetError(f"[solid] cross section at height {_num(z)}: use a height between "
                                     f"{_num(lo)} and {_num(hi)}")
            if m["type"] == "poly":
                base = m["base2d"]
                if kind == "pyramid":
                    ax, ay = m["bc"][0], m["bc"][1]
                    f_ = 1 - z / H
                    ring = [(ax + (x - ax) * f_, ay + (y - ay) * f_, z) for x, y in base]
                else:
                    ring = [(x, y, z) for x, y in base]
            else:
                if kind in ("sphere", "hemisphere"):
                    rr = math.sqrt(max(m["r"] ** 2 - z * z, 0.0))
                else:
                    rr = m["r"] + (m["r2"] - m["r"]) * z / H
                ring = _arc_pts((0.0, 0.0), rr, z, 0, 2 * math.pi, 120)
            fills.append((ring, "wsgold!30"))
            ann_lines.append((ring + [ring[0]], "section"))
            if nt["opts"].get("label"):
                ann_labels.append((ring[len(ring) // 8], nt["opts"]["label"], None))

    # ---- 2-D layout: scale to size ----------------------------------------
    pts2 = [proj(p) for p in geo] + [proj(p) for pl, _ in ann_lines for p in pl]
    xs, ys = [p[0] for p in pts2], [p[1] for p in pts2]
    X0, X1, Y0, Y1 = min(xs), max(xs), min(ys), max(ys)
    s = sd["size"] / max(X1 - X0, Y1 - Y0, 1e-9)
    cx2, cy2 = (X0 + X1) / 2, (Y0 + Y1) / 2

    def xy3(p):
        q = proj(p)
        return f"({_num(q[0])},{_num(q[1])})"

    def u(pt):
        return pt * _PT_IN / s

    out = []
    for poly, color in fills:
        path = " -- ".join(xy3(p) for p in poly) + " -- cycle"
        if color == "ball":
            out.append(rf"\shade[inner color=white, outer color=wsnavy!30] {path};")
        else:
            out.append(rf"\fill[{color}] {path};")
    def runs(segs):
        return " ".join(" -- ".join(xy3(p) for p in run) for run in _merge_runs(segs)
                        if math.dist(proj(run[0]), proj(run[-1])) > 1e-12 or len(run) > 2)
    if hidden:
        out.append(rf"\draw[draw={col}!75, line width=0.6pt, dash pattern=on 3pt off 2pt] " + runs(hidden) + ";")
    for pl, style in ann_lines:
        st = {"dashed": "draw=black, line width=0.6pt, dash pattern=on 3pt off 2pt",
              "solid": "draw=black, line width=0.7pt",
              "section": "draw=wsgold!80!black, line width=0.8pt, dash pattern=on 3.5pt off 2pt"}[style]
        out.append(rf"\draw[{st}] " + " -- ".join(xy3(p) for p in pl) + ";")
    marks = [mk for mk in marks if mk[0] != mk[1]]
    if marks:
        out.append(rf"\draw[draw={col}, line width=0.7pt] " + runs(marks) + ";")
    out.append(rf"\draw[draw={col}, line width=1pt, line join=round, line cap=round] " + runs(visible) + ";")
    for c, e1, e2 in rights:
        q = u(6.5)
        out.append(rf"\draw[draw=black, line width=0.55pt] "
                   f"{xy3(tuple(c[j] + e1[j] * q for j in range(3)))} -- "
                   f"{xy3(tuple(c[j] + (e1[j] + e2[j]) * q for j in range(3)))} -- "
                   f"{xy3(tuple(c[j] + e2[j] * q for j in range(3)))};")
    # labels: dimension text beside its segment, pushed away from the solid's centre
    cc = proj(centre3) if centre3 else (cx2, cy2)
    for anchor, text, seg in ann_labels:
        if text == "__dot__":
            out.append(rf"\fill {xy3(anchor)} circle[radius={_num(u(1.6))}];")
            continue
        a2 = proj(anchor)
        if seg:
            p2, q2 = proj(seg[0]), proj(seg[1])
            dx, dy = q2[0] - p2[0], q2[1] - p2[1]
            L = math.hypot(dx, dy) or 1.0
            nx, ny = -dy / L, dx / L
            if (a2[0] - cc[0]) * nx + (a2[1] - cc[1]) * ny < 0:
                nx, ny = -nx, -ny
            if seg and abs(seg[0][2] - seg[1][2]) > 1e-9 and m["type"] == "round" and kind != "cylinder" \
                    and abs(seg[0][0]) + abs(seg[0][1]) < 1e-9 and abs(seg[1][0]) + abs(seg[1][1]) < 1e-9:
                nx, ny = (1.0, 0.0)  # the altitude of a cone: label to its right
            if kind == "pyramid" and seg and abs(seg[0][2] - seg[1][2]) > 1e-9 and \
                    math.dist(seg[0][:2], m["bc"][:2]) < 1e-9 and math.dist(seg[1][:2], m["bc"][:2]) < 1e-9:
                nx, ny = (1.0, 0.0)
        else:
            nx, ny = _unit(a2[0] - cc[0], a2[1] - cc[1]) if math.dist(a2, cc) > 1e-9 else (1.0, 0.0)
        hw, hh = _est_label_pt(text)
        ext = abs(nx) * hw + abs(ny) * hh + 3
        out.append(rf"\node[font=\small, inner sep=0.8pt, {_LBL_BG}] at "
                   f"({_num(a2[0] + nx * u(ext))},{_num(a2[1] + ny * u(ext))}) {{{inline_format(text)}}};")
    if sd["labels"]:
        if m["type"] != "poly":
            raise WorksheetError("[solid] labels: on — only polyhedra have named vertices")
        V = m["verts"]
        for i, (nm, p) in enumerate(zip(names, V)):
            q = proj(p)
            # the middle of the widest empty wedge between the edges drawn at this vertex
            dirs = sorted({round(math.degrees(math.atan2(proj(V[j])[1] - q[1], proj(V[j])[0] - q[0])) % 360, 4)
                           for f in m["faces"] for a_, b_ in zip(f, f[1:] + f[:1]) if i in (a_, b_)
                           for j in (a_, b_) if j != i})
            if dirs:
                gaps = [((dirs[(k + 1) % len(dirs)] - dirs[k]) % 360 or 360, dirs[k]) for k in range(len(dirs))]
                gap, a0 = max(gaps)
                best = math.radians(a0 + gap / 2)
            else:
                best = math.atan2(q[1] - cc[1], q[0] - cc[0])
            d = (math.cos(best), math.sin(best))
            out.append(rf"\node[font=\small, anchor={_num(math.degrees(best) + 180)}, "
                       f"inner sep=1.5pt] at ({_num(q[0] + d[0] * u(2))},{_num(q[1] + d[1] * u(2))}) {{${nm}$}};")
    if sd["title"]:
        out.append(rf"\node[anchor=south, font=\small\bfseries, text=wsnavy, inner sep=0pt] "
                   rf"at ([yshift=7pt]current bounding box.north) {{{inline_format(sd['title'])}}};")
    return (f"\\begin{{tikzpicture}}[x={s:.4f}in, y={s:.4f}in, baseline=(current bounding box.north)]\n"
            + "\n".join(out) + "\n\\end{tikzpicture}")


def _merge_runs(segs):
    """Chain consecutive segments that share an endpoint into polylines (so a dash
    pattern runs along a whole rim instead of restarting on every tiny piece)."""
    runs = []
    for a, b in segs:
        if runs and max(abs(runs[-1][-1][k] - a[k]) for k in range(len(a))) < 1e-9:
            runs[-1].append(b)
        else:
            runs.append([a, b])
    return runs


def _render_net(sd):
    """The flattened net of a box / cube / prism / pyramid / cylinder / cone."""
    m = sd["model"]
    kind = m["kind"]
    faces = []      # 2-D polygons
    circles = []    # (centre, r)
    sectors = []    # (centre, R, a0, a1)
    dims = []       # (p, q, text)
    want = {nt["what"]: nt["text"] for nt in sd["notes"] if nt["kind"] == "label"}
    if kind in ("box", "cube"):
        L, W, H = m["L"], m["Wd"], m["H"]
        x = 0.0
        for w in (W, L, W, L):
            faces.append([(x, 0), (x + w, 0), (x + w, H), (x, H)])
            x += w
        faces.append([(W, H), (W + L, H), (W + L, H + W), (W, H + W)])
        faces.append([(W, 0), (W + L, 0), (W + L, -W), (W, -W)])
        lab = {"length": ((W, -W), (W + L, -W), L), "side": ((W, -W), (W + L, -W), L),
               "width": ((W + L, -W), (W + L, 0), W), "height": ((2 * W + 2 * L, 0), (2 * W + 2 * L, H), H)}
        for k, (p, q, val) in lab.items():
            if k in want:
                dims.append((p, q, want[k] or _fmt_len(val)))
    elif kind == "prism":
        base, H = m["base2d"], m["H"]
        n = len(base)
        sides = [math.dist(base[i], base[(i + 1) % n]) for i in range(n)]
        x = 0.0
        for i, sl in enumerate(sides):
            faces.append([(x, 0), (x + sl, 0), (x + sl, H), (x, H)])
            x += sl
        # bases on the first side: top reflected up, bottom down
        a, b = base[0], base[1]
        ang = math.atan2(b[1] - a[1], b[0] - a[0])
        local = [((p[0] - a[0]) * math.cos(-ang) - (p[1] - a[1]) * math.sin(-ang),
                  (p[0] - a[0]) * math.sin(-ang) + (p[1] - a[1]) * math.cos(-ang)) for p in base]
        faces.append([(px, H + py) for px, py in local])
        faces.append([(px, -py) for px, py in local])
        if "height" in want:
            dims.append(((x, 0), (x, H), want["height"] or _fmt_len(H)))
        if "edge" in want or "side" in want or "length" in want:
            dims.append(((0, 0), (sides[0], 0), (want.get("side") or want.get("length") or _fmt_len(sides[0]))))
    elif kind == "cylinder":
        r, H = m["r"], m["H"]
        C = 2 * math.pi * r
        faces.append([(0, 0), (C, 0), (C, H), (0, H)])
        circles += [((C / 2, H + r), r), ((C / 2, -r), r)]
        if "height" in want:
            dims.append(((C, 0), (C, H), want["height"] or _fmt_len(H)))
        if "radius" in want:
            dims.append(((C / 2, H + r), (C / 2 + r, H + r), want["radius"] or _fmt_len(r)))
        if "circumference" in want or "length" in want:
            dims.append(((0, 0), (C, 0), want.get("length") or f"$2\\pi r$"))
    elif kind == "cone":
        r, H = m["r"], m["H"]
        ell = math.hypot(r, H)
        sweep = 360 * r / ell
        a0, a1 = 270 - sweep / 2, 270 + sweep / 2
        sectors.append(((0.0, 0.0), ell, a0, a1))
        circles.append(((0.0, -ell - r), r))
        if "slant" in want:
            p = (ell * math.cos(math.radians(a1)), ell * math.sin(math.radians(a1)))
            dims.append(((0.0, 0.0), p, want["slant"] or _fmt_len(ell)))
        if "radius" in want:
            dims.append(((0.0, -ell - r), (r, -ell - r), want["radius"] or _fmt_len(r)))
    elif kind == "pyramid":
        V, n = m["verts"], m["n"]
        base = m["base2d"]
        faces.append(list(base))
        ap = V[m["apex"]]
        cx = sum(p[0] for p in base) / n
        cy = sum(p[1] for p in base) / n
        for i in range(n):
            a, b = base[i], base[(i + 1) % n]
            la, lb = math.dist(V[i], ap), math.dist(V[(i + 1) % n], ap)
            c_ = math.dist(a, b)
            # apex position from SSS, on the side of edge ab away from the base centre
            xx = (la * la - lb * lb + c_ * c_) / (2 * c_)
            yy = math.sqrt(max(la * la - xx * xx, 0.0))
            ex = ((b[0] - a[0]) / c_, (b[1] - a[1]) / c_)
            nx_ = (-ex[1], ex[0])
            if (cx - a[0]) * nx_[0] + (cy - a[1]) * nx_[1] > 0:
                nx_ = (-nx_[0], -nx_[1])
            apex2 = (a[0] + ex[0] * xx + nx_[0] * yy, a[1] + ex[1] * xx + nx_[1] * yy)
            faces.append([a, b, apex2])
            if i == 0 and "slant" in want:
                mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
                dims.append((mid, apex2, want["slant"] or _fmt_len(math.dist(mid, apex2))))
        if "side" in want or "length" in want or "base" in want:
            dims.append((base[0], base[1], want.get("side") or want.get("length") or want.get("base")
                         or _fmt_len(math.dist(base[0], base[1]))))
    else:
        raise WorksheetError(f"[solid] net: nets are drawn for boxes, cubes, prisms, pyramids, cylinders and "
                             f"cones, not a {kind}")
    pts = [p for f in faces for p in f] + [(c[0] + dx * r, c[1] + dy * r) for c, r in circles
                                           for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
    for c, R, a0, a1 in sectors:
        pts.append(c)
        pts += [(c[0] + R * math.cos(math.radians(a0 + (a1 - a0) * k / 24)),
                 c[1] + R * math.sin(math.radians(a0 + (a1 - a0) * k / 24))) for k in range(25)]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    s = sd["size"] / max(max(xs) - min(xs), max(ys) - min(ys), 1e-9)
    cxn, cyn = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2

    def xy(p):
        return f"({_num(p[0])},{_num(p[1])})"

    def u(pt):
        return pt * _PT_IN / s
    out = []
    for f in faces:
        out.append(rf"\filldraw[fill=wsnavy!10, draw=black, line width=0.9pt, line join=round] "
                   + " -- ".join(xy(p) for p in f) + " -- cycle;")
    for c, r in circles:
        out.append(rf"\filldraw[fill=wsnavy!10, draw=black, line width=0.9pt] {xy(c)} circle[radius={_num(r)}];")
    for c, R, a0, a1 in sectors:
        sp = (c[0] + R * math.cos(math.radians(a0)), c[1] + R * math.sin(math.radians(a0)))
        out.append(rf"\filldraw[fill=wsnavy!10, draw=black, line width=0.9pt] {xy(c)} -- {xy(sp)} "
                   f"arc[start angle={_num(a0)}, end angle={_num(a1)}, radius={_num(R)}] -- cycle;")
    def owner_centre(p, q):
        """Centre of the net face that has p-q as an edge (labels go outside that face)."""
        for f in faces:
            for a, b in zip(f, f[1:] + f[:1]):
                if {(round(a[0], 9), round(a[1], 9)), (round(b[0], 9), round(b[1], 9))} == \
                        {(round(p[0], 9), round(p[1], 9)), (round(q[0], 9), round(q[1], 9))}:
                    return sum(v[0] for v in f) / len(f), sum(v[1] for v in f) / len(f)
        return cxn, cyn
    for p, q, text in dims:
        mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
        dx, dy = q[0] - p[0], q[1] - p[1]
        L = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / L, dx / L
        ox, oy = owner_centre(p, q)
        if (mx - ox) * nx + (my - oy) * ny < 0:
            nx, ny = -nx, -ny
        if any(abs(math.dist(p, c) - r) < 1e-9 or math.dist(p, c) < 1e-9 for c, r in circles):
            out.append(rf"\draw[line width=0.6pt] {xy(p)} -- {xy(q)};")
            out.append(rf"\fill {xy(p)} circle[radius={_num(u(1.5))}];")
            nx, ny = 0.0, 1.0
        hw, hh = _est_label_pt(text)
        ext = abs(nx) * hw + abs(ny) * hh + 3
        out.append(rf"\node[font=\small, inner sep=0.8pt, {_LBL_BG}] at ({_num(mx + nx * u(ext))},"
                   f"{_num(my + ny * u(ext))}) {{{inline_format(text)}}};")
    if sd["title"]:
        out.append(rf"\node[anchor=south, font=\small\bfseries, text=wsnavy, inner sep=0pt] "
                   rf"at ([yshift=7pt]current bounding box.north) {{{inline_format(sd['title'])}}};")
    return (f"\\begin{{tikzpicture}}[x={s:.4f}in, y={s:.4f}in, baseline=(current bounding box.north)]\n"
            + "\n".join(out) + "\n\\end{tikzpicture}")


GRAPH3D_OPEN_RE = re.compile(r"^\s*\[\s*(?:graph\s*)?3d\s*\]\s*$", re.IGNORECASE)
GRAPH3D_CLOSE_RE = re.compile(r"^\s*\[/\s*(?:graph\s*)?3d\s*\]\s*$", re.IGNORECASE)


# ---------------------------------------------------------------------
# 3-D graphs: [graph3d] ... [/graph3d]
#
# Everything is computed here and drawn as plain TikZ: points are scaled
# (equal units unless the window's spans differ a lot), projected with the
# pgfplots view convention (azimuth, elevation), and every face / segment is
# depth-sorted back to front (painter's algorithm), so surfaces, planes,
# curves, axes and solids of revolution hide each other correctly enough for
# textbook pictures. Revolve / washer blocks use a "page" frame: x to the
# right, y up, z toward the reader, so the region sits in the plane of the
# page and the solid sweeps out of it (the way calculus books draw them).
# ---------------------------------------------------------------------

_G3_SIZE_IN = {"small": 2.0, "medium": 3.0, "large": 4.2}
_G3_SETTING_RE = re.compile(r"^(x|y|z|view|size|grid|box|samples|title|xlabel|ylabel|zlabel|numbers|aspect)\s*:\s*(.*)$",
                            re.IGNORECASE)
_G3_KIND_RE = re.compile(r"^(surface|plane|point|vector|line|curve|sphere|revolve|washer|cross[\s-]*sections?|"
                         r"text)\b\s*(.*)$", re.IGNORECASE)
_G3_OPTS = {"drop": "drop", "mesh": "mesh", "wireframe": "mesh", "opacity": "opacity", "samples": "samples",
            "arrows": "arrows", "arrow": "arrows", "noslice": "noslice", "radii": "radii", "hypotenuse": "hypotenuse",
            "n": "n", "solid": "solid", "noaxis": "noaxis", "nofill": "nofill", "nolabel": "nolabel"}
_G3_SYNTAX = {
    "surface": "surface z = x^2 + y^2  [samples: 25, mesh, opacity: 0.8, red]",
    "plane": "plane 2x + y - z = 4",
    "point": "point A (1, 2, 3) [drop]",
    "vector": "vector (0, 0, 0) to (2, 1, 3) [label: $\\vec v$]",
    "line": "line through (1, 0, 2) dir (1, 2, -1)",
    "curve": "curve x = cos(t), y = sin(t), z = t/4 for 0 <= t <= 4pi",
    "sphere": "sphere center (0, 0, 0) radius 2",
    "revolve": "revolve y = sqrt(x) from 0 to 4 about x-axis [slice at x = 2.5]  (about y = -1, about x = 5, "
               "about y-axis; revolve between y = x and y = x^2 from 0 to 1 about x-axis)",
    "washer": "washer between y = x and y = x^2 from 0 to 1 about x-axis",
    "cross sections": "cross sections square on region between y = sqrt(x) and y = 0 from 0 to 4 [n: 5]  "
                      "(square, semicircle, equilateral, isosceles-right, rectangle height 2)",
    "text": "text (1, 2, 3) $P$",
}


def _g3_triple(s: str):
    """'(1, 2, 3)' -> (1.0, 2.0, 3.0); returns (triple, rest)."""
    i = s.find("(")
    if i < 0:
        return None, s
    j = _match_paren(s, i)
    parts = _split_top(s[i + 1:j], ",")
    if len(parts) != 3:
        raise WorksheetError(f"expected a 3-D point like (1, 2, 3), got '{s[i:j + 1]}'")
    return tuple(const_value(p) for p in parts), (s[:i] + " " + s[j + 1:]).strip()


def _clip_poly_axis(poly, axis, lo, hi):
    """Sutherland-Hodgman: keep the part of a 3-D polygon with lo <= p[axis] <= hi."""
    for bound, keep in ((lo, lambda q: q[axis] >= lo - 1e-12), (hi, lambda q: q[axis] <= hi + 1e-12)):
        if not poly:
            return []
        out = []
        for k in range(len(poly)):
            a, b = poly[k - 1], poly[k]
            ia, ib = keep(a), keep(b)
            if ib:
                if not ia:
                    t = (bound - a[axis]) / (b[axis] - a[axis])
                    out.append(tuple(a[j] + t * (b[j] - a[j]) for j in range(3)))
                out.append(b)
            elif ia:
                t = (bound - a[axis]) / (b[axis] - a[axis])
                out.append(tuple(a[j] + t * (b[j] - a[j]) for j in range(3)))
        poly = out
    return poly


def _g3_color(t):
    """Light colormap for surfaces: blue -> teal -> gold, blended with white."""
    stops = [(0.0, (66, 110, 190)), (0.5, (64, 168, 150)), (1.0, (236, 190, 76))]
    t = min(max(t, 0.0), 1.0)
    for (t0, c0), (t1, c1) in zip(stops, stops[1:]):
        if t <= t1:
            f = (t - t0) / (t1 - t0)
            return tuple(c0[k] + f * (c1[k] - c0[k]) for k in range(3))
    return stops[-1][1]


def _rgb(c, shade=1.0, white=0.35):
    r, g, b = (min(255, max(0, int(round((v * (1 - white) + 255 * white) * shade)))) for v in c)
    return f"{{rgb,255:red,{r};green,{g};blue,{b}}}"


def parse_graph3d(lines):
    G = {"x": None, "y": None, "z": None, "view": None, "size": _G3_SIZE_IN["medium"], "grid": False,
         "box": False, "samples": 25, "title": None, "labels": {}, "numbers": True, "aspect": "auto", "items": []}
    for raw in lines:
        line = raw.strip()
        if not line:
            continue
        try:
            sm = _G3_SETTING_RE.match(line)
            if sm:
                key, val = sm.group(1).lower(), sm.group(2).strip()
                if key in ("x", "y", "z"):
                    G[key] = _parse_range(val, key)
                elif key == "view":
                    m = re.match(r"^\s*(-?[\d.]+)\s*[, ]\s*(-?[\d.]+)\s*$", val)
                    if not m or not -90 <= float(m.group(2)) <= 90:
                        raise WorksheetError("view: 30, 25  (azimuth, elevation in degrees; elevation -90 to 90)")
                    G["view"] = (float(m.group(1)), float(m.group(2)))
                elif key == "size":
                    low = val.lower()
                    if low in _G3_SIZE_IN:
                        G["size"] = _G3_SIZE_IN[low]
                    else:
                        m = re.match(r"^([\d.]+)\s*(in|cm)?$", low)
                        if not m:
                            raise WorksheetError("size: use small, medium, large, or e.g. 3.5in")
                        G["size"] = float(m.group(1)) / (2.54 if m.group(2) == "cm" else 1)
                elif key in ("grid", "box", "numbers"):
                    G[key] = _on_off(val, key)
                elif key == "samples":
                    G["samples"] = int(const_value(val))
                    if not 4 <= G["samples"] <= 60:
                        raise WorksheetError("samples: use 4 to 60")
                elif key == "aspect":
                    if val.lower() not in ("equal", "auto", "cube", "box"):
                        raise WorksheetError("aspect: equal | cube | auto")
                    G["aspect"] = val.lower()
                elif key == "title":
                    G["title"] = val
                else:
                    G["labels"][key[0]] = None if val.lower() in ("none", "off", "") else val
                continue
            body, opts = _split_opts(_merge_brackets(line), extra=_G3_OPTS)
            km = _G3_KIND_RE.match(body)
            if not km:
                raise WorksheetError("expected a setting (x, y, z, view, size, grid, box, samples) or one of: "
                                     "surface, plane, point, vector, line, curve, sphere, revolve, washer, "
                                     "cross sections, text")
            kind = re.sub(r"[\s-]+", " ", km.group(1).lower())
            kind = "cross sections" if kind.startswith("cross") else kind
            rest = km.group(2).strip()
            try:
                G["items"].append(_parse_g3_item(kind, rest, opts))
            except WorksheetError as e:
                raise WorksheetError(f"{e} — syntax: {_G3_SYNTAX[kind]}") from None
        except WorksheetError as e:
            raise WorksheetError(f"[graph3d] line '{line}': {e}") from None
    kinds = {it["kind"] for it in G["items"]}
    if kinds & {"revolve"} and kinds & {"surface", "plane", "cross sections", "sphere"}:
        raise WorksheetError("[graph3d]: a revolve / washer picture uses its own frame (x right, y up, z out of "
                             "the page) — put surfaces, planes and cross sections in a separate [graph3d] block")
    G["page"] = "revolve" in kinds
    return G


def _parse_g3_item(kind, rest, opts):
    it = {"kind": kind, "opts": opts}
    if kind == "surface":
        m = re.match(r"^(?:z\s*=\s*|f\s*\(\s*x\s*,\s*y\s*\)\s*=\s*)(.+)$", rest)
        if not m:
            raise WorksheetError("write it as z = (expression in x and y)")
        it["f"] = compile_expr(m.group(1), variables=("x", "y"))
    elif kind == "plane":
        parts = re.split(r"(?<![<>!=])=(?!=)", rest)
        if len(parts) != 2:
            raise WorksheetError("write a linear equation in x, y and z with one '=' sign")
        fl = compile_expr(parts[0], variables=("x", "y", "z"))
        fr = compile_expr(parts[1], variables=("x", "y", "z"))
        F = lambda x, y, z: fl(x, y, z) - fr(x, y, z)  # noqa: E731
        d0 = F(0, 0, 0)
        a, b, c = F(1, 0, 0) - d0, F(0, 1, 0) - d0, F(0, 0, 1) - d0
        if abs(F(0.37, -1.3, 2.1) - (a * 0.37 - b * 1.3 + c * 2.1 + d0)) > 1e-9 * (1 + abs(d0)):
            raise WorksheetError("that equation isn't linear — a plane is ax + by + cz = d")
        if abs(a) + abs(b) + abs(c) < 1e-12:
            raise WorksheetError("that equation has no x, y or z")
        it.update(abc=(a, b, c), d=-d0)
    elif kind in ("point", "text"):
        nm = re.match(r"^([A-Z][A-Za-z0-9]*'*)\s*(?=\()", rest)
        name = nm.group(1) if nm else None
        p, tail = _g3_triple(rest[nm.end():] if nm else rest)
        if p is None:
            raise WorksheetError("give coordinates: (1, 2, 3)")
        it.update(p=p, name=name, text=tail.strip().strip("\"'") if kind == "text" else None)
        if kind == "text" and not it["text"]:
            raise WorksheetError("text needs something to write: text (1, 2, 3) $P$")
    elif kind == "vector":
        p, tail = _g3_triple(rest)
        q, tail = _g3_triple(tail)
        if p is None:
            raise WorksheetError("vector (0, 0, 0) to (2, 1, 3)  (or vector (2, 1, 3) from the origin)")
        if q is None:
            p, q = (0.0, 0.0, 0.0), p
        it.update(p=p, q=q)
    elif kind == "line":
        m = re.match(r"^through\s+(.+?)\s+(?:dir|direction)\s+(.+)$", rest)
        m2 = re.match(r"^(?:through\s+)?(\(.+?\))\s*(?:and|to)\s*(\(.+\))$", rest)
        if m:
            p, _ = _g3_triple(m.group(1))
            d, _ = _g3_triple(m.group(2))
        elif m2:
            p, _ = _g3_triple(m2.group(1))
            q, _ = _g3_triple(m2.group(2))
            d = tuple(q[k] - p[k] for k in range(3))
        else:
            raise WorksheetError("line through (1, 0, 2) dir (1, 2, -1)")
        if max(abs(c) for c in d) < 1e-12:
            raise WorksheetError("the direction can't be (0, 0, 0)")
        it.update(p=p, d=d)
    elif kind == "curve":
        fm = re.split(r"\s+for\s+", rest, maxsplit=1)
        ex = {}
        for part in _split_top(fm[0], ","):
            pm = re.match(r"^\s*([xyz])\s*(?:\(\s*t\s*\))?\s*=\s*(.+)$", part)
            if not pm:
                raise WorksheetError("write all three coordinates: x = cos(t), y = sin(t), z = t/4")
            ex[pm.group(1)] = compile_expr(pm.group(2), variables=("t",))
        if set(ex) != {"x", "y", "z"}:
            raise WorksheetError("write all three coordinates: x = cos(t), y = sin(t), z = t/4")
        lo, hi = _param_domain(fm[1], "t") if len(fm) == 2 else (0.0, 2 * math.pi)
        it.update(fx=ex["x"], fy=ex["y"], fz=ex["z"], lo=lo, hi=hi)
    elif kind == "sphere":
        c, tail = _g3_triple(rest)
        R = _kw(tail, "radius", "r")
        if R is None or R <= 0:
            raise WorksheetError("sphere center (0, 0, 0) radius 2")
        it.update(c=c or (0.0, 0.0, 0.0), R=R)
    elif kind in ("revolve", "washer"):
        it["kind"] = "revolve"
        am = re.search(r"\babout\s+(?:the\s+)?(x-axis|x\s+axis|y-axis|y\s+axis|[xy]\s*=\s*\S+)\s*", rest, re.I)
        if not am:
            raise WorksheetError("say which axis: about x-axis, about y-axis, about y = -1, about x = 5")
        ax = am.group(1).lower().replace(" ", "")
        if ax in ("x-axis", "xaxis"):
            axis = ("h", 0.0)
        elif ax in ("y-axis", "yaxis"):
            axis = ("v", 0.0)
        else:
            axis = ("h" if ax.startswith("y") else "v", const_value(ax.split("=", 1)[1]))
        tail = rest[am.end():]
        rest = rest[:am.start()]
        sm = re.search(rf"\b(slice|disc|disk|washer|shell)\s+at\s+([xy])\s*=\s*({_NUMTOK})", tail, re.I)
        rest, a, b = _take_from_to(rest)
        if a is None:
            raise WorksheetError("give the interval: ... from 0 to 4")
        bm = re.match(r"^\s*between\s+(.+?)\s+and\s+(.+?)\s*$", rest, re.I)
        if bm:
            f1, f2 = compile_expr(_strip_fn(bm.group(1))), compile_expr(_strip_fn(bm.group(2)))
        elif kind == "washer":
            raise WorksheetError("washer between y = x and y = x^2 from 0 to 1 about x-axis")
        else:
            src = rest.strip()
            if not src:
                raise WorksheetError("which curve? revolve y = sqrt(x) from 0 to 4 about x-axis")
            f1, f2 = compile_expr(_strip_fn(src)), (lambda x: 0.0)
        it.update(f=f1, g=f2, a=a, b=b, axis=axis, slice=None)
        if sm:
            what, var, val = sm.group(1).lower(), sm.group(2).lower(), const_value(sm.group(3))
            if what == "shell":
                if axis[0] != "v" or var != "x":
                    raise WorksheetError("a shell (shell at x = ...) goes with a vertical axis (about y-axis / x = c)")
                it["slice"] = ("shell", val)
            else:
                want = "x" if axis[0] == "h" else "y"
                if var != want:
                    raise WorksheetError(f"slices perpendicular to this axis are at {want} = ... "
                                         f"(slice at {want} = ...)")
                it["slice"] = ("disc", val)
            if what != "shell" and axis[0] == "h" and not a <= val <= b:
                raise WorksheetError(f"slice at x = {_num(val)} is outside [{_num(a)}, {_num(b)}]")
            if what == "shell" and not a <= val <= b:
                raise WorksheetError(f"shell at x = {_num(val)} is outside [{_num(a)}, {_num(b)}]")
    elif kind == "cross sections":
        sm = re.match(r"^(squares?|semicircles?|semi-circles?|equilateral(?:\s+triangles?)?|"
                      r"isosceles[\s-]*right(?:\s+triangles?)?|rectangles?)\b\s*(.*)$", rest, re.I)
        if not sm:
            raise WorksheetError("name the shape: square, semicircle, equilateral, isosceles-right or "
                                 "rectangle height 2")
        shape = sm.group(1).lower()
        shape = ("square" if shape.startswith("square") else "semicircle" if shape.startswith("semi") else
                 "equilateral" if shape.startswith("equi") else "isosceles" if shape.startswith("iso") else "rectangle")
        tail = sm.group(2)
        hk = None
        if shape == "rectangle":
            hk, tail = _dg_take_kw(tail, "height")
            if hk is None:
                raise WorksheetError("rectangle cross sections need a height: rectangle height 2")
        tail, a, b = _take_from_to(tail)
        if a is None:
            raise WorksheetError("give the interval: ... from 0 to 4")
        rm = re.match(r"^\s*(?:on\s+)?(?:the\s+)?(?:region\s+)?between\s+(.+?)\s+and\s+(.+?)\s*$", tail, re.I)
        if not rm:
            raise WorksheetError("give the base region: on region between y = sqrt(x) and y = 0")
        n = int(const_value(opts["n"])) if isinstance(opts.get("n"), str) else 5
        if not 1 <= n <= 12:
            raise WorksheetError("n: use 1 to 12 slices")
        it.update(f=compile_expr(_strip_fn(rm.group(1))), g=compile_expr(_strip_fn(rm.group(2))), a=a, b=b,
                  shape=shape, n=n, height=hk)
    return it


def render_graph3d(lines):
    G = parse_graph3d(lines)
    items, page = G["items"], G["page"]
    samples = G["samples"]

    # ---- window -----------------------------------------------------------
    def rev_extent(it):
        ys, xs = [], []
        for k in range(81):
            xv = it["a"] + (it["b"] - it["a"]) * k / 80
            for fn in (it["f"], it["g"]):
                yv = fn(xv)
                if yv is not None:
                    xs.append(xv)
                    ys.append(yv)
        if not ys:
            raise WorksheetError("[graph3d] revolve: the curves are undefined on that interval")
        t, c = it["axis"]
        if t == "h":
            R = max(abs(yv - c) for yv in ys)
            return (min(xs), max(xs)), (c - R, c + R), (-R, R)
        R = max(abs(xv - c) for xv in xs)
        return (c - R, c + R), (min(ys + [0.0]), max(ys)), (-R, R)

    auto = {"x": [], "y": [], "z": []}
    for it in items:
        k = it["kind"]
        if k == "revolve":
            ex = rev_extent(it)
            for key, rng in zip("xyz", ex):
                auto[key] += list(rng)
        elif k in ("point", "text"):
            for key, v in zip("xyz", it["p"]):
                auto[key].append(v)
        elif k == "vector":
            for key, v1, v2 in zip("xyz", it["p"], it["q"]):
                auto[key] += [v1, v2]
        elif k == "sphere":
            for key, c in zip("xyz", it["c"]):
                auto[key] += [c - it["R"], c + it["R"]]
        elif k == "cross sections":
            for j in range(41):
                xv = it["a"] + (it["b"] - it["a"]) * j / 40
                f, g = it["f"](xv), it["g"](xv)
                if f is not None and g is not None:
                    auto["x"].append(xv)
                    auto["y"] += [f, g]
                    s_ = abs(f - g)
                    auto["z"] += [0.0, {"square": s_, "semicircle": s_ / 2, "equilateral": s_ * 0.8660254,
                                        "isosceles": s_ / 2 if it["opts"].get("hypotenuse") else s_,
                                        "rectangle": it["height"] or 0}[it["shape"]]]
    win = {}
    for key in "xyz":
        if G[key]:
            win[key] = G[key]
        elif auto[key]:
            lo, hi = min(auto[key] + [0.0]), max(auto[key] + [0.0])
            pad = 0.12 * max(hi - lo, 1e-9)
            win[key] = (lo - (pad if lo < 0 else 0.0) if lo < 0 else lo, hi + pad)
            if win[key][1] - win[key][0] < 1e-9:
                win[key] = (win[key][0] - 1, win[key][1] + 1)
        else:
            win[key] = (-3.0, 3.0)
    # surfaces with no z window: their own range
    if not G["z"] and any(it["kind"] == "surface" for it in items) and not auto["z"]:
        zs = []
        (x0, x1), (y0, y1) = win["x"], win["y"]
        for it in items:
            if it["kind"] == "surface":
                for i in range(samples + 1):
                    for j in range(samples + 1):
                        zv = it["f"](x0 + (x1 - x0) * i / samples, y0 + (y1 - y0) * j / samples)
                        if zv is not None:
                            zs.append(zv)
        if zs:
            win["z"] = (min(zs + [0.0]) if min(zs) < 0 else min(zs + [0.0]), max(zs + [0.0]))
            if win["z"][1] - win["z"][0] < 1e-9:
                win["z"] = (win["z"][0] - 1, win["z"][1] + 1)
    (x0, x1), (y0, y1), (z0, z1) = win["x"], win["y"], win["z"]
    spans = [x1 - x0, y1 - y0, z1 - z0]
    has_surface = any(it["kind"] == "surface" for it in items)
    if G["aspect"] in ("cube", "box") or (G["aspect"] == "auto" and (has_surface or max(spans) / min(spans) > 3)):
        k_ = [max(spans) / sp for sp in spans]
    else:
        k_ = [1.0, 1.0, 1.0]

    def M(p):  # data -> model (scaled)
        return (p[0] * k_[0], p[1] * k_[1], p[2] * k_[2])

    az, el = G["view"] or ((25.0, 15.0) if page else (125.0, 25.0))
    A, E = math.radians(az), math.radians(el)
    r_ = (math.cos(A), math.sin(A), 0.0)
    up_ = (-math.sin(A) * math.sin(E), math.cos(A) * math.sin(E), math.cos(E))
    vw = (math.sin(A) * math.cos(E), -math.cos(A) * math.cos(E), math.sin(E))
    if page:  # data (x, y, z) = (right, up, toward the reader) -> world (X, Y, Z) = (x, -z, y)
        def W_(p):
            return (p[0], -p[2], p[1])
        V = (vw[0], vw[2], -vw[1])
    else:
        def W_(p):
            return p
        V = vw

    def proj(p):  # data -> page units
        q = W_(M(p))
        return (_vdot(q, r_), _vdot(q, up_))

    def depth(p):
        return _vdot(M(p), (V[0], V[1], V[2]))

    prims = []   # (depth, tikz)
    over = []    # labels, drawn last
    allpts = []

    def xy(p):
        q = proj(p)
        return f"({_num(q[0])},{_num(q[1])})"

    def add_poly(poly, fill, draw=None, opacity=None, lw="0.2pt", dz=0.0):
        if len(poly) < 3:
            return
        dep = sum(depth(p) for p in poly) / len(poly) + dz
        st = [f"fill={fill}"]
        if opacity is not None:
            st.append(f"fill opacity={opacity}")
        st.append(f"draw={draw}, line width={lw}, line join=round" if draw else "draw=none")
        prims.append((dep, rf"\filldraw[{', '.join(st)}] " + " -- ".join(xy(p) for p in poly) + " -- cycle;"))
        allpts.extend(poly)

    def add_line(pts, style, dz=0.0, pieces=True, keep_pts=True):
        """A polyline, cut into short pieces so each piece sorts by its own depth."""
        if len(pts) < 2:
            return
        if keep_pts:
            allpts.extend(pts)
        if not pieces:
            prims.append((sum(depth(p) for p in pts) / len(pts) + dz,
                          rf"\draw[{style}] " + " -- ".join(xy(p) for p in pts) + ";"))
            return
        for a, b in zip(pts, pts[1:]):
            prims.append(((depth(a) + depth(b)) / 2 + dz, rf"\draw[{style}] {xy(a)} -- {xy(b)};"))

    def seg_split(a, b, n):
        return [tuple(a[j] + (b[j] - a[j]) * k / n for j in range(3)) for k in range(n + 1)]

    box3 = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    p2 = [proj(p) for p in box3]
    span2 = max(max(q[0] for q in p2) - min(q[0] for q in p2), max(q[1] for q in p2) - min(q[1] for q in p2))
    s = G["size"] / max(span2, 1e-9)  # inches per model unit (frame width ~ size)

    def u(pt):
        return pt * _PT_IN / s

    # ---- axes / box / grid -------------------------------------------------
    lab = {"x": "$x$", "y": "$y$", "z": "$z$"}
    lab.update({k: v for k, v in G["labels"].items()})
    axis_style = "draw=black!80, line width=0.6pt"

    def ticks_for(lo, hi):
        """A 1-2-5 step giving at most five intervals (3-D axes stay uncluttered)."""
        raw = (hi - lo) / 5
        k10 = 10 ** math.floor(math.log10(raw))
        st = next(m * k10 for m in (1, 2, 5, 10) if m * k10 >= raw * (1 - 1e-9))
        return st, [k * st for k in range(math.ceil(lo / st - 1e-9), math.floor(hi / st + 1e-9) + 1)]

    def tick_label(val, at, perp_dir, step, sort=True):
        txt = _tick_label(val, step, False)
        q = proj(at)
        bg = "" if sort else f", {_LBL_BG}"
        tex = (rf"\node[font=\scriptsize, inner sep=0.6pt{bg}] at "
               f"({_num(q[0] + perp_dir[0] * u(7))},{_num(q[1] + perp_dir[1] * u(7))}) {{{txt}}};")
        if sort:  # depth-sorted, so a surface in front hides it
            prims.append((depth(at) + 2e-6, tex))
        else:
            over.append(tex)

    def screen_perp(a, b, away):
        """Unit screen normal of segment a-b pointing away from screen point 'away'."""
        pa, pb = proj(a), proj(b)
        dx, dy = pb[0] - pa[0], pb[1] - pa[1]
        L = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / L, dx / L
        mx, my = (pa[0] + pb[0]) / 2, (pa[1] + pb[1]) / 2
        if (mx - away[0]) * nx + (my - away[1]) * ny < 0:
            nx, ny = -nx, -ny
        return nx, ny

    cen = proj(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    o3 = (min(max(0.0, x0), x1), min(max(0.0, y0), y1), min(max(0.0, z0), z1))
    if G["box"]:
        edges = []
        for i, j in ((0, 1), (2, 3), (4, 5), (6, 7), (0, 2), (1, 3), (4, 6), (5, 7), (0, 4), (1, 5), (2, 6), (3, 7)):
            edges.append((box3[i], box3[j]))
        for a, b in edges:
            add_line(seg_split(a, b, 12), "draw=black!45, line width=0.45pt", keep_pts=True)
        xf = x1 if V[0] > 0 else x0
        yf = y0 if V[1] < 0 else y1
        yb, xb = (y1 if yf == y0 else y0), (x1 if xf == x0 else x0)
        zb = z0 if V[2] > 0 else z1
        if G["grid"]:
            for key, (lo, hi) in (("x", (x0, x1)), ("y", (y0, y1)), ("z", (z0, z1))):
                st, tv = ticks_for(lo, hi)
                for t in tv:
                    if key == "x":
                        segs = [((t, yb, z0), (t, yb, z1)), ((t, y0, zb), (t, y1, zb))]
                    elif key == "y":
                        segs = [((xb, t, z0), (xb, t, z1)), ((x0, t, zb), (x1, t, zb))]
                    else:
                        segs = [((xb, y0, t), (xb, y1, t)), ((x0, yb, t), (x1, yb, t))]
                    for a, b in segs:
                        add_line([a, b], "draw=black!14, line width=0.35pt", dz=-1e6, pieces=False)
        tick_edges = {"x": ((x0, yf, z0), (x1, yf, z0)), "y": ((xf, y0, z0), (xf, y1, z0))}
        verts = [((xx, yy, z0), (xx, yy, z1)) for xx in (x0, x1) for yy in (y0, y1)]
        tick_edges["z"] = min(verts, key=lambda e: proj(e[0])[0])
        for key, (a, b) in tick_edges.items():
            idx = "xyz".index(key)
            st, tv = ticks_for(a[idx], b[idx])
            nrm = screen_perp(a, b, cen)
            if G["numbers"]:
                for t in tv:
                    p = list(a)
                    p[idx] = t
                    q = proj(tuple(p))
                    over.append(rf"\draw[black!70, line width=0.4pt] ({_num(q[0])},{_num(q[1])}) -- "
                                f"({_num(q[0] + nrm[0] * u(3))},{_num(q[1] + nrm[1] * u(3))});")
                    tick_label(t, tuple(p), (nrm[0] * 1.6, nrm[1] * 1.6), st, sort=False)
            if lab[key]:
                mid = tuple((a[j] + b[j]) / 2 for j in range(3))
                q = proj(mid)
                over.append(rf"\node[font=\small] at ({_num(q[0] + nrm[0] * u(24))},{_num(q[1] + nrm[1] * u(24))}) "
                            f"{{{inline_format(lab[key])}}};")
    else:
        names = ("x", "y", "z")
        for idx, key in enumerate(names):
            lo, hi = win[key]
            a, b = list(o3), list(o3)
            a[idx], b[idx] = lo, hi + 0.1 * (hi - lo)
            a, b = tuple(a), tuple(b)
            pts = seg_split(a, b, 24)
            add_line(pts[:-1], axis_style, dz=1e-6)
            prims.append(((depth(pts[-2]) + depth(pts[-1])) / 2,
                          rf"\draw[{axis_style}, -{{Stealth[length=5pt, width=4pt]}}] {xy(pts[-2])} -- {xy(pts[-1])};"))
            allpts.append(b)
            if lab[key]:
                q, qa = proj(b), proj(a)
                d = _unit(q[0] - qa[0], q[1] - qa[1]) if math.dist(q, qa) > 1e-12 else (1.0, 0.0)
                over.append(rf"\node[font=\small, anchor={_num(math.degrees(math.atan2(d[1], d[0])) + 180)}, "
                            f"inner sep=1.5pt] at {xy(b)} {{{inline_format(lab[key])}}};")
            if G["numbers"] and not (page and key == "z"):  # the page frame's depth axis carries no numbers
                st, tv = ticks_for(lo, hi)
                pa, pb = proj(a), proj(b)
                spacing = math.dist(pa, pb) / max((hi + 0.1 * (hi - lo) - lo) / st, 1e-9) * s * 72.27
                every = 1 if spacing >= 13 else (2 if spacing * 2 >= 13 else 5)
                nrm = screen_perp(a, b, cen)
                if abs(nrm[1]) > 0.2 and nrm[1] > 0:
                    nrm = (-nrm[0], -nrm[1])  # tick numbers below or beside an axis
                for kk, t in enumerate(tv):
                    if abs(t - o3[idx]) < 1e-9 or (round(t / st) % every):
                        continue
                    p = list(o3)
                    p[idx] = t
                    q = proj(tuple(p))
                    prims.append((depth(tuple(p)) + 2e-6, rf"\draw[black!80, line width=0.45pt] "
                                  f"({_num(q[0] - nrm[0] * u(2))},{_num(q[1] - nrm[1] * u(2))}) -- "
                                  f"({_num(q[0] + nrm[0] * u(2))},{_num(q[1] + nrm[1] * u(2))});"))
                    tick_label(t, tuple(p), nrm, st)
        if G["grid"]:
            zf = o3[2] if not page else None
            for key, (lo, hi) in (("x", (x0, x1)), ("y", (y0, y1))):
                st, tv = ticks_for(lo, hi)
                for t in tv:
                    if page:
                        a, b = ((t, y0, 0.0), (t, y1, 0.0)) if key == "x" else ((x0, t, 0.0), (x1, t, 0.0))
                    else:
                        a, b = ((t, y0, zf), (t, y1, zf)) if key == "x" else ((x0, t, zf), (x1, t, zf))
                    add_line([a, b], "draw=black!14, line width=0.35pt", dz=-1e6, pieces=False)

    # ---- items -------------------------------------------------------------
    cyc = iter(_COLOR_CYCLE * 20)
    for it in items:
        k, o = it["kind"], it["opts"]
        color = o.get("color")
        if k == "surface":
            n = int(const_value(o["samples"])) if isinstance(o.get("samples"), str) else samples
            f = it["f"]
            grid = [[None] * (n + 1) for _ in range(n + 1)]
            for i in range(n + 1):
                for j in range(n + 1):
                    xv, yv = x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * j / n
                    zv = f(xv, yv)
                    grid[i][j] = None if zv is None else (xv, yv, zv)
            lt = _vnorm((V[0] - 0.3, V[1] + 0.2, V[2] + 0.8))
            op = const_value(o["opacity"]) if isinstance(o.get("opacity"), str) else None
            mesh_only = bool(o.get("mesh"))
            base_rgb = None
            if color:
                base_rgb = {"wsnavy": (25, 70, 140), "wsred": (192, 57, 43), "wsgreen": (30, 132, 73),
                            "wsorange": (211, 84, 0), "wspurple": (125, 60, 152), "wsgold": (184, 137, 43),
                            "wsblue": (46, 134, 222), "wsgray": (127, 140, 141), "black": (60, 60, 60)}[color]
            for i in range(n):
                for j in range(n):
                    q = [grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]]
                    if None in q:
                        continue
                    poly = _clip_poly_axis(q, 2, z0, z1)
                    if len(poly) < 3:
                        continue
                    mq = [M(p) for p in q]
                    nn = _vnorm(_vcross(_vsub(mq[1], mq[0]), _vsub(mq[3], mq[0])))
                    if mesh_only:
                        add_poly(poly, "white", draw=color or "wsnavy", opacity=0.0, lw="0.35pt")
                        continue
                    zc = sum(p[2] for p in poly) / len(poly)
                    tz = (zc - z0) / (z1 - z0) if z1 > z0 else 0.5
                    shade = 0.78 + 0.22 * abs(_vdot(nn, lt))
                    rgb = base_rgb or _g3_color(tz)
                    add_poly(poly, _rgb(rgb, shade, 0.45 if base_rgb else 0.3), draw="black!45", opacity=op,
                             lw="0.18pt")
        elif k == "plane":
            (a, b, c), d = it["abc"], it["d"]
            pts = []
            cs = box3
            for i, j in ((0, 1), (2, 3), (4, 5), (6, 7), (0, 2), (1, 3), (4, 6), (5, 7), (0, 4), (1, 5), (2, 6), (3, 7)):
                pa, pb = cs[i], cs[j]
                fa = a * pa[0] + b * pa[1] + c * pa[2] - d
                fb = a * pb[0] + b * pb[1] + c * pb[2] - d
                if abs(fa) < 1e-12:
                    pts.append(pa)
                if fa * fb < 0:
                    t = fa / (fa - fb)
                    pts.append(tuple(pa[m_] + t * (pb[m_] - pa[m_]) for m_ in range(3)))
            uniq = []
            for p in pts:
                if all(math.dist(p, q) > 1e-9 for q in uniq):
                    uniq.append(p)
            if len(uniq) < 3:
                raise WorksheetError(f"[graph3d] plane: it doesn't pass through the window x {x0}..{x1}, "
                                     f"y {y0}..{y1}, z {z0}..{z1}")
            nrm = _vnorm((a, b, c))
            e1 = _vnorm(_vcross(nrm, (0, 0, 1) if abs(nrm[2]) < 0.9 else (1, 0, 0)))
            e2 = _vcross(nrm, e1)
            cx_ = tuple(sum(p[m_] for p in uniq) / len(uniq) for m_ in range(3))
            uniq.sort(key=lambda p: math.atan2(_vdot(_vsub(p, cx_), e2), _vdot(_vsub(p, cx_), e1)))
            col = color or next(cyc)
            add_poly(uniq, f"{col}!55", draw=col, opacity=0.35, lw="0.6pt")
            if o.get("label"):
                q = proj(uniq[0])
                over.append(rf"\node[font=\small, text={col}, anchor=south west] at ({_num(q[0])},{_num(q[1])}) "
                            f"{{{inline_format(o['label'])}}};")
        elif k == "sphere":
            c, R = it["c"], it["R"]
            col = color or "wsnavy"
            for latd in (-60, -30, 0, 30, 60):
                lat = math.radians(latd)
                ring = [(c[0] + R * math.cos(lat) * math.cos(2 * math.pi * t / 96),
                         c[1] + R * math.cos(lat) * math.sin(2 * math.pi * t / 96), c[2] + R * math.sin(lat))
                        for t in range(97)]
                _g3_wire(ring, c, col, add_line, depth, M, V)
            for lond in range(0, 180, 30):
                lon = math.radians(lond)
                ring = [(c[0] + R * math.cos(2 * math.pi * t / 96) * math.cos(lon),
                         c[1] + R * math.cos(2 * math.pi * t / 96) * math.sin(lon), c[2] + R * math.sin(2 * math.pi * t / 96))
                        for t in range(97)]
                _g3_wire(ring, c, col, add_line, depth, M, V)
            if k_[0] == k_[1] == k_[2]:
                vv = _vnorm(V)
                e1 = _vnorm(_vcross(vv, (0.0, 0.0, 1.0))) if abs(vv[2]) < 0.999 else (1.0, 0.0, 0.0)
                e2 = _vcross(vv, e1)
                sil = [tuple(c[m_] + R * (math.cos(2 * math.pi * t / 120) * e1[m_] + math.sin(2 * math.pi * t / 120) * e2[m_])
                             for m_ in range(3)) for t in range(121)]
                prims.append((depth(c) - R * 2, rf"\fill[{col}!8] " + " -- ".join(xy(p) for p in sil) + " -- cycle;"))
                add_line(sil, f"draw={col}, line width=0.9pt", dz=R * 3, pieces=False)
        elif k in ("point", "text"):
            p = it["p"]
            col = color or "black"
            q = proj(p)
            if k == "point":
                prims.append((depth(p) + 1e-3, rf"\fill[{col}] {xy(p)} circle[radius={_num(u(2))}];"))
                if o.get("drop"):
                    zf = 0.0 if z0 <= 0 <= z1 else z0
                    foot = (p[0], p[1], zf)
                    st = "draw=black!60, line width=0.5pt, dash pattern=on 2.5pt off 1.8pt"
                    add_line([p, foot], st, pieces=False)
                    if not page:
                        add_line([foot, (p[0], 0.0, zf)], st, pieces=False)
                        add_line([foot, (0.0, p[1], zf)], st, pieces=False)
                txt = o.get("label") or (_fig_name_tex(it["name"]) if it["name"] else None)
                if txt and not o.get("nolabel"):
                    over.append(rf"\node[font=\small, text={col}, anchor=south west, inner sep=1.5pt] at "
                                f"({_num(q[0])},{_num(q[1])}) {{{inline_format(txt)}}};")
            else:
                over.append(rf"\node[font=\small, text={col}] at ({_num(q[0])},{_num(q[1])}) {{{inline_format(it['text'])}}};")
            allpts.append(p)
        elif k == "vector":
            p, q = it["p"], it["q"]
            col = color or next(cyc)
            prims.append(((depth(p) + depth(q)) / 2 + 1e-3,
                          rf"\draw[draw={col}, line width=1.2pt, -{{Stealth[length=7pt, width=5.5pt]}}] {xy(p)} -- {xy(q)};"))
            allpts += [p, q]
            if o.get("label"):
                a2, b2 = proj(p), proj(q)
                d = _unit(b2[0] - a2[0], b2[1] - a2[1])
                over.append(rf"\node[font=\small, text={col}, anchor={_num(math.degrees(math.atan2(d[1], d[0])) + 180)}, "
                            f"inner sep=2pt] at ({_num(b2[0])},{_num(b2[1])}) {{{inline_format(o['label'])}}};")
        elif k == "line":
            p, d = it["p"], it["d"]
            tlo, thi = -1e18, 1e18
            for m_, (lo, hi) in enumerate(((x0, x1), (y0, y1), (z0, z1))):
                if abs(d[m_]) < 1e-12:
                    if not lo <= p[m_] <= hi:
                        tlo, thi = 1, 0
                    continue
                ta, tb = (lo - p[m_]) / d[m_], (hi - p[m_]) / d[m_]
                tlo, thi = max(tlo, min(ta, tb)), min(thi, max(ta, tb))
            if tlo >= thi:
                raise WorksheetError("[graph3d] line: it doesn't pass through the window")
            a = tuple(p[m_] + tlo * d[m_] for m_ in range(3))
            b = tuple(p[m_] + thi * d[m_] for m_ in range(3))
            col = color or next(cyc)
            st = f"draw={col}, line width=1pt" + (", dash pattern=on 4pt off 2.5pt" if o.get("style") == "dashed" else "")
            pts = seg_split(a, b, 30)
            add_line(pts, st)
            if o.get("arrows"):
                for e0, e1 in ((pts[1], pts[0]), (pts[-2], pts[-1])):
                    prims.append((depth(e1), rf"\draw[draw={col}, line width=1pt, -{{Stealth[length=6pt, width=5pt]}}] "
                                             f"{xy(e0)} -- {xy(e1)};"))
            if o.get("label"):
                q = proj(b)
                over.append(rf"\node[font=\small, text={col}, anchor=south west] at ({_num(q[0])},{_num(q[1])}) "
                            f"{{{inline_format(o['label'])}}};")
        elif k == "curve":
            col = color or next(cyc)
            n = 400
            run, runs = [], []
            for j in range(n + 1):
                tv = it["lo"] + (it["hi"] - it["lo"]) * j / n
                p = (it["fx"](tv), it["fy"](tv), it["fz"](tv))
                if None in p or not (x0 - 1e-9 <= p[0] <= x1 + 1e-9 and y0 - 1e-9 <= p[1] <= y1 + 1e-9
                                     and z0 - 1e-9 <= p[2] <= z1 + 1e-9):
                    if len(run) >= 2:
                        runs.append(run)
                    run = []
                    continue
                run.append(p)
            if len(run) >= 2:
                runs.append(run)
            if not runs:
                raise WorksheetError("[graph3d] curve: nothing of it is inside the window")
            for rn in runs:
                for j in range(0, len(rn) - 1, 4):
                    add_line(rn[j:j + 5], f"draw={col}, line width=1.1pt, line join=round", pieces=False)
            if o.get("arrows"):
                rn = max(runs, key=len)
                j = len(rn) // 2
                prims.append((depth(rn[j]) + 1e-3, rf"\draw[draw={col}, line width=1.1pt, -{{Stealth[length=7pt, width=5.5pt]}}] "
                                                   f"{xy(rn[j - 2])} -- {xy(rn[j])};"))
            if o.get("label"):
                q = proj(runs[-1][-1])
                over.append(rf"\node[font=\small, text={col}, anchor=west] at ({_num(q[0])},{_num(q[1])}) "
                            f"{{{inline_format(o['label'])}}};")
        elif k == "revolve":
            _g3_revolve(it, add_poly, add_line, prims, over, xy, proj, depth, u)
        elif k == "cross sections":
            _g3_sections(it, add_poly, add_line, over, proj)

    prims.sort(key=lambda t: t[0])
    pts2 = [proj(p) for p in allpts] or [(0.0, 0.0)]
    body = [tz for _, tz in prims] + over
    if G["title"]:
        body.append(rf"\node[anchor=south, font=\small\bfseries, text=wsnavy, inner sep=0pt] "
                    rf"at ([yshift=7pt]current bounding box.north) {{{inline_format(G['title'])}}};")
    return (f"\\begin{{tikzpicture}}[x={s:.4f}in, y={s:.4f}in, baseline=(current bounding box.north)]\n"
            + "\n".join(body) + "\n\\end{tikzpicture}")


def _g3_wire(ring, c, col, add_line, depth, M, V):
    """A circle on a sphere: front arcs solid, back arcs dotted."""
    vis_run, cur, cur_vis = [], [], None
    for a, b in zip(ring, ring[1:]):
        mid = tuple((a[k] + b[k]) / 2 - c[k] for k in range(3))
        vis = _vdot(M(mid), V) >= 0
        if cur and vis != cur_vis:
            vis_run.append((cur, cur_vis))
            cur = [a]
        if not cur:
            cur = [a]
        cur.append(b)
        cur_vis = vis
    if cur:
        vis_run.append((cur, cur_vis))
    for pts, vis in vis_run:
        st = (f"draw={col}, line width=0.55pt" if vis else f"draw={col}!45, line width=0.45pt, dash pattern=on 0.9pt off 1.8pt")
        add_line(pts, st, pieces=True)


def _g3_revolve(it, add_poly, add_line, prims, over, xy, proj, depth, u):
    """Solid of revolution (page frame: x right, y up, z toward the reader)."""
    f, g, a, b = it["f"], it["g"], it["a"], it["b"]
    t_ax, c = it["axis"]
    o = it["opts"]
    N = 40
    top, bot = [], []
    for k in range(N + 1):
        xv = a + (b - a) * k / N
        fv, gv = f(xv), g(xv)
        if fv is None or gv is None:
            raise WorksheetError(f"[graph3d] revolve: a curve is undefined at x = {_num(xv)} — shrink the interval")
        top.append((xv, max(fv, gv)))
        bot.append((xv, min(fv, gv)))
    boundary = top + [bot[-1]] + bot[::-1] + [top[0]]
    # revolve each piece of the region's boundary (top curve, right edge, bottom curve,
    # left edge) into translucent strips, one polygon per strip
    M_ = 36

    def rev(p, th):
        x, y = p
        if t_ax == "h":
            rho = y - c
            return (x, c + rho * math.cos(th), rho * math.sin(th))
        rho = x - c
        return (c + rho * math.cos(th), y, rho * math.sin(th))
    thetas = [2 * math.pi * j / M_ for j in range(M_ + 1)]
    on_axis = (lambda p: abs(p[1] - c) < 1e-12) if t_ax == "h" else (lambda p: abs(p[0] - c) < 1e-12)
    for piece in (top, [top[-1], bot[-1]], bot[::-1], [bot[0], top[0]]):
        if all(on_axis(p) for p in piece) or max(math.dist(piece[0], p) for p in piece) < 1e-12:
            continue
        for j in range(M_):
            strip = [rev(p, thetas[j]) for p in piece] + [rev(p, thetas[j + 1]) for p in piece[::-1]]
            add_poly(strip, "wsnavy!35", opacity=0.1)
    # the region in the page plane, its mirror image, and the rims at the ends
    region = [(x, y, 0.0) for x, y in boundary]
    add_poly(region, "wsnavy!40", draw="wsnavy", opacity=0.45, lw="0.9pt", dz=0.0)
    add_line([rev(p, math.pi) for p in boundary], "draw=wsnavy!70, line width=0.6pt", pieces=True)
    for p in (top[0], top[-1], bot[0], bot[-1]):
        rim = [rev(p, th) for th in thetas]
        add_line(rim, "draw=wsnavy!80, line width=0.6pt", pieces=True)
    # the axis of revolution (dash-dot), a little past the solid, with a turning arrow
    if t_ax == "h":
        e0, e1 = (a - 0.12 * (b - a), c, 0.0), (b + 0.12 * (b - a), c, 0.0)
    else:
        ys = [y for _, y in boundary]
        lo, hi = min(ys), max(ys)
        e0, e1 = (c, lo - 0.12 * (hi - lo), 0.0), (c, hi + 0.15 * (hi - lo), 0.0)
    if not o.get("noaxis"):
        prims.append((1e5, rf"\draw[draw=black, line width=0.6pt, dash pattern=on 5pt off 1.5pt on 1pt off 1.5pt] "
                           f"{xy(e0)} -- {xy(e1)};"))
        rr = 0.06 * math.dist(e0, e1)
        cen = tuple(e1[k] - (e1[k] - e0[k]) * 0.045 for k in range(3))
        if t_ax == "h":
            arc = [(cen[0], cen[1] + rr * math.cos(th), rr * math.sin(th)) for th in
                   [math.radians(30 + 300 * j / 30) for j in range(31)]]
        else:
            arc = [(cen[0] + rr * math.cos(th), cen[1], rr * math.sin(th)) for th in
                   [math.radians(30 + 300 * j / 30) for j in range(31)]]
        prims.append((1e5, rf"\draw[draw=black, line width=0.6pt, -{{Stealth[length=4.5pt, width=4pt]}}] "
                           + " -- ".join(xy(p) for p in arc) + ";"))
    # the representative slice
    sl = it["slice"]
    if not o.get("noslice"):
        if sl is None:
            sl = ("disc", a + 0.62 * (b - a)) if t_ax == "h" else ("disc", None)
        kind, val = sl
        if kind == "shell":
            x_ = val
            fv, gv = f(x_), g(x_)
            r_ = abs(x_ - c)
            ylo, yhi = min(fv, gv), max(fv, gv)
            for j in range(M_):
                th0, th1 = thetas[j], thetas[j + 1]
                quad = [(c + r_ * math.cos(th0), ylo, r_ * math.sin(th0)), (c + r_ * math.cos(th1), ylo, r_ * math.sin(th1)),
                        (c + r_ * math.cos(th1), yhi, r_ * math.sin(th1)), (c + r_ * math.cos(th0), yhi, r_ * math.sin(th0))]
                add_poly(quad, "wsgold", opacity=0.35)
            for yv in (ylo, yhi):
                add_line([(c + r_ * math.cos(th), yv, r_ * math.sin(th)) for th in thetas],
                         "draw=wsgold!70!black, line width=0.7pt", pieces=True)
        else:
            if t_ax == "h":
                x_ = val
                fv, gv = f(x_), g(x_)
                d1, d2 = abs(fv - c), abs(gv - c)
                Ro = max(d1, d2)
                Ri = 0.0 if min(fv, gv) <= c <= max(fv, gv) else min(d1, d2)

                def ring(r_):
                    return [(x_, c + r_ * math.cos(th), r_ * math.sin(th)) for th in thetas]
                anchor = (x_, c, 0.0)
            else:
                ys = [y for _, y in top + bot]
                y_ = val if val is not None else (min(ys) + max(ys)) / 2
                xs_in = [a + (b - a) * k / 400 for k in range(401)
                         if min(f(a + (b - a) * k / 400), g(a + (b - a) * k / 400)) <= y_ <=
                         max(f(a + (b - a) * k / 400), g(a + (b - a) * k / 400))]
                if not xs_in:
                    raise WorksheetError(f"[graph3d] revolve: the slice at y = {_num(y_)} misses the region")
                xl, xh = min(xs_in), max(xs_in)
                ds = [abs(xl - c), abs(xh - c)]
                Ro = max(ds)
                Ri = 0.0 if xl <= c <= xh else min(ds)

                def ring(r_):
                    return [(c + r_ * math.cos(th), y_, r_ * math.sin(th)) for th in thetas]
                anchor = (c, y_, 0.0)
            outer = ring(Ro)
            if Ri > 1e-9:
                inner = ring(Ri)
                path = " -- ".join(xy(p) for p in outer) + " -- cycle " + " -- ".join(xy(p) for p in inner[::-1]) + " -- cycle"
                prims.append((2e5, rf"\filldraw[fill=wsgold, fill opacity=0.55, draw=wsgold!60!black, line width=0.7pt, "
                                   rf"even odd rule] {path};"))
            else:
                prims.append((2e5, rf"\filldraw[fill=wsgold, fill opacity=0.55, draw=wsgold!60!black, line width=0.7pt] "
                                   + " -- ".join(xy(p) for p in outer) + " -- cycle;"))
            if o.get("radii") or isinstance(o.get("radii"), str):
                labs = [t.strip() for t in o["radii"].split("|")] if isinstance(o["radii"], str) else ["$R$", "$r$"]
                tip_o = outer[0]
                prims.append((3e5, rf"\draw[draw=black, line width=0.6pt] {xy(anchor)} -- {xy(tip_o)};"))
                qa, qo = proj(anchor), proj(tip_o)
                over.append(rf"\node[font=\small, anchor=east, inner sep=1.5pt] at "
                            f"({_num((qa[0] + qo[0]) / 2 - u(1))},{_num(qa[1] + 0.75 * (qo[1] - qa[1]))}) "
                            f"{{{inline_format(labs[0] if labs else '$R$')}}};")
                if Ri > 1e-9 and len(labs) > 1:
                    tip_i = ring(Ri)[0]
                    qi = proj(tip_i)
                    over.append(rf"\node[font=\small, anchor=west, inner sep=1.5pt] at "
                                f"({_num(qa[0] + u(1))},{_num((qa[1] + qi[1]) / 2)}) {{{inline_format(labs[1])}}};")
    if o.get("label"):
        q = proj((a + 0.35 * (b - a), (top[N // 3][1] + bot[N // 3][1]) / 2, 0.0))
        over.append(rf"\node[font=\small] at ({_num(q[0])},{_num(q[1])}) {{{inline_format(o['label'])}}};")


def _g3_sections(it, add_poly, add_line, over, proj):
    """Known cross sections standing on a region of the xy-plane (slices perpendicular to x)."""
    f, g, a, b, n, shape = it["f"], it["g"], it["a"], it["b"], it["n"], it["shape"]
    o = it["opts"]
    N = 60
    top, bot = [], []
    for k in range(N + 1):
        xv = a + (b - a) * k / N
        fv, gv = f(xv), g(xv)
        if fv is None or gv is None:
            raise WorksheetError(f"[graph3d] cross sections: a curve is undefined at x = {_num(xv)}")
        top.append((xv, max(fv, gv), 0.0))
        bot.append((xv, min(fv, gv), 0.0))
    add_poly(top + bot[::-1], "wsnavy!35", draw="wsnavy", opacity=0.5, lw="0.8pt", dz=-1e-3)

    def section(xv):
        fv, gv = f(xv), g(xv)
        lo, hi = min(fv, gv), max(fv, gv)
        s_ = hi - lo
        if shape == "square":
            return [(xv, lo, 0.0), (xv, hi, 0.0), (xv, hi, s_), (xv, lo, s_)]
        if shape == "rectangle":
            return [(xv, lo, 0.0), (xv, hi, 0.0), (xv, hi, it["height"]), (xv, lo, it["height"])]
        if shape == "semicircle":
            cc = (lo + hi) / 2
            return [(xv, cc + s_ / 2 * math.cos(math.pi * j / 24), s_ / 2 * math.sin(math.pi * j / 24)) for j in range(25)]
        if shape == "equilateral":
            return [(xv, lo, 0.0), (xv, hi, 0.0), (xv, (lo + hi) / 2, s_ * math.sqrt(3) / 2)]
        if o.get("hypotenuse"):
            return [(xv, lo, 0.0), (xv, hi, 0.0), (xv, (lo + hi) / 2, s_ / 2)]
        return [(xv, lo, 0.0), (xv, hi, 0.0), (xv, lo, s_)]
    for j in range(n):
        xv = a + (b - a) * (j + 0.5) / n
        add_poly(section(xv), "wsgold", draw="wsgold!55!black", opacity=0.55, lw="0.7pt", dz=1e-3)
    # faint outline of the solid the slices build
    env = [section(a + (b - a) * k / N) for k in range(N + 1)]
    if shape in ("square", "rectangle"):
        for idx in (2, 3):
            add_line([e[idx] for e in env], "draw=wsgold!60!black, line width=0.4pt, dash pattern=on 2pt off 1.5pt")
    elif shape == "semicircle":
        add_line([e[12] for e in env], "draw=wsgold!60!black, line width=0.4pt, dash pattern=on 2pt off 1.5pt")
    else:
        add_line([e[2] for e in env], "draw=wsgold!60!black, line width=0.4pt, dash pattern=on 2pt off 1.5pt")
    if o.get("label"):
        q = proj((a + 0.5 * (b - a), (top[N // 2][1] + bot[N // 2][1]) / 2, 0.0))
        over.append(rf"\node[font=\small] at ({_num(q[0])},{_num(q[1])}) {{{inline_format(o['label'])}}};")


# open / close tags of every picture block (a new block type registers here)
_PIC_BLOCKS = {
    "graph": (GRAPH_OPEN_RE, GRAPH_CLOSE_RE),
    "figure": (FIGURE_OPEN_RE, FIGURE_CLOSE_RE),
    "diagram": (DIAGRAM_OPEN_RE, DIAGRAM_CLOSE_RE),
    "solid": (SOLID_OPEN_RE, SOLID_CLOSE_RE),
    "graph3d": (GRAPH3D_OPEN_RE, GRAPH3D_CLOSE_RE),
}


def _pic_block(line: str):
    """(kind, close_re) if line opens a picture block ([graph], [figure], [diagram],
    [solid], [graph3d]), else None."""
    for kind, (op, cl) in _PIC_BLOCKS.items():
        if op.match(line):
            return kind, cl
    return None


def _pic_close(line: str):
    """kind if line closes a picture block, else None."""
    for kind, (_, cl) in _PIC_BLOCKS.items():
        if cl.match(line):
            return kind
    return None


def render_picture(kind: str, lines: list) -> str:
    return {"graph": render_graph, "figure": render_figure, "diagram": render_diagram,
            "solid": render_solid, "graph3d": render_graph3d}[kind](lines)


def render_graph_row(graphs: list) -> str:
    """Consecutive [graph] / [figure] / [diagram] / [solid] / [graph3d] blocks sit side
    by side, wrapping to new rows as needed. Each picture is shrunk (never enlarged)
    to the current line width, so a large graph still fits inside a narrow column or cell."""
    pics = [r"\wsfit{" + (_x3d().render_block(kind, b)
                           if kind in ("solid", "graph3d") and _x3d().claims(kind, b)
                           else r"\wsform{" + render_picture(kind, b) + "}" if kind == "graph3d"
                           else render_picture(kind, b)) + "}" for kind, b in graphs]
    return (
        "\\begin{center}\\setlength{\\lineskip}{14pt}\n"
        + "\\hspace{1em}\n".join(pics)
        + "\n\\end{center}"
    )


# ---------------------------------------------------------------------
# Tables
# ---------------------------------------------------------------------

_SEP_CELL_RE = re.compile(r"^:?-+:?$")


def _split_row(line: str) -> list:
    """Split '| a | $|x|$ | b |' into cells; pipes inside $...$ or as \\| are kept."""
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|") and not s.endswith("\\|"):
        s = s[:-1]
    cells, buf, in_math, i = [], [], False, 0
    while i < len(s):
        c = s[i]
        if c == "\\" and i + 1 < len(s) and s[i + 1] in "|$":
            buf.append(s[i : i + 2] if s[i + 1] == "$" else "|")
            i += 2
            continue
        if c == "$":
            in_math = not in_math
        if c == "|" and not in_math:
            cells.append("".join(buf).strip())
            buf = []
        else:
            buf.append(c)
        i += 1
    cells.append("".join(buf).strip())
    return cells


def _visible_len(cell: str) -> int:
    return len(re.sub(r"\\[A-Za-z]+|[{}$*\\]", "", cell))


def render_table(rows: list) -> str:
    """Render consecutive '| a | b |' lines as a boxed, centered table.

    A second row made of dashes (|---|:--:|---:|) makes the first row a
    shaded header and sets each column's alignment (left/center/right);
    without it every row is a body row and columns are centered. Empty body
    cells are widened so students have room to write in them.
    """
    grid = [_split_row(r) for r in rows]
    header, aligns = None, None
    if len(grid) >= 2 and all(_SEP_CELL_RE.match(c.replace(" ", "")) for c in grid[1] if c) \
            and any(grid[1]):
        header = grid[0]
        aligns = []
        for c in grid[1]:
            c = c.replace(" ", "")
            aligns.append("c" if (c.startswith(":") and c.endswith(":")) or not c
                          else "r" if c.endswith(":") else "l" if c.startswith(":") else "c")
        body = grid[2:]
    else:
        body = grid
    ncols = max(len(r) for r in ([header] if header else []) + body)
    aligns = (aligns or []) + ["c"] * ncols
    aligns = aligns[:ncols]
    if header:
        header += [""] * (ncols - len(header))
    body = [r + [""] * (ncols - len(r)) for r in body]

    widths = [max([_visible_len(r[i]) for r in ([header] if header else []) + body] + [3])
              for i in range(ncols)]
    wide = sum(widths) + 3 * ncols > 88
    specs = []
    for i in range(ncols):
        if wide and (widths[i] > 14 or all(w <= 14 for w in widths)):
            ragged = {"l": r"\raggedright", "r": r"\raggedleft", "c": r"\centering"}[aligns[i]]
            if aligns[i] == "c" and widths[i] > 14:
                ragged = r"\raggedright"
            specs.append(rf">{{{ragged}\arraybackslash}}X")
        else:
            specs.append(aligns[i])
    colspec = "|" + "|".join(specs) + "|"

    def cell(txt, is_header):
        if is_header:
            return rf"\textcolor{{wsnavy}}{{\textbf{{{inline_format(txt)}}}}}" if txt else ""
        return inline_format(txt) if txt else r"\rule{0pt}{15pt}\hspace{0.55in}"

    lines = [r"\hline"]
    if header:
        lines.append(r"\rowcolor{wsboxbg}" + " & ".join(cell(c, True) for c in header)
                     + r" \\ \hline")
    for r in body:
        lines.append(" & ".join(cell(c, False) for c in r) + r" \\ \hline")
    env = "tabularx" if wide else "tabular"
    width_arg = r"{\linewidth}" if wide else ""
    table = (f"\\begin{{{env}}}{width_arg}{{{colspec}}}\n" + "\n".join(lines)
             + f"\n\\end{{{env}}}")
    if not wide:  # a plain tabular can be shrunk to fit a narrow column/cell
        table = "\\wsfit{" + table + "}"
    return (
        "\\begin{center}\n\\renewcommand{\\arraystretch}{1.45}\\arrayrulecolor{wsnavy!55}%\n"
        + table
        + "\n\\end{center}"
    )



def _join_text_lines(lines: list, hard: bool = False) -> str:
    """Join source lines into one paragraph's LaTeX.

    - A line that is only $$...$$ becomes a centered display (even mid-paragraph).
    - A line ending in \\ forces a line break before the next line.
    - hard=True (list items with indented continuation lines): every source
      line starts on a new line.
    """
    pieces, pending = [], ""
    for ln in lines:
        d = is_bare_display_math(ln)
        if d is not None:
            pieces.append(f"\n\\[\n{d}\n\\]\n")
            pending = ""
            continue
        s = ln.strip()
        brk = s.endswith("\\\\")
        if brk:
            s = s[:-2].rstrip()
        if pieces:
            pieces.append(pending)
        pieces.append(inline_format(s))
        pending = "\\par\n" if hard else ("\\\\\n" if brk else " ")
    return "".join(pieces)


BOX_COLORS = {
    "navy": "wsnavy", "key": "wsnavy", "note": "wsnavy", "info": "wsnavy",
    "blue": "wsblue", "gold": "wsgold", "tip": "wsgold", "idea": "wsgold",
    "yellow": "wsgold", "red": "wsred", "warning": "wsred", "caution": "wsred",
    "watch": "wsred", "green": "wsgreen", "check": "wsgreen", "rule": "wsgreen",
    "gray": "wsgray", "grey": "wsgray", "purple": "wspurple", "orange": "wsorange",
    "outline": None, "plain": None,
}


def render_box(spec: str, inner: list) -> str:
    """[box], [box: Title], [box gold], [box red: Title] -> a callout box."""
    spec = (spec or "").strip()
    style, title = "navy", ""
    if ":" in spec:
        left, title = spec.split(":", 1)
        left = left.strip().lower()
        if left:
            if left not in BOX_COLORS:
                raise WorksheetError(
                    f"[box {spec}]: unknown style '{left}' (navy, gold, red, green, gray, "
                    "blue, purple, orange, outline)")
            style = left
    elif spec.lower() in BOX_COLORS:
        style = spec.lower()
    else:
        title = spec  # "[box Key idea]" — no colon, not a style word: it's the title
    title = title.strip()
    color = BOX_COLORS[style]
    if color is None:
        opts = ("colback=white, colframe=wsnavy!45, boxrule=0.6pt, arc=2pt")
        title_color = "wsnavy"
    else:
        opts = (f"colback={color}!7!white, colframe={color}, boxrule=0pt, leftrule=2.6pt, "
                "sharp corners")
        title_color = f"{color}!85!black"
    body = render_body(inner, inner_mode=True)
    head = (f"{{\\bfseries\\color{{{title_color}}}{inline_format(title)}}}\\par\\nopagebreak\n"
            if title else "")
    # keep: off (lesson/book documents) lets a tall box continue on the next page
    brk = "breakable, " if not KEEP_TOGETHER else ""
    return (
        f"\\begin{{tcolorbox}}[{brk}{opts}, left=9pt, right=8pt, top=5pt, bottom=6pt, "
        "before skip=\\wsboxskip, after skip=\\wsboxskip, "
        "before upper={\\setlength{\\parskip}{\\wsparskip}}]\n"
        + head + (body or "\\mbox{}") + "\n\\end{tcolorbox}"
    )


def _writing_lines(n: int) -> str:
    rule = r"\noindent\textcolor{wsmuted!55}{\rule{\linewidth}{0.4pt}}\par"
    return ("{\\setlength{\\parskip}{0pt}\\par"
            + "".join(f"\\vspace{{0.32in}}{rule}" for _ in range(n)) + "}")


def render_body(lines: list, part_space: str = "0in", info: dict | None = None,
                inner_mode: bool = False) -> str:
    """Port of View.renderBody: interleaved paragraphs and (a)(b) part lists,
    plus [graph] blocks and | pipe | tables (LaTeX-only extensions), plus the
    formatting/spacing extensions: (1) steps, - bullets, ## headings, [box],
    > callouts, indented continuation lines, \\ line breaks, [space],
    [lines N], [newpage], --- rules.

    part_space: workspace left under each (a)/(b) sub-part.
    info: if given, info["ended_with_parts"] is set (the body's last block is
          a sub-part list) so the caller can merge part and problem workspace.
    inner_mode: inside a box / grid cell — [newpage] is ignored there.
    """
    blocks = []  # (kind, tex)
    lst = None   # current list: {"kind": parts|steps|stepwords|bullets, "items": [[key, [lines]]]}
    para = []
    graphs = []  # consecutive [graph] blocks are laid out side by side

    def add(kind, tex):
        blocks.append((kind, tex))

    def flush_para():
        nonlocal para
        if para:
            if len(para) == 1:
                display_body = is_bare_display_math(para[0])
                if display_body is not None:
                    add("math", f"\\[\n{display_body}\n\\]")
                    para = []
                    return
            text = _join_text_lines(para)
            if LEAD_RE.match(para[0]) and blocks and blocks[-1][0] != "head":
                text = "\\wslead\n" + text
            add("para", text)
            para = []

    def flush_list(explicit_space_next: bool = False):
        nonlocal lst
        if not lst:
            return
        kind, items = lst["kind"], lst["items"]
        work = (f"\\par\\vspace{{{part_space}}}"
                if kind == "parts" and _len_in(part_space) != 0 else "")
        if kind == "parts":
            # continue lettering if a graph/table/paragraph interrupted the list
            start = ord(items[0][0].lower()) - ord("a") + 1
            start_opt = f", start={start}" if start > 1 else ""
            # a [space] / [lines] line right under a part replaces its part workspace
            body = "\n".join(
                f"  \\item {_join_text_lines(ls, True)}"
                + ("" if explicit_space_next and k == len(items) - 1 else work)
                for k, (_, ls) in enumerate(items))
            add("parts", "\\begin{enumerate}[label=(\\alph*), leftmargin=1.6em, "
                f"itemsep=\\wsitemsep, topsep=\\wsitemsep{start_opt}]\n" + body + "\n\\end{enumerate}")
        elif kind == "steps":
            body = "\n".join(f"  \\item[\\wsstep{{{k}}}] {_join_text_lines(ls, True)}"
                             for k, ls in items)
            add("list", "\\begin{itemize}[leftmargin=2.05em, labelwidth=1.45em, labelsep=0.6em, "
                "align=left, itemsep=\\wsitemsep, parsep=1pt, topsep=\\wsitemsep]\n" + body
                + "\n\\end{itemize}")
        elif kind == "stepwords":
            body = "\n".join(
                f"  \\item[\\textbf{{\\color{{wsnavy}}{escape_latex(k.capitalize())}.}}] "
                f"{_join_text_lines(ls, True)}" for k, ls in items)
            add("list", "\\begin{itemize}[leftmargin=3.7em, labelwidth=3.1em, labelsep=0.6em, "
                "align=left, itemsep=\\wsitemsep, parsep=1pt, topsep=\\wsitemsep]\n" + body
                + "\n\\end{itemize}")
        else:  # bullets
            body = "\n".join(f"  \\item {_join_text_lines(ls, True)}" for _, ls in items)
            add("list", "\\begin{itemize}[label={\\color{wsnavy}\\textbullet}, leftmargin=1.5em, "
                "itemsep=\\wsitemsep, parsep=1pt, topsep=\\wsitemsep]\n" + body + "\n\\end{itemize}")
        lst = None

    def flush_graphs():
        nonlocal graphs
        if graphs:
            add("graph", render_graph_row(graphs))
            graphs = []

    def flush_all():
        flush_graphs()
        flush_list()
        flush_para()

    def list_item(kind, key, text):
        nonlocal lst
        flush_para()
        if lst is None or lst["kind"] != kind:
            flush_list()
            lst = {"kind": kind, "items": []}
        lst["items"].append([key, [text]])

    i = 0
    n = len(lines)
    while i < n:
        ln = lines[i]
        pic = _pic_block(ln)
        if pic:
            kind, close_re = pic
            flush_list()
            flush_para()
            j = i + 1
            while j < n and not close_re.match(lines[j]):
                j += 1
            if j >= n:
                raise WorksheetError(f"a [{kind}] block is missing its closing [/{kind}] line")
            graphs.append((kind, lines[i + 1 : j]))
            i = j + 1
            continue
        if _pic_close(ln):
            kind = _pic_close(ln)
            raise WorksheetError(f"found [/{kind}] without a matching [{kind}] above it")
        bm = BOX_OPEN_RE.match(ln)
        if bm:
            flush_all()
            depth, j = 1, i + 1
            while j < n:
                if BOX_OPEN_RE.match(lines[j]):
                    depth += 1
                elif BOX_CLOSE_RE.match(lines[j]):
                    depth -= 1
                    if depth == 0:
                        break
                j += 1
            if j >= n:
                raise WorksheetError("a [box] block is missing its closing [/box] line")
            add("box", render_box(bm.group(1), lines[i + 1 : j]))
            i = j + 1
            continue
        if BOX_CLOSE_RE.match(ln):
            raise WorksheetError("found [/box] without a matching [box] above it")
        if QUOTE_RE.match(ln):
            flush_all()
            q = []
            while i < n and QUOTE_RE.match(lines[i]):
                q.append(QUOTE_RE.match(lines[i]).group(1) or "")
                i += 1
            add("box", render_box("", q))
            continue
        if TABLE_ROW_RE.match(ln):
            flush_all()
            rows = []
            while i < n and TABLE_ROW_RE.match(lines[i]):
                rows.append(lines[i])
                i += 1
            add("table", render_table(rows))
            continue

        # spacing directives
        m = SPACE_RE.match(ln)
        if m:
            flush_graphs()
            flush_list(explicit_space_next=True)
            flush_para()
            add("space", f"\\vspace{{{_parse_space(m.group(1), '[space]')}}}")
            i += 1
            continue
        m = LINES_RE.match(ln)
        if m:
            flush_graphs()
            flush_list(explicit_space_next=True)
            flush_para()
            add("space", _writing_lines(int(m.group(1))))
            i += 1
            continue
        if NEWPAGE_RE.match(ln):
            flush_all()
            if not inner_mode:
                add("space", "\\newpage")
            i += 1
            continue
        if WORKSPACE_RE.match(ln) or SETTINGS_RE.match(ln):
            i += 1  # handled by build_problem_block / only valid in the header
            continue
        if RULE_RE.match(ln):
            flush_all()
            add("rule", "\\par\\vspace{2pt}\\noindent\\textcolor{wsnavy!30}"
                "{\\rule{\\linewidth}{0.5pt}}\\par")
            i += 1
            continue
        hm = HEADING_RE.match(ln)
        if hm:
            flush_all()
            size = "" if len(hm.group(1)) == 2 else "\\small"
            text = f"{{{size}\\bfseries\\color{{wsnavy}}{inline_format(hm.group(2))}}}"
            add("head", f"\\wshead{{{text}}}" if blocks else f"{text}\\par\\nopagebreak")
            i += 1
            continue

        if ln.strip():
            flush_graphs()
        # an indented line directly under a list item continues that item on a new line
        if (lst is not None and CONT_RE.match(ln) and not PART_RE.match(ln)
                and not STEP_RE.match(ln) and not STEPWORD_RE.match(ln)
                and not BULLET_RE.match(ln)):
            lst["items"][-1][1].append(ln.strip())
            i += 1
            continue

        pm = PART_RE.match(ln)
        sm = STEP_RE.match(ln)
        wm = STEPWORD_RE.match(ln)
        bu = BULLET_RE.match(ln)
        if pm:
            list_item("parts", pm.group(1), pm.group(2))
        elif sm:
            list_item("steps", sm.group(1), sm.group(2))
        elif wm:
            list_item("stepwords", re.sub(r"\s+", " ", wm.group(1)), wm.group(2))
        elif bu:
            list_item("bullets", "", bu.group(1))
        elif not ln.strip():
            flush_list()
            flush_para()
        else:
            flush_list()
            para.append(ln.strip())
        i += 1

    flush_all()
    if info is not None:
        info["ended_with_parts"] = bool(blocks) and blocks[-1][0] == "parts"
    return "\n\n".join(tex for _, tex in blocks)


PROBLEM_WORD = None   # set from [settings marker: ...] / --marker by build_latex_document
KEEP_TOGETHER = True  # set from [settings keep: off] by build_latex_document


def _marker(p) -> str:
    """The header label: the [settings marker] word if set ("" = bare number), else the
    word the source used (Section/Part/Lesson), else Problem."""
    num = p["num"] if isinstance(p, dict) else p
    if PROBLEM_WORD is not None:
        return f"{PROBLEM_WORD} {num}." if PROBLEM_WORD else f"{num}."
    word = (p.get("word") if isinstance(p, dict) else "") or "Problem"
    return f"{word} {num}."


def _problem_header(p: dict, title: str | None) -> str:
    star = r" {\color{wsgold}$\bigstar$}" if p["star"] else ""
    if title:
        return (rf"\noindent{{\large\bfseries\color{{wsnavy}}{_marker(p)}\enspace "
                rf"{inline_format(title)}}}{star}\par\nopagebreak\vspace{{3pt}}"
                r"{\color{wsnavy!30}\hrule height 0.6pt}\nopagebreak\vspace{2pt}")
    return rf"\noindent\textbf{{\color{{wsnavy}}{_marker(p)}}}{star}\par\nopagebreak"


def build_problem_block(p: dict, spacing_in: str, part_space: str = "0in") -> str:
    lines = []
    ws = spacing_in
    for ln in p["lines"]:
        wm = WORKSPACE_RE.match(ln)
        if wm:  # [workspace large] inside a problem overrides --spacing for it
            ws = _parse_space(wm.group(1), "[workspace]")
            continue
        lines.append(ln)
    # a trailing [newpage] goes after the problem's workspace
    newpage_after = False
    while lines and (not lines[-1].strip() or NEWPAGE_RE.match(lines[-1])):
        newpage_after = newpage_after or bool(NEWPAGE_RE.match(lines[-1]))
        lines.pop()

    title = None
    if lines and TITLE_LINE_RE.match(lines[0]):
        title = TITLE_LINE_RE.match(lines[0]).group(1).strip()
        lines = lines[1:]
    header = _problem_header(p, title)

    info = {}
    body = render_body(lines, part_space, info)
    # the last sub-part's workspace counts toward the problem's own workspace
    ws_in = _len_in(ws)
    if info.get("ended_with_parts") and _len_in(part_space) > 0 and ws_in > 0:
        ws_in = max(0.0, ws_in - _len_in(part_space))
        ws = f"{ws_in:.3f}in"
    workspace = f"\n\\vspace{{{ws}}}" if ws_in != 0 else ""
    tail = "\n\\newpage" if newpage_after else ""
    parts = [header]
    if body:
        parts.append(body)
    if not KEEP_TOGETHER:
        # [settings keep: off]: flow like running text; only the header is kept with
        # the lines after it
        need = "\\needspace{6\\baselineskip}\n" if title else "\\needspace{3\\baselineskip}\n"
        return need + "\n\n".join(parts) + workspace + tail
    if _has_block(lines):
        # samepage can't stop a break between paragraphs, and a tall graph
        # makes that break likely; an unbreakable minipage keeps the whole
        # problem (header, text, graph/table) on one page.
        inner = "\\setlength{\\parskip}{\\wsparskip}\n" + "\n\n".join(parts)
        # TutorAssist: measure the minipage first. A box taller than a page would be cut
        # off at the page edge, so such a problem flows like any other problem instead.
        need = "\\needspace{6\\baselineskip}\n" if title else ""
        return ("\\setbox\\wsprobbox=\\hbox{\\begin{minipage}{\\linewidth}\n" + inner
                + "\n\\end{minipage}}%\n"
                "\\ifdim\\dimexpr\\ht\\wsprobbox+\\dp\\wsprobbox\\relax>"
                "\\dimexpr\\textheight-2\\baselineskip\\relax\n"
                + need + "\\begin{samepage}\n" + "\n\n".join(parts) + "\n\\end{samepage}\n"
                "\\else\n\\noindent\\usebox\\wsprobbox\n\\fi" + workspace + tail)
    block = "\n\n".join(parts) + workspace
    # keep the header from being stranded at the bottom of a page
    need = "\\needspace{6\\baselineskip}\n" if title else ""
    return need + "\\begin{samepage}\n" + block + "\n\\end{samepage}" + tail


def _has_block(lines: list) -> bool:
    return any(_pic_block(ln) or TABLE_ROW_RE.match(ln) for ln in lines)


def build_answer_item(a: dict) -> str:
    body = render_body(a["lines"], inner_mode=False)
    label = rf"\textbf{{\color{{wsnavy}}{a['num']}.}}"
    if _has_block(a["lines"]) and KEEP_TOGETHER:
        # [t] aligns the minipage's first line with the label; if the answer
        # opens with a graph/table, an empty first line keeps the label on top.
        lead = "\\mbox{}\n\n" if body.startswith("\\begin{center}") else ""
        body = ("\\begin{minipage}[t]{\\linewidth}\\setlength{\\parskip}{\\wsparskip}\n"
                + lead + body + "\n\\end{minipage}")
    return f"\\item[{{{label}}}] {body}"


# ---------------------------------------------------------------------
# Compact layouts: [grid N] (row-by-row boxed table of problems) and
# [columns N] (problems flow down N newspaper-style columns)
# ---------------------------------------------------------------------

def _compact_item(num, star: bool, body: str) -> str:
    """'12.' hanging-number item used inside grids and columns (no 'Problem' header)."""
    star_tex = r"{\color{wsgold}$\bigstar$}\ " if star else ""
    label = rf"\textbf{{\color{{wsnavy}}{num}.}}"
    # short drill problems read better with full-size fractions: \frac acts like \dfrac here
    return (
        "\\begin{itemize}[before=\\everymath{\\displaystyle}, label={" + label + "}, "
        "leftmargin=1.75em, labelsep=0.4em, "
        "topsep=0pt, partopsep=0pt, itemsep=0pt, parsep=6pt]\n"
        "\\item " + star_tex + (body or "\\mbox{}") + "\n\\end{itemize}"
    )


def render_compact_grid(cells: list, n: int, boxed: bool, space_in: str, pad: bool = True) -> str:
    """Cells laid out left-to-right, n per row; each row is its own table so
    the grid can break across pages between rows (never inside one)."""
    rule = "|" if boxed else ""
    col = r">{\raggedright\arraybackslash}X"
    colspec = rule + rule.join([col] * n) + rule
    work = rf"\par\vspace*{{{space_in}}}" if space_in != "0in" else ""
    top = r"\vspace*{3pt}" if pad else ""
    out = ["{\\setlength{\\parskip}{0pt}\\renewcommand{\\arraystretch}{1}%",
           r"\arrayrulecolor{wsnavy!45}\setlength{\tabcolsep}{6pt}\setlength{\extrarowheight}{0pt}%"]
    rows = [cells[i:i + n] for i in range(0, len(cells), n)]
    for ri, row in enumerate(rows):
        filled = [f"{top}{c}{work}\\vspace*{{4pt}}" for c in row]
        k = len(filled)
        if k < n:
            filled.append(f"\\multicolumn{{{n - k}}}{{c}}{{}}")
        bottom = (r"\hline" if k == n else rf"\cline{{1-{k}}}") if boxed else ""
        out.append(
            ("\\par\\nointerlineskip\n" if ri else "")
            + f"\\noindent\\begin{{tabularx}}{{\\linewidth}}{{{colspec}}}\n"
            + (r"\hline" + "\n" if boxed and ri == 0 else "")
            + " &\n".join(filled) + f" \\\\ {bottom}\n"
            + "\\end{tabularx}"
        )
    out.append("\\par}")
    return "\n".join(out)


def render_compact_columns(items: list, n: int, rule: bool, space_in: str) -> str:
    """Problems flow down n balanced columns (multicol), each kept in one piece."""
    sep = (r"\setlength{\columnseprule}{0.4pt}\renewcommand{\columnseprulecolor}{\color{wsnavy!30}}"
           if rule else r"\setlength{\columnseprule}{0pt}")
    work = f"\\par\\vspace{{{space_in}}}" if space_in != "0in" else ""
    blocks = [f"\\noindent\\begin{{minipage}}{{\\linewidth}}\n{it}\n\\end{{minipage}}{work}\\par\\medskip"
              for it in items]
    return ("{" + sep + r"\setlength{\columnsep}{18pt}" + "\n"
            + f"\\begin{{multicols}}{{{n}}}\\raggedcolumns\n"
            + "\n".join(blocks)
            + "\n\\end{multicols}}")


def build_problems(problems: list, spacing_in: str, part_space: str = "0in") -> str:
    """Problems in source order; consecutive problems from one [grid]/[columns]
    block are rendered together in that layout, the rest as normal blocks."""
    segs = []
    for p in problems:
        lay = p.get("layout")
        if lay and segs and segs[-1][0] and segs[-1][0]["id"] == lay["id"]:
            segs[-1][1].append(p)
        else:
            segs.append((lay, [p]))
    out = []
    for lay, ps in segs:
        if not lay:
            out += [build_problem_block(p, spacing_in, part_space) for p in ps]
            continue
        space = SPACING_MAP[lay["space"]] if lay["space"] else spacing_in
        items = [_compact_item(p["num"], p["star"], render_body(p["lines"], inner_mode=True))
                 for p in ps]
        if lay["kind"] == "grid":
            out.append(render_compact_grid(items, lay["n"], lay["boxed"], space))
        else:
            out.append(render_compact_columns(items, lay["n"], lay["rule"], space))
    return "\n\n\\vspace{\\wsproblemsep}\n\n".join(out)


def build_answer_key(answers: list, problems: list) -> str:
    """Answer key box. Answers to problems that sat in a [grid]/[columns]
    block (or answers written inside their own [grid]/[columns] block) are
    packed into a compact grid with the same number of columns."""
    prob_layout = {p["num"]: p.get("layout") for p in problems}
    segs = []
    for a in sorted(answers, key=lambda a: a["num"]):
        lay = a.get("layout") or prob_layout.get(a["num"])
        key = (("a" if a.get("layout") else "p"), lay["id"]) if lay else None
        if key and segs and segs[-1][0] == key:
            segs[-1][2].append(a)
        else:
            segs.append((key, lay, [a]))
    out = []
    for key, lay, ans in segs:
        if not lay:
            items = "\n\n".join(build_answer_item(a) for a in ans)
            out.append("\\begin{itemize}[leftmargin=2.6em, itemsep=10pt, topsep=2pt, label={}]\n"
                       + items + "\n\\end{itemize}")
        else:
            cells = [_compact_item(a["num"], False, render_body(a["lines"], inner_mode=True))
                     for a in ans]
            out.append(render_compact_grid(cells, lay["n"], False, "0in", pad=False))
    return "\n\\medskip\n".join(out)


DOC_TEMPLATE = r"""\documentclass[11pt]{article}

\usepackage[T1]{fontenc}
\usepackage[utf8]{inputenc}
\usepackage[letterpaper, top=0.46in, bottom=0.55in, left=0.75in, right=0.75in, headheight=14pt, headsep=14pt]{geometry}
\usepackage{mathpazo}
\usepackage{amsmath,amssymb}
\usepackage{textcomp}
\usepackage[protrusion=true,expansion=false]{microtype}
\usepackage{enumitem}
\usepackage[most]{tcolorbox}
\usepackage{fancyhdr}
\usepackage{xcolor}
\usepackage{needspace}
\newbox\wsprobbox
\usepackage{array,tabularx,colortbl}
\usepackage{multicol}
\usepackage{graphicx}
\usepackage{pgfplots}
\pgfplotsset{compat=1.18}
\usetikzlibrary{arrows.meta}

\definecolor{wsnavy}{HTML}{19468C}
\definecolor{wsnavydark}{HTML}{123468}
\definecolor{wsgold}{HTML}{B8892B}
\definecolor{wsboxbg}{HTML}{F2F5FB}
\definecolor{wsmuted}{HTML}{6B7482}
\definecolor{wsred}{HTML}{C0392B}
\definecolor{wsblue}{HTML}{2E86DE}
\definecolor{wsgreen}{HTML}{1E8449}
\definecolor{wsorange}{HTML}{D35400}
\definecolor{wspurple}{HTML}{7D3C98}
\definecolor{wsgray}{HTML}{7F8C8D}

% shrink a picture/table to the line width only if it's wider (never enlarge)
\newsavebox{\wsfitbox}
\newcommand{\wsfit}[1]{\sbox{\wsfitbox}{#1}\ifdim\wd\wsfitbox>\linewidth\resizebox{\linewidth}{!}{\usebox{\wsfitbox}}\else\usebox{\wsfitbox}\fi}

% a large picture is written straight into the PDF as a form XObject, so TeX's memory
% only ever holds one of them (3-D graphs have thousands of faces)
\newsavebox{\wsformbox}
\newcommand{\wsform}[1]{\sbox{\wsformbox}{#1}\immediate\pdfxform\wsformbox\pdfrefxform\pdflastxform}

% spacing (set by --density / [settings density: ...])
\newlength{\wsparskip}
\newlength{\wsleadsep}
\newlength{\wsitemsep}
\newlength{\wsboxskip}
\newlength{\wsproblemsep}
__DENSITY__
% extra space above a labeled paragraph / heading, and keep it off the bottom of a page
\makeatletter
\newcommand{\wslead}{\par\ifinner\addvspace{\wsleadsep}\else\addvspace{\wsleadsep}\needspace{4\baselineskip}\fi}
\makeatother
\newcommand{\wshead}[1]{\wslead#1\par\nopagebreak}
% navy number badge for (1) (2) step lists
\newcommand{\wsstep}[1]{\tikz[baseline=(wsn.base)]\node[circle, fill=wsnavy, text=white, inner sep=0pt, minimum size=1.3em, font=\footnotesize\bfseries] (wsn) {#1};}

\pagestyle{fancy}
\fancyhf{}
\renewcommand{\headrulewidth}{0.8pt}
\renewcommand{\footrulewidth}{0pt}
\lhead{\small\color{wsmuted} __HEADER_TITLE__}
\rhead{\small\color{wsmuted} Page \thepage}

\setlength{\parindent}{0pt}
\setlength{\parskip}{\wsparskip}

\begin{document}

\begin{center}
{\Large\bfseries\color{wsnavy} __DOC_TITLE__}\\[2pt]
__SUBTITLE_LINE__
\vspace{4pt}
\hrule height 1.2pt width 0.94\linewidth
\vspace{6pt}
\end{center}

__NAME_LINE__
__PROBLEMS__

__ANSWER_KEY__

\end{document}
"""


def _density_tex(density: str) -> str:
    d = DENSITY_PRESETS[density]
    return (f"\\linespread{{{d['spread']}}}\n"
            f"\\setlength{{\\wsparskip}}{{{d['parskip']}}}\n"
            f"\\setlength{{\\wsleadsep}}{{{d['lead']}}}\n"
            f"\\setlength{{\\wsitemsep}}{{{d['item']}}}\n"
            f"\\setlength{{\\wsboxskip}}{{{d['box']}}}\n"
            f"\\setlength{{\\wsproblemsep}}{{{d['problem']}}}")


def build_latex_document(data: dict, spacing: str = "standard", density: str = "normal",
                         part_spacing: str = "none", marker: str | None = None) -> str:
    """spacing / part_spacing: a preset name (none, compact, standard, large,
    xlarge) or a length ("1.2in"); density: compact | normal | relaxed | spacious;
    marker: the word before each problem number (default Problem; "" for none)."""
    global PROBLEM_WORD, KEEP_TOGETHER
    PROBLEM_WORD = marker
    KEEP_TOGETHER = data.get("settings", {}).get("keep", True)
    spacing_in = _parse_space(spacing, "--spacing")
    part_in = _parse_space(part_spacing, "--part-spacing", default="none")
    density = _norm_density(density, "--density")

    title_tex = inline_format(data["title"])
    subtitle_line = ""
    if data["subtitle"]:
        subtitle_line = (
            rf"{{\normalsize\color{{wsmuted}} {inline_format(data['subtitle'])}}}\\[2pt]"
        )

    problems_tex = build_problems(data["problems"], spacing_in, part_in)

    answer_key_tex = ""
    if data["answers"]:
        key_body = build_answer_key(data["answers"], data["problems"])
        answer_key_tex = (
            ("\\clearpage\n" if KEEP_TOGETHER else "\\par\\vspace{18pt}\\needspace{14\\baselineskip}\n")
            + "\\begin{center}\n"
            "{\\Large\\bfseries\\color{wsnavy} Answer Key}\n"
            "\\end{center}\n"
            "\\vspace{6pt}\n"
            "\\begin{tcolorbox}[breakable, colback=wsboxbg, colframe=wsnavy, "
            "boxrule=1.1pt, arc=3pt, left=14pt, right=14pt, top=10pt, bottom=10pt]\n"
            + key_body
            + "\n\\end{tcolorbox}"
        )

    doc = DOC_TEMPLATE
    doc = doc.replace("__DENSITY__", _density_tex(density))
    doc = doc.replace("__HEADER_TITLE__", title_tex)
    doc = doc.replace("__DOC_TITLE__", title_tex)
    doc = doc.replace("__SUBTITLE_LINE__", subtitle_line)
    name_line = ("\\noindent\n\\begin{minipage}[t]{0.5\\linewidth}\nName: \\rule{2.4in}{0.5pt}\n"
                 "\\end{minipage}%\n\\begin{minipage}[t]{0.5\\linewidth}\\raggedleft\n"
                 "Date: \\rule{1.6in}{0.5pt}\n\\end{minipage}\n\n\\vspace{14pt}\n"
                 if data.get("settings", {}).get("nameline", True) else "\\vspace{2pt}\n")
    doc = doc.replace("__NAME_LINE__", name_line)
    doc = doc.replace("__PROBLEMS__", problems_tex)
    doc = doc.replace("__ANSWER_KEY__", answer_key_tex)
    return doc


# =====================================================================
# CONTROLLER — CLI + pdflatex compile
# =====================================================================


def compile_pdf(tex_path: Path, workdir: Path) -> Path:
    for _ in range(2):  # run twice for stable layout / any cross-references
        result = subprocess.run(
            [
                "pdflatex",
                "-interaction=nonstopmode",
                "-halt-on-error",
                tex_path.name,
            ],
            cwd=workdir,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",   # pdflatex echoes input bytes (e.g. · in kg·m²) in its log
        )
        if result.returncode != 0:
            log_path = tex_path.with_suffix(".log")
            tail = ""
            if log_path.exists():
                tail = "\n".join(log_path.read_text(errors="replace").splitlines()[-60:])
            raise RuntimeError(
                f"pdflatex failed (exit {result.returncode}).\n"
                f"--- last 60 lines of {log_path.name} ---\n{tail}"
            )
    pdf_path = tex_path.with_suffix(".pdf")
    if not pdf_path.exists():
        raise RuntimeError("pdflatex reported success but no PDF was produced.")
    return pdf_path


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("input", help="Path to a .txt file in Worksheet Studio format")
    ap.add_argument("-o", "--output", help="Output slug (no extension); default: derived from title")
    ap.add_argument(
        "--spacing",
        choices=list(SPACING_MAP),
        default=None,
        help="Blank workspace left under each problem (default: standard)",
    )
    ap.add_argument(
        "--part-spacing",
        choices=list(SPACING_MAP),
        default=None,
        help="Blank workspace under each (a)/(b) sub-part (default: none)",
    )
    ap.add_argument(
        "--density",
        choices=list(DENSITY_PRESETS),
        default=None,
        help="Overall vertical rhythm: line spacing, paragraph/list/box gaps, "
             "gap between problems (default: normal)",
    )
    ap.add_argument(
        "--marker",
        default=None,
        help='Word printed before each problem number: Problem (default), Section, Part, '
             'Lesson, Question, or "none" for a bare number',
    )
    ap.add_argument(
        "--outdir",
        default=".",
        help="Directory to write the .tex/.pdf into (default: current directory)",
    )
    args = ap.parse_args()

    src_path = Path(args.input)
    text = src_path.read_text(encoding="utf-8")
    try:
        data = parse_worksheet(text)
    except WorksheetError as e:
        print(f"Input error: {e}", file=sys.stderr)
        sys.exit(1)

    if not data["problems"]:
        print(
            'No problems found — start lines with "Problem 1." or "1."',
            file=sys.stderr,
        )
        sys.exit(1)

    slug = args.output or slugify(data["title"])
    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)

    # command-line flags win over a [settings ...] line in the file, which wins over defaults
    st = data.get("settings", {})
    spacing = args.spacing or st.get("spacing") or "standard"
    part_spacing = args.part_spacing or st.get("part_spacing") or "none"
    density = args.density or st.get("density") or "normal"
    marker = args.marker if args.marker is not None else st.get("marker")
    try:
        tex_content = build_latex_document(data, spacing, density, part_spacing, marker)
    except WorksheetError as e:
        print(f"Input error: {e}", file=sys.stderr)
        sys.exit(1)
    tex_path = outdir / f"{slug}.tex"
    tex_path.write_text(tex_content, encoding="utf-8")

    pdf_path = compile_pdf(tex_path, outdir)

    n_problems = len(data["problems"])
    n_answers = len(data["answers"])
    print(
        f"{n_problems} problem{'s' if n_problems != 1 else ''}"
        + (f" · answer key ({n_answers})" if n_answers else "")
        + f" -> {pdf_path}"
    )


if __name__ == "__main__":
    main()
