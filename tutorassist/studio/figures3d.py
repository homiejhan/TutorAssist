"""3-D graphs, see-through solids, and Calculus area/volume pictures for Worksheet Studio.

A TutorAssist extension of the vendored `worksheet_gen.py`, which calls into this module
through a few small hooks that `scripts/vendor_skills.py` patches in:

* ``[graph3d] ... [/graph3d]`` (or ``[3d]``): a 3-D coordinate graph. It draws surfaces
  ``z = f(x, y)``, parametric curves and surfaces, planes, points, segments and vectors, and
  see-through shapes (box, sphere, cylinder, cone, frustum, washer).
* ``[solid] ... [/solid]``: a Calculus volume. A base region R is revolved about a line or
  built up from cross sections, with representative disks, washers, shells or slabs.
* ``region`` / ``slice`` items inside an ordinary 2-D ``[graph]``: the shaded region R
  and a representative rectangle.

The generator has its own ``[solid]`` (geometry solids, nets) and ``[graph3d]`` notation,
which the lesson database uses; ``claims()`` decides who draws a block.

Everything is projected and depth-sorted here, in Python, and comes out as plain TikZ
paths. Hidden edges can then be dashed, and see-through solids keep an even tint (each
solid is one transparency group). No LaTeX packages beyond the generator's own are needed.
"""
from __future__ import annotations

import math
import re

wg = None  # the worksheet_gen module, bound by bind() before any render


def bind(module) -> None:
    global wg
    wg = module


def _E(msg: str):
    return wg.WorksheetError(msg)


# =====================================================================
# Small vector helpers
# =====================================================================

def _add(a, b):
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _mul(a, k):
    return (a[0] * k, a[1] * k, a[2] * k)


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _norm(a):
    return math.sqrt(_dot(a, a))


def _unit(a):
    n = _norm(a)
    return (a[0] / n, a[1] / n, a[2] / n) if n > 1e-15 else (0.0, 0.0, 0.0)


def _lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t)


def _newell(pts):
    """Normal of a (possibly non-planar or degenerate) polygon."""
    nx = ny = nz = 0.0
    for i, p in enumerate(pts):
        q = pts[(i + 1) % len(pts)]
        nx += (p[1] - q[1]) * (p[2] + q[2])
        ny += (p[2] - q[2]) * (p[0] + q[0])
        nz += (p[0] - q[0]) * (p[1] + q[1])
    return (nx, ny, nz)


def _perp_basis(a):
    """Two unit vectors perpendicular to a and to each other."""
    a = _unit(a)
    helper = (0.0, 0.0, 1.0) if abs(a[2]) < 0.9 else (1.0, 0.0, 0.0)
    e1 = _unit(_cross(a, helper))
    return e1, _cross(a, e1)


# =====================================================================
# Expressions in any variables: "x^2 + y^2", "cos t", "s/2", "min(sqrt(x), 2 - x)"
# =====================================================================

def compile_vars(src: str, names: tuple):
    """Compile a math expression in the given variables into f(*values) -> float | None.

    The same grammar as worksheet_gen.compile_expr (implicit multiplication, ^, |x|,
    sqrt/sin/ln/..., pi, e, \\frac and \\sqrt), plus min(a, b) and max(a, b) and any
    variable names. Returns None wherever the expression is undefined."""
    s = wg._delatex(src.replace("θ", " theta "))
    funcs = dict(wg._EXPR_FUNCS)
    funcs.update(min=min, max=max)
    consts = wg._EXPR_CONSTS
    vocab = sorted(set(funcs) | set(consts) | set(names), key=len, reverse=True)
    toks = []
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
                for name in vocab:
                    if word.startswith(name, j):
                        kind = "var" if name in names else "const" if name in consts else "func"
                        toks.append((kind, name))
                        j += len(name)
                        break
                else:
                    have = ", ".join(names) if names else "none — it must be a number"
                    raise _E(f"unknown name '{word}' in '{src}' (the variables here: {have})")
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
        elif c == ",":
            toks.append(("comma", c))
        else:
            raise _E(f"unexpected character '{c}' in '{src}'")
        i += 1
    if not toks:
        raise _E("an expression is missing")

    fixed = []  # "sin x" -> sin(x)
    k = 0
    while k < len(toks):
        fixed.append(toks[k])
        if toks[k][0] == "func":
            nxt = toks[k + 1] if k + 1 < len(toks) else None
            if nxt and nxt[0] in ("num", "var", "const"):
                fixed += [("lp", "("), nxt, ("rp", ")")]
                k += 2
                continue
            if not nxt or nxt[0] != "lp":
                arg = names[0] if names else "2"
                raise _E(f"'{toks[k][1]}' needs its argument in parentheses, e.g. {toks[k][1]}({arg})")
        k += 1

    value_end = {"num", "var", "const", "rp", "barclose"}
    value_start = {"num", "var", "const", "func", "lp", "baropen"}
    out, prev, open_bars = [], None, 0
    for kind, text in fixed:
        if kind == "bar":
            if open_bars and prev in value_end:
                kind, open_bars = "barclose", open_bars - 1
            else:
                kind, open_bars = "baropen", open_bars + 1
        if prev in value_end and kind in value_start:
            out.append("*")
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
    ns = {"__builtins__": {}, **funcs, **consts}
    try:
        code = compile(py, "<expr>", "eval")
    except SyntaxError:
        raise _E(f"can't read the expression '{src}'") from None
    if not set(code.co_names) <= set(ns) | set(names):
        raise _E(f"can't read the expression '{src}'")

    def f(*vals):
        try:
            v = eval(code, ns, dict(zip(names, vals)))  # noqa: S307 (whitelisted tokens only)
            if isinstance(v, complex):
                return None
            v = float(v)
        except (ArithmeticError, ValueError, TypeError, OverflowError):
            return None
        return v if math.isfinite(v) else None

    return f


def _const(src: str) -> float:
    v = compile_vars(src, ())()
    if v is None:
        raise _E(f"'{src}' is not a real number")
    return v


_LE_SPLIT = r"\s*(?:<=|=<|≤|\\leq?|<)\s*"


def _parse_bounds(src: str, allowed: tuple, defaults: dict | None = None):
    """'-1 <= x <= 1, 0 <= y <= x' -> [(var, lo_fn, hi_fn), ...] in the order written.

    A later variable's bounds may use earlier variables (0 <= y <= x). A one-sided
    'r <= 2' takes its lower bound from defaults."""
    defaults = defaults or {}
    out, known = [], []
    for piece in wg._split_top(src, ","):
        piece = piece.strip()
        if not piece:
            continue
        parts = [p.strip() for p in re.split(_LE_SPLIT, piece)]
        if len(parts) == 3:
            lo_s, var, hi_s = parts
        elif len(parts) == 2 and parts[0] in defaults:
            var, hi_s = parts
            lo_s = defaults[var]
        else:
            want = " and ".join(f"a <= {v} <= b" for v in allowed)
            raise _E(f"'{piece}' should look like {want}")
        var = var.replace("θ", "theta")
        if var not in allowed:
            raise _E(f"'{piece}': the variable must be {' or '.join(allowed)}")
        if var in known:
            raise _E(f"'{var}' has two ranges")
        lo = compile_vars(lo_s, tuple(known))
        hi = compile_vars(hi_s, tuple(known))
        out.append((var, lo, hi))
        known.append(var)
    return out


# =====================================================================
# Colors
# =====================================================================

_RGB = {
    "wsnavy": (0.098, 0.275, 0.549), "wsblue": (0.180, 0.525, 0.871),
    "wsred": (0.753, 0.224, 0.169), "wsgreen": (0.118, 0.518, 0.286),
    "wsorange": (0.827, 0.329, 0.0), "wspurple": (0.490, 0.235, 0.596),
    "wsgold": (0.722, 0.537, 0.169), "wsgray": (0.498, 0.549, 0.553),
    "black": (0.0, 0.0, 0.0),
}
_INK = (0.18, 0.18, 0.2)  # axes and box frame
_COLORMAP = [(0.0, (0.098, 0.275, 0.549)), (0.33, (0.180, 0.525, 0.871)),
             (0.66, (0.247, 0.698, 0.580)), (1.0, (0.902, 0.733, 0.275))]


def _mix(a, b, t):
    """t = 0 -> a, t = 1 -> b."""
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def _cmap(t):
    t = min(1.0, max(0.0, t))
    for (t0, c0), (t1, c1) in zip(_COLORMAP, _COLORMAP[1:]):
        if t <= t1:
            return _mix(c0, c1, (t - t0) / (t1 - t0))
    return _COLORMAP[-1][1]


# =====================================================================
# Options:  [red, opacity: 0.5, label: $f$, nomesh, dashed, ...]
# =====================================================================

_FLAG_WORDS = {
    "mesh": "mesh", "nomesh": "nomesh", "wire": "wire", "wireframe": "wire",
    "opaque": "opaque", "solid": "solidstyle", "dashed": "dashed", "dotted": "dotted",
    "thick": "thick", "thin": "thin", "nohidden": "nohidden", "hidden": "hidden",
    "nofill": "nofill", "noshade": "nofill", "outline": "nofill", "guides": "guides",
    "nolabel": "nolabel", "colormap": "colormap",
}


def _split_opts3(line: str):
    m = re.match(r"^(.*?)\s*\[([^\[\]]*)\]\s*$", line)
    if not m:
        return line, {}
    body, opts = m.group(1), {}
    for piece in wg._split_top(m.group(2), ","):
        piece = piece.strip()
        if not piece:
            continue
        low = piece.lower()
        km = re.match(r"^(label|colou?r|opacity|width)\s*[:=]\s*(.*)$", piece, re.IGNORECASE)
        if km:
            key, val = km.group(1).lower(), km.group(2).strip()
            if key == "label":
                opts["label"] = val.strip("\"'")
            elif key.startswith("col"):
                if val.lower() not in wg._GRAPH_COLORS:
                    raise _E(f"unknown color '{val}' (use: {', '.join(wg._GRAPH_COLORS)})")
                opts["color"] = wg._GRAPH_COLORS[val.lower()]
            elif key == "opacity":
                v = _const(val.rstrip("%")) / (100.0 if val.endswith("%") else 1.0)
                if not 0 < v <= 1:
                    raise _E("opacity: use a number from 0.05 to 1")
                opts["opacity"] = v
            else:
                opts["width"] = _const(val)
            continue
        if piece[0] in "\"'" and piece[-1] == piece[0]:
            opts["label"] = piece[1:-1]
        elif low in wg._GRAPH_COLORS:
            opts["color"] = wg._GRAPH_COLORS[low]
        elif low.replace(" ", "") in _FLAG_WORDS:
            opts[_FLAG_WORDS[low.replace(" ", "")]] = True
        else:
            raise _E(f"unknown option '{piece}' (colors, label: ..., opacity: 0.4, dashed, dotted, "
                     "thick, thin, nomesh, wire, opaque, nofill, nohidden, guides)")
    return body, opts


# =====================================================================
# Camera
# =====================================================================

class _Camera:
    """Orthographic view. turn spins around the vertical axis, tilt lifts the eye.

    up="z": the xy-plane is the floor (3-D graphs, cross-section solids).
    up="y": the xy-plane is the page and z comes toward you (solids of revolution)."""

    def __init__(self, turn: float, tilt: float, up: str = "z"):
        a = math.radians(turn)
        e = math.radians(max(-88.0, min(88.0, tilt)))
        if up == "z":
            d, upw = (math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)), (0.0, 0.0, 1.0)
        else:
            d, upw = (math.cos(e) * math.sin(a), math.sin(e), math.cos(e) * math.cos(a)), (0.0, 1.0, 0.0)
        self.d = d  # toward the viewer
        self.R = _unit(_cross(upw, d))
        self.U = _cross(d, self.R)
        self.light = _unit(_add(_add(d, _mul(self.U, 0.8)), _mul(self.R, -0.45)))

    def proj(self, p):
        return (_dot(p, self.R), _dot(p, self.U), _dot(p, self.d))


# =====================================================================
# Bodies: grids of points (patches), flat faces, and their edge lines
# =====================================================================

class _Patch:
    """grid[i][j]; i runs along u, j along v. wrap_u: row nu-1 joins back to row 0."""

    def __init__(self, grid, wrap_u=False, wrap_v=False):
        self.grid, self.wrap_u, self.wrap_v = grid, wrap_u, wrap_v

    def quads(self, max_cells=None):
        """The grid's cells as quads; max_cells thins the grid (for drawing fills only)."""
        g, nu, nv = self.grid, len(self.grid), len(self.grid[0])

        def idx(n, wrap):
            step = max(1, -(-n // max_cells)) if max_cells else 1
            ks = list(range(0, n, step))
            if not wrap and ks[-1] != n - 1:
                ks.append(n - 1)
            pairs = list(zip(ks, ks[1:]))
            if wrap:
                pairs.append((ks[-1], 0))
            return pairs
        for i, i1 in idx(nu, self.wrap_u):
            for j, j1 in idx(nv, self.wrap_v):
                yield [g[i][j], g[i1][j], g[i1][j1], g[i][j1]]

    def silhouettes(self, d):
        """Contour-generator lines (where the surface turns edge-on), by marching squares
        on n·d over the grid; polylines of 3-D points."""
        g, nu, nv = self.grid, len(self.grid), len(self.grid[0])
        if nu < 2 or nv < 2:
            return []

        def deriv(i, j, along_u):
            n, wrap = (nu, self.wrap_u) if along_u else (nv, self.wrap_v)
            k = i if along_u else j

            def at(kk):
                return g[kk][j] if along_u else g[i][kk]
            if wrap:
                return _sub(at((k + 1) % n), at((k - 1) % n))
            if k == 0:
                return _sub(at(1), at(0))
            if k == n - 1:
                return _sub(at(n - 1), at(n - 2))
            return _sub(at(k + 1), at(k - 1))

        val = [[None] * nv for _ in range(nu)]
        scale = 0.0
        for row in g:
            for p in row:
                scale = max(scale, abs(p[0]), abs(p[1]), abs(p[2]))
        tiny = (scale * 1e-7) ** 2 + 1e-24
        for i in range(nu):
            for j in range(nv):
                nrm = _cross(deriv(i, j, True), deriv(i, j, False))
                ln = _norm(nrm)
                if ln > tiny:
                    val[i][j] = _dot(nrm, d) / ln
        # a degenerate vertex (cone apex, sphere pole, a point on the axis) borrows the value
        # of its neighbour along v, so silhouettes run all the way to the tip
        for i in range(nu):
            for j in range(nv):
                if val[i][j] is None:
                    for jj in (j - 1, j + 1):
                        if 0 <= jj < nv and val[i][jj] is not None:
                            val[i][j] = val[i][jj]
                            break
        cache = {}

        def cross_pt(a, b):
            key = (min(a, b), max(a, b))
            if key not in cache:
                (ia, ja), (ib, jb) = key
                ga, gb = val[ia][ja], val[ib][jb]
                t = ga / (ga - gb)
                cache[key] = _lerp(g[ia][ja], g[ib][jb], t)
            return key

        segs = []
        for i in range(nu if self.wrap_u else nu - 1):
            i1 = (i + 1) % nu
            for j in range(nv if self.wrap_v else nv - 1):
                j1 = (j + 1) % nv
                corners = [(i, j), (i1, j), (i1, j1), (i, j1)]
                vs = [val[a][b] for a, b in corners]
                if any(v is None for v in vs):
                    continue
                hits = [cross_pt(corners[k], corners[(k + 1) % 4]) for k in range(4)
                        if (vs[k] >= 0) != (vs[(k + 1) % 4] >= 0)]
                if len(hits) == 2:
                    segs.append((hits[0], hits[1]))
                elif len(hits) == 4:
                    if (sum(vs) >= 0) == (vs[0] >= 0):
                        segs += [(hits[0], hits[3]), (hits[1], hits[2])]
                    else:
                        segs += [(hits[0], hits[1]), (hits[2], hits[3])]
        return [[cache[k] for k in chain] for chain in _chain(segs)]


def _chain(segs):
    """Join segments that share endpoint keys into polylines of keys."""
    adj = {}
    for idx, (a, b) in enumerate(segs):
        adj.setdefault(a, []).append(idx)
        adj.setdefault(b, []).append(idx)
    used = [False] * len(segs)
    chains = []

    def walk(start_key, idx):
        line = [start_key]
        key = start_key
        while idx is not None:
            used[idx] = True
            a, b = segs[idx]
            key = b if a == key else a
            line.append(key)
            idx = next((k for k in adj[key] if not used[k]), None)
        return line

    # open chains first (start where a key has one segment), then loops
    for key, lst in adj.items():
        if len(lst) == 1 and not used[lst[0]]:
            chains.append(walk(key, lst[0]))
    for idx in range(len(segs)):
        if not used[idx]:
            chains.append(walk(segs[idx][0], idx))
    return chains


class _Body:
    """A see-through (or opaque) solid: patches + flat faces, drawn as one group."""

    def __init__(self, patches=(), faces=(), edges=(), rgb=_RGB["wsnavy"], opacity=0.3,
                 hidden="dashed", silhouettes=True, edge_rgb=None, width=0.75):
        self.patches = list(patches)
        self.faces = list(faces)      # flat polygons (lists of 3-D points)
        self.edges = list(edges)      # polylines always drawn (rims, ridges, box edges)
        self.rgb, self.opacity, self.hidden = rgb, opacity, hidden
        self.silhouettes, self.edge_rgb, self.width = silhouettes, edge_rgb, width

    def all_polys(self, max_cells=None):
        for p in self.patches:
            yield from p.quads(max_cells)
        yield from self.faces


def _circle(center, e1, e2, r, n=96):
    return [_add(center, _add(_mul(e1, r * math.cos(2 * math.pi * k / n)),
                              _mul(e2, r * math.sin(2 * math.pi * k / n)))) for k in range(n + 1)]


def _ring_grid(center_fn, e1, e2, radii_fn, n_theta, n_along):
    """rows = theta (wrapping), cols = samples along; center_fn(s), radii_fn(s) for s in 0..1."""
    grid = []
    for k in range(n_theta):
        th = 2 * math.pi * k / n_theta
        c, s_ = math.cos(th), math.sin(th)
        row = []
        for j in range(n_along):
            s = j / (n_along - 1)
            r = radii_fn(s)
            row.append(_add(center_fn(s), _add(_mul(e1, r * c), _mul(e2, r * s_))))
        grid.append(row)
    return grid


def body_tube(c0, c1, r_out, r_in=0.0, r_out1=None, r_in1=None, n=48, **kw):
    """Cylinder / disk (r_in = 0), washer or shell (r_in > 0), cone (r_out1 = 0), frustum.
    c0, c1: centers of the two ends; radii at c0 (r_out, r_in) and at c1 (r_out1, r_in1)."""
    r_out1 = r_out if r_out1 is None else r_out1
    r_in1 = r_in if r_in1 is None else r_in1
    axis = _sub(c1, c0)
    if _norm(axis) < 1e-12:
        raise _E("the two end points are the same point")
    e1, e2 = _perp_basis(axis)

    def center(s):
        return _lerp(c0, c1, s)
    patches = [_Patch(_ring_grid(center, e1, e2, lambda s: r_out + (r_out1 - r_out) * s, n, 2), wrap_u=True)]
    if max(r_in, r_in1) > 1e-9:
        patches.append(_Patch(_ring_grid(center, e1, e2, lambda s: r_in + (r_in1 - r_in) * s, n, 2), wrap_u=True))
    edges = []
    for c, ro, ri in ((c0, r_out, r_in), (c1, r_out1, r_in1)):
        if ro - ri > 1e-9:  # an end face (disk or annulus)
            patches.append(_Patch(_ring_grid(lambda s, c=c: c, e1, e2,
                                             lambda s, ro=ro, ri=ri: ri + (ro - ri) * s, n, 2), wrap_u=True))
        for r in (ro, ri):
            if r > 1e-9:
                edges.append(_circle(c, e1, e2, r))
    return _Body(patches=patches, edges=edges, **kw)


def body_sphere(c, r, n=40, **kw):
    grid = []
    for k in range(n):
        th = 2 * math.pi * k / n
        row = []
        for j in range(n // 2 + 1):
            ph = math.pi * j / (n // 2)
            row.append((c[0] + r * math.sin(ph) * math.cos(th), c[1] + r * math.sin(ph) * math.sin(th),
                        c[2] + r * math.cos(ph)))
        grid.append(row)
    return _Body(patches=[_Patch(grid, wrap_u=True)], **kw)


def body_box(p0, p1, **kw):
    xs, ys, zs = (p0[0], p1[0]), (p0[1], p1[1]), (p0[2], p1[2])
    V = {(i, j, k): (xs[i], ys[j], zs[k]) for i in (0, 1) for j in (0, 1) for k in (0, 1)}
    faces = [[V[0, 0, 0], V[1, 0, 0], V[1, 1, 0], V[0, 1, 0]], [V[0, 0, 1], V[1, 0, 1], V[1, 1, 1], V[0, 1, 1]],
             [V[0, 0, 0], V[1, 0, 0], V[1, 0, 1], V[0, 0, 1]], [V[0, 1, 0], V[1, 1, 0], V[1, 1, 1], V[0, 1, 1]],
             [V[0, 0, 0], V[0, 1, 0], V[0, 1, 1], V[0, 0, 1]], [V[1, 0, 0], V[1, 1, 0], V[1, 1, 1], V[1, 0, 1]]]
    edges = []
    for a in V:
        for axis in range(3):
            if a[axis] == 0:
                b = list(a)
                b[axis] = 1
                edges.append([V[a], V[tuple(b)]])
    return _Body(faces=faces, edges=edges, silhouettes=False, **kw)


def body_polygon(pts, **kw):
    return _Body(faces=[pts], edges=[pts + [pts[0]]], silhouettes=False, **kw)


# =====================================================================
# Scene: depth-sorted faces, hidden-line tests, TikZ output
# =====================================================================

class _Occluder:
    """Triangles in screen space, bucketed, for 'is this point behind something?'.

    A point counts as hidden when a triangle covers it and lies in front of it by more
    than eps plus margin x the triangle's depth slope. Near a silhouette the surface is
    edge-on, its slope is huge, and the point on the outline is not hidden by its own
    neighbours; a point really behind the body is hidden by a gentle front face."""

    def __init__(self, tris, bbox, margin, eps):
        self.margin, self.eps = margin, eps
        x0, y0, x1, y1 = bbox
        self.n = 56
        self.x0, self.y0 = x0, y0
        self.cw = max((x1 - x0) / self.n, 1e-12)
        self.ch = max((y1 - y0) / self.n, 1e-12)
        self.cells = {}
        for t in tris:
            (ax, ay, ad), (bx, by, bd), (cx, cy, cd) = t
            area = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay)
            if abs(area) < 1e-14:
                continue
            # depth = ad + gx (x - ax) + gy (y - ay)
            gx = ((bd - ad) * (cy - ay) - (cd - ad) * (by - ay)) / area
            gy = ((cd - ad) * (bx - ax) - (bd - ad) * (cx - ax)) / area
            slack = self.eps + self.margin * math.hypot(gx, gy)
            rec = (t, area, slack)
            for i in range(self._ix(min(ax, bx, cx)), self._ix(max(ax, bx, cx)) + 1):
                for j in range(self._iy(min(ay, by, cy)), self._iy(max(ay, by, cy)) + 1):
                    self.cells.setdefault((i, j), []).append(rec)

    def _ix(self, x):
        return min(self.n - 1, max(0, int((x - self.x0) / self.cw)))

    def _iy(self, y):
        return min(self.n - 1, max(0, int((y - self.y0) / self.ch)))

    def hidden(self, p):
        px, py, pd = p
        for (a, b, c), area, slack in self.cells.get((self._ix(px), self._iy(py)), ()):
            wa = ((c[0] - b[0]) * (py - b[1]) - (px - b[0]) * (c[1] - b[1])) / area
            if wa < -1e-9:
                continue
            wb = ((a[0] - c[0]) * (py - c[1]) - (px - c[0]) * (a[1] - c[1])) / area
            if wb < -1e-9:
                continue
            wc = 1.0 - wa - wb
            if wc < -1e-9:
                continue
            if wa * a[2] + wb * b[2] + wc * c[2] > pd + slack:
                return True
        return False


class _Scene:
    def __init__(self, cam, to_disp=lambda p: p):
        self.cam = cam
        self.to_disp = to_disp           # world -> display coordinates (aspect scaling)
        self.bodies = []                 # (layer, body, gid)
        self.surfaces = []               # (layer, faces=[(pts, rgb, stroke_rgb)], opacity, gid)
        self.decals = []                 # (layer, pts, rgb, opacity, edge_rgb)
        self.lines = []                  # dict(layer, pts, rgb, width, dash, hidden, occ, arrow)
        self.marks = []                  # dict(layer, kind, p, ...)
        self._gid = 0

    def gid(self):
        self._gid += 1
        return self._gid

    # -- adding things (world coordinates) --------------------------------------------
    def add_body(self, body, layer=1):
        g = self.gid()
        self.bodies.append((layer, body, g))
        return g

    def add_surface(self, faces, layer=1, opacity=1.0):
        g = self.gid()
        self.surfaces.append((layer, faces, opacity, g))
        return g

    def add_decal(self, pts, rgb, opacity=0.3, edge_rgb=None, layer=2):
        self.decals.append((layer, pts, rgb, opacity, edge_rgb))

    def add_line(self, pts, rgb=_INK, width=0.8, dash="solid", hidden="dashed", occ="layer",
                 layer=1, arrow=False):
        if len(pts) >= 2:
            self.lines.append(dict(layer=layer, pts=pts, rgb=rgb, width=width, dash=dash,
                                   hidden=hidden, occ=occ, arrow=arrow))

    def add_dot(self, p, rgb=(0, 0, 0), layer=9, open_=False):
        self.marks.append(dict(layer=layer, kind="dot", p=p, rgb=rgb, open=open_))

    def add_label(self, p, text, rgb=(0, 0, 0), anchor="center", layer=9, bg=True, font=r"\small",
                  shift=(0.0, 0.0)):
        self.marks.append(dict(layer=layer, kind="label", p=p, text=text, rgb=rgb, anchor=anchor,
                               bg=bg, font=font, shift=shift))

    def add_tick(self, p, direction, text, layer=9, side=1.0):
        """A small tick mark at p across the screen direction of `direction` (a world vector),
        labeled on one side."""
        self.marks.append(dict(layer=layer, kind="tick", p=p, dir=direction, text=text, side=side))

    def add_raw(self, fn, layer=9):
        """fn(proj2d) -> TikZ, for things laid out in screen space after scaling."""
        self.marks.append(dict(layer=layer, kind="raw", fn=fn))

    # -- output -----------------------------------------------------------------------
    def render(self, width_in: float, max_h_ratio: float = 1.15, title: str | None = None) -> str:
        cam, D = self.cam, self.to_disp

        def P(p):
            return cam.proj(D(p))

        # project everything once
        polys = []      # (layer, gid, screen pts, rgb, stroke, None, depth) — what gets drawn
        occ_polys = []  # (layer, gid, screen pts) — what hides lines
        for layer, body, g in self.bodies:
            for pts in body.all_polys():
                occ_polys.append((layer, g, [P(p) for p in pts]))
            for pts in body.all_polys(max_cells=20):
                dp = [D(p) for p in pts]
                sp = [cam.proj(p) for p in dp]
                n = _newell(dp)
                if _norm(n) < 1e-18:
                    continue
                n = _unit(n)
                if _dot(n, cam.d) < 0:
                    n = _mul(n, -1)
                lam = round(max(0.0, _dot(n, cam.light)) * 10) / 10  # few shades -> long runs
                rgb = _mix(body.rgb, (1, 1, 1), 0.22 + 0.48 * lam)
                polys.append((layer, g, sp, rgb, None, None, sum(q[2] for q in sp) / len(sp)))
        for layer, faces, opacity, g in self.surfaces:
            for pts, rgb, stroke in faces:
                sp = [P(p) for p in pts]
                polys.append((layer, g, sp, rgb, stroke, None, sum(q[2] for q in sp) / len(sp)))
                occ_polys.append((layer, g, sp))
        all_pts = [q for poly in polys for q in poly[2]]
        decals = [(layer, [P(p) for p in pts], rgb, op, er) for layer, pts, rgb, op, er in self.decals]
        all_pts += [q for d in decals for q in d[1]]
        lines = []
        for ln in self.lines:
            sp = [P(p) for p in ln["pts"]]
            lines.append({**ln, "sp": sp, "wp": [D(p) for p in ln["pts"]]})
            all_pts += sp
        for mk in self.marks:
            if "p" in mk:
                mk["sp"] = P(mk["p"])
                all_pts.append(mk["sp"])
        if not all_pts:
            raise _E("the block has nothing to draw")
        x0 = min(p[0] for p in all_pts)
        x1 = max(p[0] for p in all_pts)
        y0 = min(p[1] for p in all_pts)
        y1 = max(p[1] for p in all_pts)
        span = max(x1 - x0, y1 - y0, 1e-9)
        k = width_in / max(x1 - x0, 1e-9)
        if (y1 - y0) * k > max_h_ratio * width_in:
            k = max_h_ratio * width_in / (y1 - y0)
        self._k, self._x0, self._y0 = k, x0, y0

        def xy(sp):
            return f"({(sp[0] - x0) * k:.3f},{(sp[1] - y0) * k:.3f})"

        colors = {}

        def cname(rgb):
            key = tuple(round(min(1, max(0, c)), 3) for c in rgb)
            if key not in colors:
                colors[key] = f"wsc{len(colors) + 1}"
            return colors[key]

        # visibility helpers
        bbox = (x0, y0, x1, y1)
        occ_cache = {}

        def occluder(key):
            if key not in occ_cache:
                tris = []
                for layer, g, sp in occ_polys:
                    if (key[0] == "layer" and layer == key[1]) or (key[0] == "gids" and g in key[1]):
                        for i in range(1, len(sp) - 1):
                            tris.append((sp[0], sp[i], sp[i + 1]))
                occ_cache[key] = _Occluder(tris, bbox, margin=0.006 * span, eps=0.004 * span)
            return occ_cache[key]

        # edges/silhouettes of bodies become lines
        for layer, body, g in self.bodies:
            erg = body.edge_rgb or _mix(body.rgb, (0, 0, 0), 0.15)
            hid = "omit" if body.opacity >= 0.999 else body.hidden
            occ = ("gids", frozenset([g]))
            shapes = [[D(p) for p in e] for e in body.edges]
            if body.silhouettes:
                for patch in body.patches:
                    dpatch = _Patch([[D(p) for p in row] for row in patch.grid], patch.wrap_u, patch.wrap_v)
                    shapes += dpatch.silhouettes(cam.d)
            for wp in shapes:
                if len(wp) >= 2:
                    lines.append(dict(layer=layer, wp=wp, sp=[cam.proj(p) for p in wp], rgb=erg,
                                      width=body.width, dash="solid", hidden=hid, occ=occ, arrow=False))

        out = []
        out.append("\\begin{tikzpicture}[x=1in, y=1in, baseline=(current bounding box.north), "
                   "line cap=round, line join=round]")
        body_tex = []
        for layer in sorted({p[0] for p in polys} | {d[0] for d in decals} | {ln["layer"] for ln in lines}
                            | {m["layer"] for m in self.marks}):
            # faces: groups (bodies / see-through surfaces) sort as units; single faces one by one
            units = {}
            for poly in polys:
                if poly[0] != layer:
                    continue
                units.setdefault(poly[1], []).append(poly)
            group_op = {g: b.opacity for _, b, g in self.bodies}
            group_op.update({g: op for _, _, op, g in self.surfaces})
            sortable = []
            for g, ps in units.items():
                op = group_op.get(g, 1.0)
                is_body = any(gg == g for _, _, gg in self.bodies)
                if is_body or op < 0.999:
                    sortable.append((sum(p[6] for p in ps) / len(ps), "group", g, ps, op))
                else:
                    sortable += [(p[6], "face", g, [p], 1.0) for p in ps]
            sortable.sort(key=lambda u: u[0])
            for _, kind, g, ps, op in sortable:
                ps = sorted(ps, key=lambda p: p[6])
                if kind == "group" and len(ps) > 40:
                    d0, d1 = ps[0][6], ps[-1][6]
                    nb = 40

                    def band(p):
                        return min(nb - 1, int((p[6] - d0) / ((d1 - d0) or 1) * nb))
                    ps = sorted(ps, key=lambda p: (band(p), p[3]))
                tex = []
                run_style, run_paths = None, []

                def flush():
                    if run_paths:
                        tex.append(f"{run_style} {' '.join(run_paths)};")
                for _, _, sp, rgb, stroke, _, _ in ps:
                    if stroke is None:
                        style = f"\\filldraw[{cname(rgb)}, line width=0.15pt]"
                    elif stroke == rgb:
                        style = f"\\filldraw[fill={cname(rgb)}, draw={cname(rgb)}, line width=0.15pt]"
                    else:
                        style = f"\\filldraw[fill={cname(rgb)}, draw={cname(stroke)}, line width=0.3pt]"
                    if style != run_style:  # consecutive faces of one color share a path
                        flush()
                        run_style, run_paths = style, []
                    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(sp, sp[1:] + sp[:1]))
                    if area < 0:  # one winding direction, so faces merged into one path never cancel
                        sp = sp[::-1]
                    run_paths.append(" -- ".join(xy(q) for q in sp) + " -- cycle")
                flush()
                if kind == "group":
                    body_tex.append(f"\\begin{{scope}}[transparency group, opacity={op:.2f}]")
                    body_tex += tex
                    body_tex.append("\\end{scope}")
                else:
                    body_tex += tex
            for dl, sp, rgb, op, er in decals:
                if dl != layer:
                    continue
                path = " -- ".join(xy(q) for q in sp) + " -- cycle"
                body_tex.append(f"\\fill[{cname(rgb)}, fill opacity={op:.2f}] {path};")
                if er is not None:
                    body_tex.append(f"\\draw[{cname(er)}, line width=0.8pt] {path};")
            for ln in lines:
                if ln["layer"] != layer:
                    continue
                body_tex += self._line_tex(ln, xy, cname, occluder, span)
            for mk in self.marks:
                if mk["layer"] != layer:
                    continue
                body_tex.append(self._mark_tex(mk, xy, cname, k))
        defs = [f"\\definecolor{{{n}}}{{rgb}}{{{c[0]},{c[1]},{c[2]}}}" for c, n in colors.items()]
        out += defs + [t for t in body_tex if t]
        if title:
            out.append(f"\\node[anchor=south, font=\\small\\bfseries, text=wsnavy] at "
                       f"({(x1 - x0) * k / 2:.3f},{(y1 - y0) * k + 0.08:.3f}) {{{wg.inline_format(title)}}};")
        out.append("\\end{tikzpicture}")
        return "\n".join(out)

    def _line_tex(self, ln, xy, cname, occluder, span):
        wp, sp = ln["wp"], ln["sp"]
        # resample so every piece is short on screen
        step = 0.012 * span
        pts_w, pts_s = [wp[0]], [sp[0]]
        for i in range(1, len(sp)):
            a, b = sp[i - 1], sp[i]
            n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / step))
            for t in range(1, n + 1):
                pts_s.append(tuple(a[c] + (b[c] - a[c]) * t / n for c in range(3)))
                pts_w.append(_lerp(wp[i - 1], wp[i], t / n))
        if ln["occ"] is None or ln["hidden"] == "show":
            vis = [True] * len(pts_s)
        else:
            key = ("layer", ln["layer"]) if ln["occ"] == "layer" else ln["occ"]
            occ = occluder(key)
            vis = [not occ.hidden(p) for p in pts_s]
            for _ in range(2):  # drop one-sample flickers
                for i in range(1, len(vis) - 1):
                    if vis[i - 1] == vis[i + 1] != vis[i]:
                        vis[i] = vis[i - 1]
        runs = []  # (visible, [screen pts])
        for i, p in enumerate(pts_s):
            if not runs or runs[-1][0] != vis[i]:
                start = [pts_s[i - 1]] if runs else []
                runs.append((vis[i], start + [p]))
            else:
                runs[-1][1].append(p)
        tex = []
        col = cname(ln["rgb"])
        w = ln["width"]
        dash = {"dashed": ", dash pattern=on 3.5pt off 2.2pt",
                "dotted": ", dash pattern=on 0.8pt off 2pt"}.get(ln["dash"], "")
        for idx, (visible, pts) in enumerate(runs):
            if len(pts) < 2:
                continue
            tip = ""
            if ln["arrow"] and idx == len(runs) - 1:
                tip = ", -{Stealth[length=5pt, width=3.8pt]}"
            path = " -- ".join(xy(q) for q in _thin(pts))
            if visible:
                tex.append(f"\\draw[{col}, line width={w:.2f}pt{dash}{tip}] {path};")
            elif ln["hidden"] == "dashed":
                tex.append(f"\\draw[{col}!75!white, line width={max(0.35, 0.65 * w):.2f}pt, "
                           f"dash pattern=on 2.2pt off 1.8pt{tip}] {path};")
        return tex

    def _mark_tex(self, mk, xy, cname, k):
        if mk["kind"] == "dot":
            if mk["open"]:
                return (f"\\filldraw[fill=white, draw={cname(mk['rgb'])}, line width=0.9pt] "
                        f"{xy(mk['sp'])} circle[radius=2.1pt];")
            return f"\\fill[{cname(mk['rgb'])}] {xy(mk['sp'])} circle[radius=2.1pt];"
        if mk["kind"] == "label":
            bg = ", fill=white, fill opacity=0.85, text opacity=1" if mk["bg"] else ""
            sx, sy = mk["shift"]
            shift = f", xshift={sx:.1f}pt, yshift={sy:.1f}pt" if (sx or sy) else ""
            return (f"\\node[anchor={mk['anchor']}, font={mk['font']}, text={cname(mk['rgb'])}, "
                    f"inner sep=1.5pt{bg}{shift}] at {xy(mk['sp'])} {{{wg.inline_format(mk['text'])}}};")
        if mk["kind"] == "tick":
            D, cam = self.to_disp, self.cam
            a = cam.proj(D(mk["p"]))
            b = cam.proj(D(_add(mk["p"], mk["dir"])))
            dx, dy = b[0] - a[0], b[1] - a[1]
            ln = math.hypot(dx, dy) or 1.0
            nx, ny = -dy / ln * mk["side"], dx / ln * mk["side"]
            if ny > 0.2 or (abs(ny) <= 0.2 and nx > 0):  # numbers go below / to the left
                nx, ny = -nx, -ny
            t = 2.4 / 72.27
            x = (a[0] - self._x0) * k
            y = (a[1] - self._y0) * k
            tex = (f"\\draw[{cname(_INK)}, line width=0.5pt] ({x - nx * t:.3f},{y - ny * t:.3f}) -- "
                   f"({x + nx * t:.3f},{y + ny * t:.3f});")
            if mk["text"]:
                ang = math.degrees(math.atan2(ny, nx))
                anchor = _ANCHOR_FOR[int(round((ang % 360) / 45.0)) % 8]
                tex += (f"\n\\node[anchor={anchor}, font=\\scriptsize, inner sep=1pt, text={cname(_INK)}] at "
                        f"({x + nx * t * 1.6:.3f},{y + ny * t * 1.6:.3f}) {{{mk['text']}}};")
            return tex
        if mk["kind"] == "raw":
            return mk["fn"](lambda p: self._xy2(p))
        return ""

    def _xy2(self, p):
        sp = self.cam.proj(self.to_disp(p))
        return ((sp[0] - self._x0) * self._k, (sp[1] - self._y0) * self._k)


# the node anchor for a label set off from its point in direction k * 45 degrees
_ANCHOR_FOR = ["west", "south west", "south", "south east", "east", "north east", "north", "north west"]


def _thin(pts, eps=1e-7):
    """Drop points that sit on a straight line between their neighbours (smaller TeX)."""
    if len(pts) <= 2:
        return pts
    out = [pts[0]]
    for i in range(1, len(pts) - 1):
        a, b, c = out[-1], pts[i], pts[i + 1]
        cr = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(cr) > eps * 1e3 * (abs(c[0] - a[0]) + abs(c[1] - a[1]) + 1e-12):
            out.append(b)
    out.append(pts[-1])
    return out


# =====================================================================
# Axes
# =====================================================================

def _nice_step(lo, hi, target=5):
    """A 1-2-5 step that puts about `target` numbers on an axis."""
    raw = (hi - lo) / target
    if raw <= 0:
        return 1.0
    mag = 10 ** math.floor(math.log10(raw))
    for m in (1, 2, 5, 10):
        if m * mag >= raw * 0.999:
            return m * mag
    return 10 * mag


def _ticks_for(lo, hi, step):
    if step <= 0:
        return []
    first = math.ceil(lo / step - 1e-9)
    out = []
    v = first * step
    while v <= hi + 1e-9:
        if abs(v) > 1e-9:
            out.append(round(v, 10))
        v += step
    return out


def _fmt_tick(v):
    if abs(v - round(v)) < 1e-9:
        return f"${int(round(v))}$" if v >= 0 else f"$-{int(round(-v))}$"
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return f"${s}$" if v >= 0 else f"$-{s[1:]}$"


def _center_axes(scene, win, which="xyz", labels=None, numbers=True, steps=None, layer=1,
                 occ="layer", extend=0.12):
    """Arrowed axes through the origin (or the window edge when 0 is outside it)."""
    labels = labels or {"x": "$x$", "y": "$y$", "z": "$z$"}
    steps = steps or {}
    idx = {"x": 0, "y": 1, "z": 2}
    base = [min(max(0.0, win[a][0]), win[a][1]) for a in "xyz"]
    for a in which:
        i = idx[a]
        lo, hi = win[a]
        L = hi - lo
        p0, p1 = list(base), list(base)
        p0[i] = lo
        p1[i] = hi + extend * L
        scene.add_line([tuple(p0), tuple(p1)], rgb=_INK, width=0.7, hidden="dashed", occ=occ,
                       layer=layer, arrow=True)
        tip = list(base)
        tip[i] = hi + extend * L
        anchor = {"x": "north east", "y": "west", "z": "south"}[a]
        if labels.get(a):
            scene.add_label(tuple(tip), labels[a], rgb=_INK, anchor=anchor, bg=False)
        step = steps.get(a) or _nice_step(lo, hi)
        if numbers:
            for v in _ticks_for(lo, hi, step):
                q = list(base)
                q[i] = v
                d = [0.0, 0.0, 0.0]
                d[i] = 1.0
                scene.add_tick(tuple(q), tuple(d), _fmt_tick(v))


# =====================================================================
# [graph3d]
# =====================================================================

_SET3_RE = re.compile(
    r"^(x|y|z|view|size|title|axes|axis|numbers|step|xstep|ystep|zstep|xlabel|ylabel|zlabel|"
    r"samples|aspect)\s*:\s*(.*)$", re.IGNORECASE)
_SHAPE3_RE = re.compile(
    r"^(open\s+point|points?|segment|vector|polygon|text|box|cube|prism|sphere|ball|cylinder|disk|"
    r"cone|frustum|washer|shell|ring|tube|plane|curve|surface)\b\s*(.*)$", re.IGNORECASE)


def _size(val: str) -> float:
    low = val.strip().lower()
    if low in wg._SIZE_IN:
        return {"small": 1.9, "medium": 3.0, "large": 4.2}[low]
    m = re.match(r"^([\d.]+)\s*(in|cm)?$", low)
    if not m:
        raise _E("size: use small, medium, large, or e.g. 3.5in")
    return float(m.group(1)) / (2.54 if m.group(2) == "cm" else 1)


def _view(val: str):
    parts = [p for p in re.split(r"[,\s]+", val.strip()) if p]
    if len(parts) != 2:
        raise _E("view: give two angles, turn then tilt, e.g. view: 35, 25")
    return _const(parts[0]), _const(parts[1])


def _scan3(s: str):
    """'A(1, 2, 3) to B (0,0,1)' -> [('A', (1,2,3)), ('B', (0,0,1))], leftover words."""
    coords, words, name, i = [], [], None, 0
    while i < len(s):
        c = s[i]
        if c.isspace() or c == ",":
            i += 1
            continue
        if c == "(":
            j = wg._match_paren(s, i)
            parts = wg._split_top(s[i + 1:j], ",")
            if len(parts) != 3:
                raise _E(f"expected a 3-D point like (1, 2, 3), got '{s[i:j + 1]}'")
            coords.append((name, tuple(_const(p) for p in parts)))
            name, i = None, j + 1
            continue
        m = re.match(r"\$[^$]*\$|[A-Za-z][A-Za-z0-9_']*", s[i:])
        if m:
            if name:
                words.append(name)
            w = m.group()
            name = None if w.lower() in wg._FILLER | {"radius", "radii", "center", "apex", "base"} else w
            if w.lower() in ("radius", "radii"):
                words.append(w.lower())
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


def _radii(rest: str, n: int, what: str):
    m = re.search(r"\bradi(?:us|i)\s*[:=]?\s*(.+)$", rest, re.IGNORECASE)
    if not m:
        raise _E(f"{what} needs {'a radius' if n == 1 else 'two radii'}, e.g. "
                 + ("radius 2" if n == 1 else "radii 1, 2"))
    vals = [_const(v) for v in wg._split_top(m.group(1), ",") if v.strip()]
    if len(vals) != n or any(v < 0 for v in vals):
        raise _E(f"{what} needs {n} non-negative radi{'us' if n == 1 else 'i'}")
    return vals, rest[:m.start()]


def parse_graph3d(lines):
    g = {"x": None, "y": None, "z": None, "view": None, "size": 3.0, "title": None, "axes": None,
         "numbers": True, "steps": {}, "labels": {"x": "$x$", "y": "$y$", "z": "$z$"},
         "samples": 24, "aspect": None, "items": []}
    for raw in lines:
        line = raw.strip()
        if not line:
            continue
        try:
            sm = _SET3_RE.match(line)
            if sm:
                key, val = sm.group(1).lower(), sm.group(2).strip()
                if key in ("x", "y", "z"):
                    g[key] = wg._parse_range(val, key)
                elif key == "view":
                    g["view"] = _view(val)
                elif key == "size":
                    g["size"] = _size(val)
                elif key == "title":
                    g["title"] = val
                elif key in ("axes", "axis"):
                    low = val.lower()
                    if low in ("on", "yes", "center", "centre", "origin"):
                        g["axes"] = "center"
                    elif low in ("box", "frame", "boxed"):
                        g["axes"] = "box"
                    elif low in ("off", "no", "none", "hide"):
                        g["axes"] = "off"
                    else:
                        raise _E("axes: use center, box or off")
                elif key == "numbers":
                    g["numbers"] = wg._on_off(val, key)
                elif key.endswith("step"):
                    v = _const(val)
                    if v <= 0:
                        raise _E("step must be positive")
                    for a in ("xyz" if key == "step" else key[0]):
                        g["steps"][a] = v
                elif key.endswith("label"):
                    g["labels"][key[0]] = None if val.lower() in ("none", "off", "") else val
                elif key == "samples":
                    n = int(_const(val))
                    if not 4 <= n <= 60:
                        raise _E("samples: use 4 to 60")
                    g["samples"] = n
                elif key == "aspect":
                    low = val.lower()
                    if low not in ("equal", "auto", "true", "fit"):
                        raise _E("aspect: use equal or auto")
                    g["aspect"] = "equal" if low in ("equal", "true") else "auto"
                continue
            g["items"].append(_parse_item3(line))
        except wg.WorksheetError as e:
            raise _E(f"[graph3d] line '{line}': {e}") from None
    return g


def _parse_item3(line):
    body, opts = _split_opts3(line)
    item = {"opts": opts, "src": line}
    m = re.match(r"^z\s*=\s*(.+)$", body)
    if m:
        expr = re.split(r"\s+for\s+", m.group(1), maxsplit=1)
        item.update(kind="zsurf", f=compile_vars(expr[0], ("x", "y")), dom=None, polar=False)
        if len(expr) == 2:
            dom = expr[1]
            if re.search(r"\br\b", dom):
                item["dom"] = _parse_bounds(dom, ("r", "theta"), {"r": "0"})
                item["polar"] = True
                if item["dom"][0][0] != "r":
                    raise _E("give r's range first: for r <= 2 (and then 0 <= theta <= pi)")
            else:
                item["dom"] = _parse_bounds(dom, ("x", "y"))
        return item
    shp = _SHAPE3_RE.match(body)
    if not shp:
        raise _E("expected a setting (x: -3 to 3, view: 35, 25), a surface (z = x^2 + y^2), or "
                 "curve / surface / point / segment / vector / polygon / plane / box / sphere / "
                 "cylinder / cone / frustum / washer / text")
    kind = re.sub(r"\s+", " ", shp.group(1).lower())
    kind = {"cube": "box", "prism": "box", "ball": "sphere", "disk": "cylinder", "shell": "washer",
            "ring": "washer", "tube": "washer"}.get(kind, kind)
    rest = shp.group(2)
    item["kind"] = kind
    if kind in ("curve", "surface"):
        m = re.match(r"^\((.*)\)\s+for\s+(.+)$", rest.strip())
        if not m:
            raise _E(f"{kind} looks like: " + ("curve (cos t, sin t, t/4) for 0 <= t <= 4pi" if kind == "curve"
                     else "surface (u cos v, u sin v, u) for 0 <= u <= 2, 0 <= v <= 2pi"))
        comps = wg._split_top(m.group(1), ",")
        if len(comps) != 3:
            raise _E(f"{kind} needs three coordinates (x, y, z)")
        names = ("t",) if kind == "curve" else ("u", "v")
        item["fns"] = [compile_vars(c, names) for c in comps]
        item["dom"] = _parse_bounds(m.group(2), names)
        if len(item["dom"]) != len(names):
            raise _E(f"{kind} needs a range for {' and '.join(names)}")
        if [d[0] for d in item["dom"]] != list(names):
            item["dom"].sort(key=lambda d: names.index(d[0]))
        return item
    if kind == "plane":
        m = re.match(r"^([xyz])\s*=\s*(.+)$", rest.strip())
        if not m:
            raise _E("plane looks like: plane z = 2, plane x = 1, or plane y = -1")
        item.update(axis=m.group(1), c=_const(m.group(2)))
        return item
    if kind == "text":
        coords, _ = _scan3(rest)
        if len(coords) != 1:
            raise _E("text looks like: text (1, 2, 3) Some words")
        item["coords"] = coords
        item["text"] = re.sub(r"^\s*[A-Za-z]?\s*\([^)]*\)\s*:?\s*", "", rest, count=1).strip().strip("\"'")
        if not item["text"]:
            raise _E("text needs something to write")
        return item
    radii = None
    if kind in ("sphere", "cylinder", "cone"):
        radii, rest = _radii(rest, 1, kind)
    elif kind in ("frustum", "washer"):
        radii, rest = _radii(rest, 2, kind)
    coords, words = _scan3(rest)
    need = {"point": 1, "open point": 1, "points": 1, "segment": 2, "vector": 1, "polygon": 3,
            "box": 2, "sphere": 1, "cylinder": 2, "cone": 2, "frustum": 2, "washer": 2}[kind]
    exact = kind not in ("points", "polygon", "vector")
    if len(coords) < need or (exact and len(coords) > need) or (kind == "vector" and len(coords) > 2):
        raise _E(f"'{kind}' takes {need} point(s), found {len(coords)}")
    if words:
        raise _E(f"didn't understand '{' '.join(words)}'")
    item.update(coords=coords, radii=radii)
    return item


def _sample_range(lo, hi, n):
    return [lo + (hi - lo) * k / n for k in range(n + 1)]


def _clip_z(poly, zlo, zhi):
    """Sutherland–Hodgman clip of a 3-D polygon to zlo <= z <= zhi."""
    def clip(pts, inside, cut):
        out = []
        for i, cur in enumerate(pts):
            prev = pts[i - 1]
            if inside(cur):
                if not inside(prev):
                    out.append(cut(prev, cur))
                out.append(cur)
            elif inside(prev):
                out.append(cut(prev, cur))
        return out

    def cut_at(zc):
        def f(a, b):
            t = (zc - a[2]) / (b[2] - a[2])
            return _lerp(a, b, t)
        return f
    pts = clip(poly, lambda p: p[2] >= zlo, cut_at(zlo))
    if len(pts) >= 3:
        pts = clip(pts, lambda p: p[2] <= zhi, cut_at(zhi))
    return pts if len(pts) >= 3 else None


def _zsurf_grid(it, win, n):
    f = it["f"]
    if it["polar"]:
        (_, rlo, rhi), *rest = it["dom"]
        tlo, thi = (rest[0][1], rest[0][2]) if rest else (lambda *a: 0.0, lambda *a: 2 * math.pi)
        r0, r1 = rlo(), rhi()
        t0, t1 = tlo(), thi()
        if r0 is None or r1 is None or t0 is None or t1 is None or not r0 < r1 or not t0 < t1:
            raise _E(f"'{it['src']}': the r / theta range is empty")
        full = abs((t1 - t0) - 2 * math.pi) < 1e-9
        grid = []
        for th in _sample_range(t0, t1, 2 * n):
            row = []
            for r in _sample_range(r0, r1, n):
                x, y = r * math.cos(th), r * math.sin(th)
                z = f(x, y)
                row.append(None if z is None else (x, y, z))
            grid.append(row)
        return grid, full
    dom = list(it["dom"] or [])
    for v in ("x", "y"):  # a variable without a range spans the window
        if v not in [d[0] for d in dom]:
            dom.append((v, lambda *a, v=v: win[v][0], lambda *a, v=v: win[v][1]))
    first, second = dom[0], dom[1]
    a0, a1 = first[1](), first[2]()
    if a0 is None or a1 is None or not a0 < a1:
        raise _E(f"'{it['src']}': the {first[0]} range is empty")
    grid = []
    for a in _sample_range(a0, a1, n):
        b0, b1 = second[1](a), second[2](a)
        row = []
        for t in range(n + 1):
            if b0 is None or b1 is None:
                row.append(None)
                continue
            b = b0 + (b1 - b0) * t / n
            x, y = (a, b) if first[0] == "x" else (b, a)
            z = f(x, y)
            row.append(None if z is None else (x, y, z))
        grid.append(row)
    return grid, False


def _param_grid(it, n):
    fx, fy, fz = it["fns"]
    (_, ulo, uhi), (_, vlo, vhi) = it["dom"]
    u0, u1 = ulo(), uhi()
    if u0 is None or u1 is None or not u0 < u1:
        raise _E("the u range is empty")
    grid = []
    for u in _sample_range(u0, u1, n):
        v0, v1 = vlo(u), vhi(u)
        row = []
        for v in (_sample_range(v0, v1, n) if v0 is not None and v1 is not None else [None] * (n + 1)):
            if v is None:
                row.append(None)
                continue
            p = (fx(u, v), fy(u, v), fz(u, v))
            row.append(None if None in p else p)
        grid.append(row)
    return grid


def _surface_faces(grid, zwin, opts, color, wrap=False):
    zlo, zhi = zwin
    faces = []
    nu = len(grid)
    for i in range(nu if wrap else nu - 1):
        i1 = (i + 1) % nu
        for j in range(len(grid[0]) - 1):
            q = [grid[i][j], grid[i1][j], grid[i1][j + 1], grid[i][j + 1]]
            if any(p is None for p in q):
                continue
            poly = _clip_z(q, zlo, zhi)
            if poly:
                faces.append(poly)
    out = []
    for poly in faces:
        zc = sum(p[2] for p in poly) / len(poly)
        if color:
            rgb = _RGB.get(color, _RGB["wsnavy"])
            rgb = _mix(rgb, (1, 1, 1), 0.25 + 0.45 * ((zc - zlo) / ((zhi - zlo) or 1)))
        else:
            rgb = _cmap((zc - zlo) / ((zhi - zlo) or 1))
        if opts.get("wire"):
            out.append((poly, (1, 1, 1), _mix(rgb, (0, 0, 0), 0.25)))
        elif opts.get("nomesh"):
            out.append((poly, rgb, rgb))
        else:
            out.append((poly, rgb, _mix(rgb, (0, 0, 0), 0.5)))
    return out


def render_graph3d(lines) -> str:
    g = parse_graph3d(lines)
    items = g["items"]
    try:
        return _render_graph3d(g, items)
    except wg.WorksheetError as e:
        msg = str(e)
        raise _E(msg if msg.startswith("[graph3d]") else f"[graph3d]: {msg}") from None


def _render_graph3d(g, items):
    n = g["samples"]
    xw = g["x"] or (-3.0, 3.0)
    yw = g["y"] or (-3.0, 3.0)
    win = {"x": xw, "y": yw, "z": g["z"] or (-3.0, 3.0)}
    # an automatic z window fits the surfaces
    if g["z"] is None:
        zs = []
        for it in items:
            if it["kind"] == "zsurf":
                grid, _ = _zsurf_grid(it, win, 16)
                zs += [p[2] for row in grid for p in row if p is not None]
            elif it["kind"] == "surface":
                zs += [p[2] for row in _param_grid(it, 16) for p in row if p is not None]
        if zs:
            lo, hi = min(zs), max(zs)
            if hi - lo < 1e-9:
                lo, hi = lo - 1, hi + 1
            step = _nice_step(lo, hi)
            lo, hi = math.floor(lo / step + 1e-6) * step, math.ceil(hi / step - 1e-6) * step
            win["z"] = (min(lo, 0.0), max(hi, 0.0)) if g["axes"] != "box" else (lo, hi)
    has_surface = any(it["kind"] in ("zsurf", "surface") for it in items)
    axes = g["axes"] or ("box" if has_surface else "center")
    spans = [win[a][1] - win[a][0] for a in "xyz"]
    # true proportions unless one span dwarfs another (a box frame squares up sooner)
    aspect = g["aspect"] or ("equal" if max(spans) / min(spans) <= (1.6 if axes == "box" else 2.5) else "auto")
    if aspect == "equal":
        kk = 2.0 / max(spans)
        scale = (kk, kk, kk)
    else:
        scale = (2.0 / spans[0], 2.0 / spans[1], 1.5 / spans[2])
    cx = [(win[a][0] + win[a][1]) / 2 for a in "xyz"]

    def to_disp(p):
        return ((p[0] - cx[0]) * scale[0], (p[1] - cx[1]) * scale[1], (p[2] - cx[2]) * scale[2])
    turn, tilt = g["view"] or (35.0, 25.0)
    cam = _Camera(turn, tilt, "z")
    sc = _Scene(cam, to_disp)
    cycle = iter(wg._COLOR_CYCLE * 20)
    inside = lambda p: all(win[a][0] - 1e-9 <= p[i] <= win[a][1] + 1e-9 for i, a in enumerate("xyz"))  # noqa: E731

    for it in items:
        o, kind = it["opts"], it["kind"]
        if kind in ("point", "open point", "points", "text"):
            color = o.get("color", "black")
        else:
            color = o.get("color") or next(cycle)
        rgb = _RGB.get(color, _RGB["wsnavy"])
        width = {"thick": 1.6, "thin": 0.7}.get("thick" if o.get("thick") else "thin" if o.get("thin") else "", 1.1)
        dash = "dashed" if o.get("dashed") else "dotted" if o.get("dotted") else "solid"
        op_shape = 1.0 if o.get("opaque") else o.get("opacity", 0.3)
        body_kw = dict(rgb=rgb, opacity=op_shape, hidden="omit" if o.get("nohidden") else "dashed")
        if kind == "zsurf":
            grid, wrap = _zsurf_grid(it, win, n)
            faces = _surface_faces(grid, win["z"], o, o.get("color") if not o.get("colormap") else None, wrap)
            if not faces:
                raise _E(f"[graph3d] line '{it['src']}': nothing of this surface is inside the window")
            sc.add_surface(faces, opacity=o.get("opacity", 1.0))
            if o.get("label"):
                top = max((p for row in grid for p in row if p is not None and inside(p)),
                          key=lambda p: cam.proj(to_disp(p))[1], default=None)
                if top:
                    sc.add_label(top, o["label"], rgb=_mix(rgb, (0, 0, 0), 0.2), anchor="south west")
        elif kind == "surface":
            grid = _param_grid(it, n)
            wrap = all(r0 is not None and r1 is not None and _norm(_sub(r0, r1)) < 1e-6
                       for r0, r1 in zip(grid[0], grid[-1]))
            faces = _surface_faces(grid[:-1] if wrap else grid, win["z"], o,
                                   o.get("color") if not o.get("colormap") else None, wrap)
            if not faces:
                raise _E(f"[graph3d] line '{it['src']}': nothing of this surface is inside the window")
            sc.add_surface(faces, opacity=o.get("opacity", 1.0))
        elif kind == "curve":
            fx, fy, fz = it["fns"]
            (_, tlo, thi), = it["dom"]
            t0, t1 = tlo(), thi()
            if t0 is None or t1 is None or not t0 < t1:
                raise _E(f"[graph3d] line '{it['src']}': the t range is empty")
            run, runs = [], []
            for t in _sample_range(t0, t1, 400):
                p = (fx(t), fy(t), fz(t))
                if None in p or not inside(p):
                    if len(run) > 1:
                        runs.append(run)
                    run = []
                else:
                    run.append(p)
            if len(run) > 1:
                runs.append(run)
            if not runs:
                raise _E(f"[graph3d] line '{it['src']}': the curve is outside the window")
            for r in runs:
                sc.add_line(r, rgb=rgb, width=width, dash=dash)
            if o.get("label"):
                mid = runs[0][len(runs[0]) // 2]
                sc.add_label(mid, o["label"], rgb=rgb, anchor="south west")
        elif kind == "plane":
            a, c = it["axis"], it["c"]
            if not win[a][0] <= c <= win[a][1]:
                raise _E(f"[graph3d] line '{it['src']}': {a} = {c:g} is outside the window")
            u, v = [b for b in "xyz" if b != a]
            corners = []
            for uu, vv in ((0, 0), (1, 0), (1, 1), (0, 1)):
                p = {a: c, u: win[u][uu], v: win[v][vv]}
                corners.append((p["x"], p["y"], p["z"]))
            body_kw["opacity"] = 1.0 if o.get("opaque") else o.get("opacity", 0.22)
            sc.add_body(body_polygon(corners, **body_kw))
            if o.get("label"):
                sc.add_label(corners[2], o["label"], rgb=rgb, anchor="south west")
        elif kind in ("point", "open point", "points"):
            for name, p in it["coords"]:
                sc.add_dot(p, rgb=rgb, open_=kind == "open point")
                text = o.get("label") if kind != "points" else None
                text = text or (wg._point_name(name) if name else None)
                if text:
                    sc.add_label(p, text, rgb=(0, 0, 0), anchor="south west", bg=True)
                if o.get("guides"):
                    x, y, z = p
                    for seg in ([(x, y, 0.0), (x, y, z)], [(x, 0.0, 0.0), (x, y, 0.0)],
                                [(0.0, y, 0.0), (x, y, 0.0)]):
                        if _norm(_sub(seg[0], seg[1])) > 1e-9:
                            sc.add_line(seg, rgb=(0.35, 0.35, 0.4), width=0.55, dash="dashed", hidden="show")
        elif kind in ("segment", "vector"):
            pts = [p for _, p in it["coords"]]
            if kind == "vector" and len(pts) == 1:
                pts = [(0.0, 0.0, 0.0), pts[0]]
            sc.add_line(pts, rgb=rgb, width=width, dash=dash, arrow=kind == "vector")
            if kind == "segment":
                for p in pts:
                    sc.add_dot(p, rgb=rgb)
            for name, p in it["coords"]:
                if name:
                    sc.add_label(p, wg._point_name(name), anchor="south west", bg=True)
            if o.get("label"):
                sc.add_label(_lerp(pts[0], pts[-1], 0.55), o["label"], rgb=rgb, anchor="south east")
        elif kind == "polygon":
            pts = [p for _, p in it["coords"]]
            body_kw["opacity"] = 1.0 if o.get("opaque") else o.get("opacity", 0.25)
            sc.add_body(body_polygon(pts, **body_kw))
            for name, p in it["coords"]:
                if name:
                    sc.add_label(p, wg._point_name(name), anchor="south west", bg=True)
        elif kind == "text":
            _, p = it["coords"][0]
            sc.add_label(p, it["text"], rgb=rgb if "color" in o else (0, 0, 0), bg=False)
        else:  # shapes
            sc.add_body(_shape_body(kind, it, body_kw))
            if o.get("label"):
                sc.add_label(it["coords"][-1][1], o["label"], rgb=rgb, anchor="south west", bg=True)

    if axes == "center":
        _center_axes(sc, win, "xyz", labels=g["labels"], numbers=g["numbers"], steps=g["steps"])
    elif axes == "box":
        _box_axes(sc, win, cam, to_disp, g)
    return sc.render(g["size"], title=g["title"])


def _shape_body(kind, it, kw):
    c = [p for _, p in it["coords"]]
    r = it.get("radii")
    if kind == "box":
        (x0, y0, z0), (x1, y1, z1) = c
        return body_box((min(x0, x1), min(y0, y1), min(z0, z1)), (max(x0, x1), max(y0, y1), max(z0, z1)), **kw)
    if kind == "sphere":
        return body_sphere(c[0], r[0], **kw)
    if kind == "cylinder":
        return body_tube(c[0], c[1], r[0], **kw)
    if kind == "cone":
        return body_tube(c[0], c[1], r[0], r_out1=0.0, **kw)
    if kind == "frustum":
        return body_tube(c[0], c[1], r[0], r_out1=r[1], **kw)
    if kind == "washer":
        lo, hi = sorted(r)
        if hi <= 0:
            raise _E("washer: the outer radius must be positive")
        return body_tube(c[0], c[1], hi, r_in=lo, **kw)
    raise _E(f"unknown shape {kind}")


def _box_axes(sc, win, cam, to_disp, g):
    """pgfplots-style frame: back walls with light grid lines, numbered front edges."""
    lo = [win[a][0] for a in "xyz"]
    hi = [win[a][1] for a in "xyz"]
    d = cam.d
    # the back wall on each axis is the one whose outward normal faces away from the eye
    back = [hi[i] if d[i] < 0 else lo[i] for i in range(3)]
    front = [lo[i] if d[i] < 0 else hi[i] for i in range(3)]
    steps = {a: g["steps"].get(a) or _nice_step(win[a][0], win[a][1]) for a in "xyz"}
    grid_rgb, frame_rgb = (0.86, 0.86, 0.88), (0.55, 0.55, 0.6)

    def P(i, v, j, w, kk, u):
        p = [0.0, 0.0, 0.0]
        p[i], p[j], p[kk] = v, w, u
        return tuple(p)

    def ticks(a):
        out = [round(t, 10) for t in _ticks_for(win[a][0], win[a][1], steps[a])]
        if win[a][0] <= 0 <= win[a][1]:
            out.append(0.0)
        return sorted(set(out))
    # walls: x = back[0] (spans y, z), y = back[1] (x, z), z = back[2] (x, y)
    for i in range(3):
        j, kk = [m for m in range(3) if m != i]
        for a_idx, b_idx in ((j, kk), (kk, j)):
            for t in ticks("xyz"[a_idx]):
                p0, p1 = [0.0] * 3, [0.0] * 3
                p0[i] = p1[i] = back[i]
                p0[a_idx] = p1[a_idx] = t
                p0[b_idx], p1[b_idx] = lo[b_idx], hi[b_idx]
                sc.add_line([tuple(p0), tuple(p1)], rgb=grid_rgb, width=0.35, hidden="show", occ=None, layer=0)
        # wall outline
        corners = []
        for u, v in ((0, 0), (1, 0), (1, 1), (0, 1), (0, 0)):
            p = [0.0] * 3
            p[i] = back[i]
            p[j] = (lo[j], hi[j])[u]
            p[kk] = (lo[kk], hi[kk])[v]
            corners.append(tuple(p))
        sc.add_line(corners, rgb=frame_rgb, width=0.5, hidden="show", occ=None, layer=0)
    # numbered edges: x along the floor's front-y edge, y along the floor's front-x edge,
    # z up the vertical edge that sits furthest left on the page
    zb = lo[2]
    edges = {"x": ((lo[0], front[1], zb), (hi[0], front[1], zb)),
             "y": ((front[0], lo[1], zb), (front[0], hi[1], zb))}
    verticals = [(xv, yv) for xv in (lo[0], hi[0]) for yv in (lo[1], hi[1]) if (xv, yv) != (back[0], back[1])]
    xv, yv = min(verticals, key=lambda q: cam.proj(to_disp((q[0], q[1], zb)))[0])
    edges["z"] = ((xv, yv, lo[2]), (xv, yv, hi[2]))
    center = cam.proj(to_disp(tuple((lo[i] + hi[i]) / 2 for i in range(3))))
    for a, (e0, e1) in edges.items():
        i = "xyz".index(a)
        sc.add_line([e0, e1], rgb=frame_rgb, width=0.5, hidden="show", occ=None, layer=0)
        mid = _lerp(e0, e1, 0.5)
        sm = cam.proj(to_disp(mid))
        ox, oy = sm[0] - center[0], sm[1] - center[1]
        if a == "z":
            ox, oy = -1.0, 0.0
        ln = math.hypot(ox, oy) or 1.0
        ox, oy = ox / ln, oy / ln
        if g["numbers"]:
            for t in ticks(a):
                if (a == "y" and abs(t - front[1]) < 1e-9) or (a == "z" and abs(t - lo[2]) < 1e-9):
                    continue  # that corner already has the x (or floor) number
                q = list(e0)
                q[i] = t
                sc.add_raw(_box_tick(tuple(q), ox, oy, _fmt_tick(t) if abs(t) > 1e-12 else "$0$"))
        if g["labels"].get(a):
            sc.add_raw(_box_label(mid, ox, oy, g["labels"][a], 4.2 if a != "z" else 3.4))


def _box_tick(p, ox, oy, text):
    def fn(xy):
        x, y = xy(p)
        t = 2.2 / 72.27
        ang = math.degrees(math.atan2(oy, ox))
        anchor = _ANCHOR_FOR[int(round((ang % 360) / 45.0)) % 8]
        return (f"\\draw[black!55, line width=0.45pt] ({x:.3f},{y:.3f}) -- ({x + ox * t:.3f},{y + oy * t:.3f});\n"
                f"\\node[anchor={anchor}, font=\\scriptsize, inner sep=1pt, text=black!80] at "
                f"({x + ox * t * 1.7:.3f},{y + oy * t * 1.7:.3f}) {{{text}}};")
    return fn


def _box_label(p, ox, oy, text, dist_ems):
    def fn(xy):
        x, y = xy(p)
        t = dist_ems * 8 / 72.27
        return (f"\\node[font=\\small, text=black!85] at ({x + ox * t:.3f},{y + oy * t:.3f}) "
                f"{{{wg.inline_format(text)}}};")
    return fn


# =====================================================================
# Regions R (shared by [graph] and [solid])
# =====================================================================

_REGION_RE = re.compile(r"^region\s*:?\s*(between|under|below|bounded\s+by)\s+(.+)$", re.IGNORECASE)
_SIDE_RE = re.compile(r"^(?:the\s+)?(x|y)\s*-?\s*axis$|^(x|y)\s*=\s*(.+)$", re.IGNORECASE)


def parse_region(body: str) -> dict:
    """'region between y = sqrt(x) and y = 0 for 0 <= x <= 4' (or 'under y = ...',
    or functions of y: 'between x = y^2 and x = 4 for 0 <= y <= 2')."""
    m = _REGION_RE.match(body.strip())
    if not m:
        raise _E("a region looks like: region between y = sqrt(x) and y = 0 for 0 <= x <= 4")
    how, rest = m.group(1).lower(), m.group(2)
    parts = re.split(r"\s+for\s+", rest)
    if len(parts) != 2:
        raise _E("give the interval after 'for', e.g. ... for 0 <= x <= 4")
    sides_src, dom_src = parts
    if how in ("under", "below"):
        sides = [sides_src.strip(), None]
    else:
        sides = [s.strip() for s in re.split(r"\s+and\s+", sides_src)]
        if len(sides) != 2:
            raise _E("a region is between two curves: region between y = ... and y = ... for ...")
    fns, srcs, var = [], [], None
    for s in sides:
        if s is None:
            fns.append(lambda v: 0.0)
            srcs.append("0")
            continue
        sm = _SIDE_RE.match(s)
        if not sm:
            raise _E(f"'{s}' should be y = (an expression in x), x = (an expression in y), or the x-axis")
        if sm.group(1):  # "the x-axis": y = 0 ; "the y-axis": x = 0
            lhs, expr = ("y" if sm.group(1).lower() == "x" else "x"), "0"
        else:
            lhs, expr = sm.group(2).lower(), sm.group(3)
        v = "x" if lhs == "y" else "y"
        if var and v != var:
            raise _E("both curves must be y = (... in x) or both x = (... in y)")
        var = v
        fns.append(compile_vars(expr, (v,)))
        srcs.append(f"{lhs} = {expr}")
    if how in ("under", "below") and var == "y":
        raise _E("'under' is for y = f(x); for x = g(y) write region between x = ... and x = 0 for ...")
    dom = [p.strip() for p in re.split(_LE_SPLIT, dom_src.strip())]
    if len(dom) != 3 or dom[1] != var:
        raise _E(f"the interval should look like 0 <= {var} <= 4 (the curves are functions of {var})")
    lo, hi = _const(dom[0]), _const(dom[2])
    if not lo < hi:
        raise _E("the interval is empty: the left number must be smaller")
    for f, src in zip(fns, srcs):
        for k in range(201):
            t = lo + (hi - lo) * k / 200
            if f(t) is None:
                raise _E(f"{src} is undefined at {var} = {t:.4g}, inside the interval")
    return {"var": var, "f": fns, "src": srcs, "lo": lo, "hi": hi}


def _region_bounds(reg, t):
    a, b = reg["f"][0](t), reg["f"][1](t)
    return (a, b) if a <= b else (b, a)


def _region_outline(reg, n=160):
    """Boundary in (x, y): curve 1 lo->hi, then curve 2 hi->lo."""
    ts = _sample_range(reg["lo"], reg["hi"], n)
    f1, f2 = reg["f"]
    if reg["var"] == "x":
        return [(t, f1(t)) for t in ts] + [(t, f2(t)) for t in reversed(ts)]
    return [(f1(t), t) for t in ts] + [(f2(t), t) for t in reversed(ts)]


def _region_label_point(reg):
    """A point well inside the region: wide, but not at its very ends."""
    best, at = -1.0, None
    lo, hi = reg["lo"], reg["hi"]
    span = hi - lo
    height = max(abs(v) for k in range(101) for v in _region_bounds(reg, lo + span * k / 100)) or 1.0
    for k in range(1, 100):
        t = lo + span * k / 100
        a, b = _region_bounds(reg, t)
        mid = (a + b) / 2
        score = (b - a) * math.sin(math.pi * k / 100) ** 0.7
        # keep the label off the axes, where tick numbers sit
        score *= min(1.0, abs(t) / (0.1 * span)) * min(1.0, 0.3 + abs(mid) / (0.15 * height))
        if score > best:
            best, at = score, (t, mid)
    t, mid = at
    return (t, mid) if reg["var"] == "x" else (mid, t)


# -- the [graph] hooks ---------------------------------------------------------------

_SLICE_RE = re.compile(r"^(?:slice|strip|rectangle)\s+at\s+([xy])\s*=\s*([^\s]+(?:\s+[^\s]+)*?)"
                       r"(?:\s+width\s*[:=]?\s*(.+))?$", re.IGNORECASE)


def parse_graph_item(line: str, items: list):
    """`region ...` and `slice at x = c` lines of a 2-D [graph]; None for anything else."""
    if not re.match(r"^\s*(region|slice|strip)\b", line, re.IGNORECASE):
        return None
    body, opts = wg._split_opts(line)
    if re.match(r"^\s*region\b", body, re.IGNORECASE):
        reg = parse_region(body)
        return {"kind": "region", "opts": opts, "src": line, "region": reg}
    m = _SLICE_RE.match(body.strip())
    if not m:
        raise _E("a slice looks like: slice at x = 2 (or slice at x = 2 width 0.3)")
    owner = next((it for it in reversed(items) if it.get("kind") == "region"), None)
    if owner is None:
        raise _E("a slice belongs to a region: put a 'region between ...' line above it")
    reg = owner["region"]
    var, c = m.group(1).lower(), _const(m.group(2))
    if var != reg["var"]:
        raise _E(f"this region is sliced along {reg['var']} (its curves are functions of {reg['var']})")
    if not reg["lo"] - 1e-9 <= c <= reg["hi"] + 1e-9:
        raise _E(f"{var} = {c:g} is outside the region's interval")
    width = _const(m.group(3)) if m.group(3) else None
    return {"kind": "slice", "opts": opts, "src": line, "owner": owner, "c": c, "width": width}


def render_graph_item(it, color, fills, draws, nodes, window):
    xmin, xmax, ymin, ymax = window
    xr, yr = xmax - xmin, ymax - ymin
    if it["kind"] == "region":
        reg = it["region"]
        it["_color"] = color
        pts = _region_outline(reg, 240)
        half = len(pts) // 2  # simplify each curve on its own (the outline is a closed loop)
        pts = wg._simplify(pts[:half], xr, yr) + wg._simplify(pts[half:], xr, yr)
        fills.append(rf"\fill[{color}, fill opacity=0.24] {wg._path(pts)} -- cycle;")
        if it["opts"].get("label"):
            lx, ly = _region_label_point(reg)
            nodes.append(rf"\node[font=\small, text={color}!70!black] at ({wg._num(lx)},{wg._num(ly)}) "
                         f"{{{wg.inline_format(it['opts']['label'])}}};")
        return
    owner = it["owner"]
    reg = owner["region"]
    col = it["opts"].get("color") or owner.get("_color") or "wsnavy"
    c = it["c"]
    a, b = _region_bounds(reg, c)
    if reg["var"] == "x":
        w = it["width"] or 0.03 * xr
        x0, x1 = max(reg["lo"], c - w / 2), min(reg["hi"], c + w / 2)
        rect = [(x0, a), (x1, a), (x1, b), (x0, b)]
        lab, anchor = (c, min(a, b)), "north"
    else:
        w = it["width"] or 0.03 * yr
        y0, y1 = max(reg["lo"], c - w / 2), min(reg["hi"], c + w / 2)
        rect = [(a, y0), (b, y0), (b, y1), (a, y1)]
        lab, anchor = (max(a, b), c), "west"
    draws.append(rf"\filldraw[fill={col}, fill opacity=0.5, draw={col}!80!black, line width=0.6pt] "
                 f"{wg._path(rect)} -- cycle;")
    if it["opts"].get("label"):
        nodes.append(rf"\node[anchor={anchor}, font=\small, text={col}!70!black, inner sep=2pt] at "
                     f"({wg._num(lab[0])},{wg._num(lab[1])}) {{{wg.inline_format(it['opts']['label'])}}};")


# =====================================================================
# [solid]: volumes of revolution and solids with known cross sections
# =====================================================================

_SET_SOLID_RE = re.compile(
    r"^(view|size|title|axes|axis|numbers|thickness|slices|solid|x|y|step|xlabel|ylabel)\s*:\s*(.*)$",
    re.IGNORECASE)
_REVOLVE_RE = re.compile(
    r"^(?:revolve[ds]?|rotate[ds]?|spin)?\s*(?:it\s+)?(?:about|around)\s+(?:the\s+)?"
    r"(?:(x|y)\s*-?\s*axis|(x|y)\s*=\s*(.+))$", re.IGNORECASE)
_XSEC_RE = re.compile(r"^cross[\s-]*sections?\s*:?\s*(?:are\s+)?(.+)$", re.IGNORECASE)
_SLICE3_RE = re.compile(r"^(?:slice|disk|washer|shell|slab)\s+at\s+([xy])\s*=\s*(.+)$", re.IGNORECASE)

_SHAPES = {
    "square": "square", "squares": "square",
    "semicircle": "semicircle", "semicircles": "semicircle", "semi-circle": "semicircle",
    "semi-circles": "semicircle", "half circles": "semicircle", "half-circles": "semicircle",
    "equilateral triangle": "equilateral", "equilateral triangles": "equilateral",
    "isosceles right triangle": "rightleg", "isosceles right triangles": "rightleg",
    "right isosceles triangle": "rightleg", "right isosceles triangles": "rightleg",
    "right triangle": "rightleg", "right triangles": "rightleg",
    "rectangle": "rectangle", "rectangles": "rectangle",
    "triangle": "isosceles", "triangles": "isosceles", "isosceles triangle": "isosceles",
    "isosceles triangles": "isosceles",
}


def _parse_xsec(text: str):
    t = text.strip().lower()
    perp = re.search(r"\bperpendicular\s+to\s+(?:the\s+)?([xy])\s*-?\s*axis\b", t)
    t = re.sub(r",?\s*\bperpendicular\s+to\s+(?:the\s+)?[xy]\s*-?\s*axis\b", "", t).strip(" ,")
    hyp = bool(re.search(r"\bhypotenuse\b", t))
    t = re.sub(r",?\s*\bwith\s+(?:a\s+|the\s+)?(?:leg|hypotenuse)s?\s+(?:on|in|along)\s+(?:the\s+)?base\b", "", t)
    t = re.sub(r",?\s*\b(?:leg|hypotenuse)\s+(?:on|in|along)\s+(?:the\s+)?base\b", "", t).strip(" ,")
    height = None
    hm = re.search(r",?\s*\b(?:of\s+)?height\s*[:=]?\s*(.+)$", t)
    if hm:
        height = compile_vars(hm.group(1).replace("base", "s"), ("s",))
        t = t[:hm.start()].strip(" ,")
    t = re.sub(r"\s+", " ", t)
    kind = _SHAPES.get(t)
    if kind is None:
        raise _E("cross sections can be: squares, semicircles, equilateral triangles, isosceles right "
                 "triangles (leg on the base, or 'hypotenuse on the base'), rectangles height H, or "
                 "triangles height H (H may use s, the length across the base)")
    if kind == "rightleg" and hyp:
        kind = "righthyp"
    if kind in ("rectangle", "isosceles") and height is None:
        raise _E(f"{kind}s need a height, e.g. 'rectangles height 2' or 'rectangles height s/2' "
                 "(s = the length across the base)")
    return {"shape": kind, "height": height, "perp": perp.group(1) if perp else None}


def parse_solid(lines):
    sp = {"region": None, "region_opts": {}, "op": None, "slices_at": [], "n_slices": 0,
          "thickness": None, "solid": True, "view": None, "size": 3.2, "title": None,
          "axes": True, "numbers": None, "x": None, "y": None, "step": None,
          "labels": {"x": "$x$", "y": "$y$"}}
    for raw in lines:
        line = raw.strip()
        if not line:
            continue
        try:
            sm = _SET_SOLID_RE.match(line)
            if sm and not line.lower().startswith(("x =", "y =")):
                key, val = sm.group(1).lower(), sm.group(2).strip()
                if key == "view":
                    sp["view"] = _view(val)
                elif key == "size":
                    sp["size"] = _size(val)
                elif key == "title":
                    sp["title"] = val
                elif key in ("axes", "axis"):
                    sp["axes"] = wg._on_off(val, key)
                elif key == "numbers":
                    sp["numbers"] = wg._on_off(val, key)
                elif key == "solid":
                    sp["solid"] = wg._on_off(val, key)
                elif key == "thickness":
                    sp["thickness"] = _const(val)
                    if sp["thickness"] <= 0:
                        raise _E("thickness must be positive")
                elif key == "slices":
                    n = int(_const(val))
                    if not 0 <= n <= 12:
                        raise _E("slices: use 0 to 12")
                    sp["n_slices"] = n
                elif key in ("x", "y"):
                    sp[key] = wg._parse_range(val, key)
                elif key == "step":
                    sp["step"] = _const(val)
                else:
                    sp["labels"][key[0]] = None if val.lower() in ("none", "off", "") else val
                continue
            body, opts = _split_opts3(line)
            if re.match(r"^region\b", body, re.IGNORECASE):
                if sp["region"]:
                    raise _E("a [solid] has one region (use min(...)/max(...) for a curve made of two pieces)")
                sp["region"] = parse_region(body)
                sp["region_opts"] = opts
                continue
            m = _REVOLVE_RE.match(body)
            if m:
                if sp["op"]:
                    raise _E("a [solid] is either revolved or built from cross sections, once")
                if m.group(1):  # the x-axis is the line y = 0
                    sp["op"] = {"kind": "revolve", "dir": "h" if m.group(1).lower() == "x" else "v", "c": 0.0,
                                "name": None, "opts": opts}
                else:
                    v = m.group(2).lower()
                    c = _const(m.group(3))
                    sp["op"] = {"kind": "revolve", "dir": "h" if v == "y" else "v", "c": c,
                                "name": f"${v} = {wg._num(c)}$", "opts": opts}
                continue
            m = _XSEC_RE.match(body)
            if m:
                if sp["op"]:
                    raise _E("a [solid] is either revolved or built from cross sections, once")
                sp["op"] = {"kind": "xsec", **_parse_xsec(m.group(1)), "opts": opts}
                continue
            m = _SLICE3_RE.match(body)
            if m:
                sp["slices_at"].append((m.group(1).lower(), _const(m.group(2)), opts))
                continue
            raise _E("expected region ..., revolve about ..., cross sections: ..., slice at x = ..., "
                     "or a setting (view, size, title, slices, thickness, solid, axes, numbers)")
        except wg.WorksheetError as e:
            raise _E(f"[solid] line '{line}': {e}") from None
    if not sp["region"]:
        raise _E("[solid] needs a region line, e.g. region between y = sqrt(x) and y = 0 for 0 <= x <= 4")
    if not sp["op"]:
        raise _E("[solid] needs 'revolve about ...' or 'cross sections: ...'")
    reg = sp["region"]
    for var, c, _ in sp["slices_at"]:
        if var != reg["var"]:
            raise _E(f"[solid]: slice at {var} = {c:g} — this region's curves are functions of {reg['var']}, "
                     f"so its slices are at {reg['var']} = ...")
        if not reg["lo"] - 1e-9 <= c <= reg["hi"] + 1e-9:
            raise _E(f"[solid]: slice at {var} = {c:g} is outside the region ({reg['lo']:g} to {reg['hi']:g})")
    op = sp["op"]
    if op["kind"] == "xsec" and op["perp"] and op["perp"] != reg["var"]:
        raise _E(f"[solid]: cross sections perpendicular to the {op['perp']}-axis need the region's curves "
                 f"written as functions of {op['perp']} (region between "
                 f"{'x' if op['perp'] == 'y' else 'y'} = ... and ... for ... <= {op['perp']} <= ...)")
    return sp


def _xsec_outline(shape, s, height):
    """Pieces of the cross-section outline over its base [0, s], as (w, h) points."""
    if shape == "square":
        return [[(0, 0), (0, s)], [(0, s), (s, s)], [(s, s), (s, 0)]]
    if shape == "rectangle":
        h = height(s)
        if h is None or h < 0:
            raise _E("the rectangle height is undefined or negative")
        return [[(0, 0), (0, h)], [(0, h), (s, h)], [(s, h), (s, 0)]]
    if shape == "semicircle":
        return [[(s / 2 + s / 2 * math.cos(math.pi * (1 - k / 24)), s / 2 * math.sin(math.pi * (1 - k / 24)))
                 for k in range(25)]]
    if shape == "equilateral":
        h = s * math.sqrt(3) / 2
        return [[(0, 0), (s / 2, h)], [(s / 2, h), (s, 0)]]
    if shape == "rightleg":
        return [[(0, 0), (0, s)], [(0, s), (s, 0)]]
    if shape == "righthyp":
        return [[(0, 0), (s / 2, s / 2)], [(s / 2, s / 2), (s, 0)]]
    if shape == "isosceles":
        h = height(s)
        if h is None or h < 0:
            raise _E("the triangle height is undefined or negative")
        return [[(0, 0), (s / 2, h)], [(s / 2, h), (s, 0)]]
    raise _E(f"unknown cross section {shape}")


def _xsec_body(reg, op, c0, c1, n, fixed_s_at=None, **kw):
    """The solid over c0..c1 (or a slab of constant section when fixed_s_at is given)."""
    var = reg["var"]

    def embed(c, low, w, h):
        return (c, low + w, h) if var == "x" else (low + w, c, h)

    cs = _sample_range(c0, c1, n)
    secs = []
    for c in cs:
        lo_b, hi_b = _region_bounds(reg, fixed_s_at if fixed_s_at is not None else c)
        s = hi_b - lo_b
        secs.append((c, lo_b, _xsec_outline(op["shape"], s, op["height"]), s))
    n_pieces = len(secs[0][2])
    patches, faces, edges = [], [], []
    for k in range(n_pieces):
        grid = [[embed(c, lo_b, w, h) for (w, h) in pieces[k]] for c, lo_b, pieces, _ in secs]
        patches.append(_Patch(grid))
    # ridges: every corner of the outline (the two base corners included), swept along the base
    for k in range(n_pieces):
        for idx in ((0,) if k == 0 else ()) + (len(secs[0][2][k]) - 1,):
            edges.append([embed(c, lo_b, *pieces[k][idx]) for c, lo_b, pieces, _ in secs])
    for c, lo_b, pieces, s in (secs[0], secs[-1]):
        if s > 1e-9:
            ring = [embed(c, lo_b, w, h) for piece in pieces for (w, h) in piece]
            faces.append(ring)
            edges.append(ring + [ring[0]])
    return _Body(patches=patches, faces=faces, edges=edges, **kw)


def render_solid(lines) -> str:
    sp = parse_solid(lines)
    try:
        return _render_solid(sp)
    except wg.WorksheetError as e:
        msg = str(e)
        raise _E(msg if msg.startswith("[solid]") else f"[solid]: {msg}") from None


def _render_solid(sp):
    reg, op = sp["region"], sp["op"]
    ro = sp["region_opts"]
    reg_color = ro.get("color") or "wsblue"
    solid_color = op["opts"].get("color") or "wsnavy"
    L = reg["hi"] - reg["lo"]
    thick = sp["thickness"] or L / 22
    slice_pos = [(c, o) for _, c, o in sp["slices_at"]]
    if sp["n_slices"]:
        slice_pos += [(reg["lo"] + L * (k + 0.5) / sp["n_slices"], {}) for k in range(sp["n_slices"])]
    outline = _region_outline(reg, 160)

    if op["kind"] == "revolve":
        horiz = op["dir"] == "h"
        kax = op["c"]
        # which side of the axis is the region on?
        offs = [(p[1] - kax) if horiz else (p[0] - kax) for p in outline]
        side = 1.0 if max(offs) > 1e-9 else -1.0
        if max(offs) > 1e-7 and min(offs) < -1e-7:
            raise _E(f"the region crosses the axis of rotation ({'y' if horiz else 'x'} = {kax:g}); "
                     "split it at the axis into two solids")
        # keep x across and y up the page; turn (horizontal axis) or tilt (vertical axis)
        # just enough that the circles show as ellipses
        turn, tilt = sp["view"] or ((28.0, 0.0) if horiz else (0.0, 22.0))
        cam = _Camera(turn, tilt, "y")

        def embed(t, rho, th):
            if horiz:
                return (t, kax + side * rho * math.cos(th), rho * math.sin(th))
            return (kax + side * rho * math.cos(th), t, rho * math.sin(th))

        def to_tr(p):
            return (p[0], abs(p[1] - kax)) if horiz else (p[1], abs(p[0] - kax))
        # the region's boundary, piece by piece (each piece revolves into one surface)
        var = reg["var"]
        f1, f2 = reg["f"]
        ts = _sample_range(reg["lo"], reg["hi"], 40)

        def pt(t, f):
            return (t, f(t)) if var == "x" else (f(t), t)
        pieces = [[pt(t, f1) for t in ts], [pt(reg["hi"], f1), pt(reg["hi"], f2)],
                  [pt(t, f2) for t in reversed(ts)], [pt(reg["lo"], f2), pt(reg["lo"], f1)]]
        ntheta = 36
        patches, rims = [], []
        for piece in pieces:
            tr = [to_tr(p) for p in piece]
            length = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(tr, tr[1:]))
            if length < 1e-9 or max(r for _, r in tr) < 1e-9:
                continue
            grid = [[embed(t, r, 2 * math.pi * k / ntheta) for t, r in tr] for k in range(ntheta)]
            patches.append(_Patch(grid, wrap_u=True))
        corners = []
        for piece in pieces:
            for p in (piece[0], piece[-1]):
                t, r = to_tr(p)
                if r > 1e-9 and all(abs(t - a) > 1e-7 or abs(r - b) > 1e-7 for a, b in corners):
                    corners.append((t, r))
        for t, r in corners:
            rims.append([embed(t, r, 2 * math.pi * k / 96) for k in range(97)])
        sc = _Scene(cam)
        solid = _Body(patches=patches, edges=rims, rgb=_RGB[solid_color], opacity=0.28)
        if sp["solid"]:
            sc.add_body(solid, layer=1)
        # the region itself, lying in the plane
        # (no outline: its top edge would double the solid's own outline)
        sc.add_decal([(x, y, 0.0) for x, y in outline], _RGB[reg_color], opacity=0.5, layer=2)
        # the axis of rotation, dashed, past both ends of the solid
        all3 = [p for patch in patches for row in patch.grid for p in row] or [(x, y, 0.0) for x, y in outline]
        along = [p[0] for p in all3] if horiz else [p[1] for p in all3]
        a0, a1 = min(along), max(along)
        pad = 0.18 * (a1 - a0 or 1)
        ends = [(a0 - pad, kax, 0.0), (a1 + pad, kax, 0.0)] if horiz else [(kax, a0 - pad, 0.0), (kax, a1 + pad, 0.0)]
        sc.add_line(ends, rgb=(0.15, 0.15, 0.18), width=0.8, dash="dashed", hidden="show", occ=None, layer=3)
        axis_label = op["opts"].get("label") or op["name"]
        if axis_label:
            sc.add_label(ends[1], axis_label, rgb=(0.15, 0.15, 0.18),
                         anchor="west" if horiz else "south", bg=True)
        # representative disks / washers / shells
        perpendicular = (var == "x") == horiz  # slicing across the axis -> disks and washers
        for c, o in slice_pos:
            lo_b, hi_b = _region_bounds(reg, c)
            if perpendicular:
                r_a, r_b = abs(lo_b - kax), abs(hi_b - kax)
                r_in, r_out = min(r_a, r_b), max(r_a, r_b)
                if r_out < 1e-9:
                    raise _E(f"the slice at {var} = {c:g} has radius 0")
                t0, t1 = max(reg["lo"], c - thick / 2), min(reg["hi"], c + thick / 2)
                c0, c1 = embed(t0, 0, 0), embed(t1, 0, 0)
                body = body_tube(c0, c1, r_out, r_in=r_in if r_in > 1e-9 else 0.0)
            else:
                rho = abs(c - kax)
                if hi_b - lo_b < 1e-9:
                    raise _E(f"the shell at {var} = {c:g} has height 0")
                c0, c1 = embed(lo_b, 0, 0), embed(hi_b, 0, 0)
                body = body_tube(c0, c1, rho + thick / 2, r_in=max(0.0, rho - thick / 2))
            body.rgb = _RGB[o.get("color") or "wsorange"]
            body.opacity = o.get("opacity", 0.72 if perpendicular else 0.5)
            body.edge_rgb = _mix(body.rgb, (0, 0, 0), 0.35)
            body.width = 0.6
            sc.add_body(body, layer=4)
            if o.get("label"):
                # above the highest point of the slice
                rim = [embed(c, r_out, k * math.pi / 8) for k in range(16)] if perpendicular else \
                    [embed(t_, rho + thick / 2, k * math.pi / 8) for t_ in (lo_b, hi_b) for k in range(16)]
                top = max(rim, key=lambda p: cam.proj(p)[1])
                sc.add_label(top, o["label"], rgb=_mix(body.rgb, (0, 0, 0), 0.3), anchor="south", bg=True)
        box_pts = all3 + [(x, y, 0.0) for x, y in outline] + ends
        _solid_axes(sc, sp, box_pts, plane="xy", numbers_default=False)
    else:
        var = reg["var"]
        turn, tilt = sp["view"] or ((38.0, 24.0) if var == "x" else (58.0, 24.0))
        cam = _Camera(turn, tilt, "z")
        sc = _Scene(cam)
        sc.add_decal([(x, y, 0.0) for x, y in outline], _RGB[reg_color], opacity=0.45,
                     edge_rgb=_mix(_RGB[reg_color], (0, 0, 0), 0.35), layer=1)
        solid = _xsec_body(reg, op, reg["lo"], reg["hi"], 40, rgb=_RGB[solid_color], opacity=0.26)
        if sp["solid"]:
            sc.add_body(solid, layer=2)
        for c, o in slice_pos:
            lo_b, hi_b = _region_bounds(reg, c)
            if hi_b - lo_b < 1e-9:
                raise _E(f"the cross section at {var} = {c:g} has no width")
            c0, c1 = max(reg["lo"], c - thick / 2), min(reg["hi"], c + thick / 2)
            slab = _xsec_body(reg, op, c0, c1, 1, fixed_s_at=c, rgb=_RGB[o.get("color") or "wsorange"],
                              opacity=o.get("opacity", 0.75), width=0.6)
            slab.edge_rgb = _mix(slab.rgb, (0, 0, 0), 0.35)
            sc.add_body(slab, layer=3)
            if o.get("label"):
                top = max((p for f in slab.faces for p in f), key=lambda p: p[2])
                sc.add_label(top, o["label"], rgb=_mix(slab.rgb, (0, 0, 0), 0.3), anchor="south", bg=True)
        pts = [p for patch in solid.patches for row in patch.grid for p in row]
        pts += [(x, y, 0.0) for x, y in outline]
        _solid_axes(sc, sp, pts, plane="floor", numbers_default=True)
    if ro.get("label"):
        lx, ly = _region_label_point(reg)
        sc.add_label((lx, ly, 0.0), ro["label"], rgb=_mix(_RGB[reg_color], (0, 0, 0), 0.45), bg=False)
    return sc.render(sp["size"], max_h_ratio=1.0, title=sp["title"])


def _solid_axes(sc, sp, pts, plane, numbers_default):
    if not sp["axes"]:
        return
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    span = max(max(xs) - min(xs), max(ys) - min(ys), 1e-9)
    pad = 0.08 * span
    win = {"x": sp["x"] or (min(0.0, min(xs)) - pad, max(0.0, max(xs)) + pad),
           "y": sp["y"] or (min(0.0, min(ys)) - pad, max(0.0, max(ys)) + pad),
           "z": (0.0, 1.0)}
    numbers = numbers_default if sp["numbers"] is None else sp["numbers"]
    steps = {"x": sp["step"], "y": sp["step"]} if sp["step"] else None
    _center_axes(sc, win, "xy", labels=sp["labels"], numbers=numbers, steps=steps, layer=0, occ=None,
                 extend=0.06)


# =====================================================================
# Entry point from render_graph_row
# =====================================================================

# Lines only the generator's own [solid] / [graph3d] notation has (used to pick whose error
# message to show when neither module can read a block).
_GEN_SOLID_RE = re.compile(
    r"^(rectangular\s+prism|cuboid|box|cube|prism|pyramid|cylinder|cone|sphere|hemisphere|frustum|label|net)\b",
    re.IGNORECASE)
_GEN_GRAPH3D_RE = re.compile(
    r"^(surface\s+(z|f\s*\()|line\b|revolve\b|washer\s+between\b|cross[\s-]*sections?\b|curve\s+[xyz]\s*=|"
    r"sphere\s+center\b|(grid|box)\s*:)", re.IGNORECASE)


def claims(kind: str, lines: list) -> bool:
    """Whether this module draws a [solid] / [graph3d] block, or the generator does.

    Two notations share those tags. This module's is what `graphs_3d.md` teaches the agent;
    the generator's draws geometry solids and nets, and is what the lessons in `database/`
    use. A block belongs to this module if it can read it, and otherwise to the generator.
    A block both can read (only points and vectors) is drawn here, so a lesson says
    `grid: off` to keep its own view angles. When neither can read it, its other lines
    decide, so the error explains the notation the writer was using.
    """
    mine, theirs = ((parse_solid, wg.parse_solid) if kind == "solid" else (parse_graph3d, wg.parse_graph3d))
    try:
        mine(lines)
        return True
    except wg.WorksheetError:
        pass
    try:
        theirs(lines)
        return False
    except wg.WorksheetError:
        gen = _GEN_SOLID_RE if kind == "solid" else _GEN_GRAPH3D_RE
        return not any(gen.match(ln.strip()) for ln in lines)


def render_block(kind: str, lines: list) -> str:
    if kind == "solid":
        return render_solid(lines)
    return render_graph3d(lines)
