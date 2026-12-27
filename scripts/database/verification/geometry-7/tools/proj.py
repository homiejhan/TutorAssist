"""Project convex polyhedra (and extra polygons/segments) into [figure] lines:
visible edges solid, hidden edges dashed; optional filled polygons (cross sections)."""
import math

def _norm(a):
    L = math.sqrt(sum(x*x for x in a)); return tuple(x/L for x in a)
def _cross(a, b):
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
def _dot(a, b): return sum(x*y for x, y in zip(a, b))
def _sub(a, b): return tuple(x-y for x, y in zip(a, b))

def viewer(view):
    if view == "oblique":
        a, k = math.radians(40), 0.5
        v = _norm((k*math.cos(a), -1.0, k*math.sin(a)))
        P = lambda p: (p[0] + k*p[1]*math.cos(a), p[2] + k*p[1]*math.sin(a))
        return P, v
    az, el = view
    A, E = math.radians(az), math.radians(el)
    r = (math.cos(A), math.sin(A), 0.0)
    up = (-math.sin(A)*math.sin(E), math.cos(A)*math.sin(E), math.cos(E))
    v = (math.sin(A)*math.cos(E), -math.cos(A)*math.cos(E), math.sin(E))
    return (lambda p: (_dot(p, r), _dot(p, up))), v

def fm(x):
    s = f"{x:.3f}".rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s

class Fig:
    def __init__(self, view="oblique", size="small", prefix="P"):
        self.P, self.v = viewer(view)
        self.lines = [f"size: {size}", "labels: off"]
        self.names = {}
        self.prefix = prefix
        self.n = 0
    def pt(self, p, name=None, show=False, label=None):
        key = tuple(round(c, 6) for c in p)
        if key in self.names and name is None:
            return self.names[key]
        if name is None:
            self.n += 1
            name = f"{self.prefix}{self.n}"
        x, y = self.P(p)
        opt = []
        if not show:
            opt.append("hidden")
        if label:
            opt.append(f"label: {label}")
        o = f" [{', '.join(opt)}]" if opt else ""
        self.lines.append(f"point {name} ({fm(x)}, {fm(y)}){o}")
        self.names[key] = name
        return name
    def seg(self, a, b, dashed=False, extra=""):
        na, nb = self.pt(a), self.pt(b)
        opts = ["nodots"] + (["dashed"] if dashed else []) + ([extra] if extra else [])
        self.lines.append(f"segment {na} {nb} [{', '.join(opts)}]")
    def poly(self, pts, opts="fill, orange, thin"):
        names = [self.pt(p) for p in pts]
        self.lines.append(f"polygon {''.join(names) if all(len(n)==1 for n in names) else ' '.join(names)} [{opts}]")
    def polyhedron(self, verts, faces, hidden="dashed"):
        """faces: lists of vertex indices, counterclockwise seen from outside."""
        cen = tuple(sum(v[i] for v in verts)/len(verts) for i in range(3))
        vis = []
        for f in faces:
            a, b, c = verts[f[0]], verts[f[1]], verts[f[2]]
            nrm = _cross(_sub(b, a), _sub(c, a))
            fc = tuple(sum(verts[i][k] for i in f)/len(f) for k in range(3))
            if _dot(nrm, _sub(fc, cen)) < 0:
                nrm = tuple(-x for x in nrm)
            vis.append(_dot(nrm, self.v) > 1e-9)
        edges = {}
        for fi, f in enumerate(faces):
            for i in range(len(f)):
                e = tuple(sorted((f[i], f[(i+1) % len(f)])))
                edges.setdefault(e, []).append(fi)
        for (i, j), fs in edges.items():
            hid = not any(vis[k] for k in fs)
            if hid and hidden is None:
                continue
            self.seg(verts[i], verts[j], dashed=hid, extra=("thin" if hid and hidden == "thin" else ""))
        return vis
    def vlabel(self, p, s, dx=0.0, dy=0.0):
        x, y = self.P(p)
        self.lines.append(f"text ({fm(x+dx)}, {fm(y+dy)}) ${s}$")
    def text(self, p, s, dx=0.0, dy=0.0):
        x, y = self.P(p)
        x, y = x + dx, y + dy
        self.lines.append(f"text ({fm(x)}, {fm(y)}) {s}")
    def block(self):
        return "[figure]\n" + "\n".join(self.lines) + "\n[/figure]"

def cube(s=1.0):
    V = [(0,0,0),(s,0,0),(s,s,0),(0,s,0),(0,0,s),(s,0,s),(s,s,s),(0,s,s)]
    F = [[0,3,2,1],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]]
    return V, F

def round_solid(fig, r, u, top_r=None, n=96, base_z=0.0, draw_axis=False, dash_n=9):
    """Outline of a cylinder (top_r = r), cone (top_r = 0) or conical frustum with a horizontal
    circular base of radius r centered at the origin and its top center at u, in fig's projection.
    Bottom ellipse: visible arc solid, hidden arc dashed; top ellipse solid; two silhouette lines."""
    if top_r is None:
        top_r = r
    P = fig.P
    def bot(t): return (r*math.cos(t), r*math.sin(t), base_z)
    def top(t): return (u[0] + top_r*math.cos(t), u[1] + top_r*math.sin(t), base_z + u[2])
    # silhouette: lines joining bot(t) and top(t) (same t, generators of the surface) that are extreme
    # in the 2-D direction perpendicular to the generator's image
    best = []
    ts = [2*math.pi*k/720 for k in range(720)]
    def side(t):
        a, b = P(bot(t)), P(top(t))
        dx, dy = b[0]-a[0], b[1]-a[1]
        L = math.hypot(dx, dy) or 1.0
        nx, ny = -dy/L, dx/L
        # project the generator's midpoint onto the normal; extremes give the outline
        return (a[0]*nx + a[1]*ny + b[0]*nx + b[1]*ny)/2, nx, ny
    # for a cylinder all generators are parallel, so use the fixed normal of the axis image
    a0, b0 = P((0, 0, base_z)), P(tuple(x for x in (u[0], u[1], base_z + u[2])))
    dx, dy = b0[0]-a0[0], b0[1]-a0[1]
    Lx = math.hypot(dx, dy) or 1.0
    nx, ny = -dy/Lx, dx/Lx
    if top_r == r:
        vals = [(P(bot(t))[0]*nx + P(bot(t))[1]*ny, t) for t in ts]
    else:
        # cone / frustum: generator from bot(t) to top(t); outline where the generator is tangent to
        # the outline: extremize the signed distance of bot(t) from the line through the apex images
        def f(t):
            a, b = P(bot(t)), P(top(t))
            ex, ey = b[0]-a[0], b[1]-a[1]
            # derivative test is awkward; use support function of the 2-D convex hull instead
            return a, b
        vals = None
    if vals is not None:
        t1 = max(vals)[1]; t2 = min(vals)[1]
    else:
        # convex hull of projected bottom and top ellipses; silhouette generators are hull edges
        pts = [(P(bot(t)), 'b', t) for t in ts] + [(P(top(t)), 't', t) for t in ts]
        def cross2(o, a, b): return (a[0]-o[0])*(b[1]-o[1]) - (a[1]-o[1])*(b[0]-o[0])
        sp = sorted(pts, key=lambda q: (q[0][0], q[0][1]))
        lower, upper = [], []
        for q in sp:
            while len(lower) >= 2 and cross2(lower[-2][0], lower[-1][0], q[0]) <= 0: lower.pop()
            lower.append(q)
        for q in reversed(sp):
            while len(upper) >= 2 and cross2(upper[-2][0], upper[-1][0], q[0]) <= 0: upper.pop()
            upper.append(q)
        hull = lower[:-1] + upper[:-1]
        jumps = []
        for i in range(len(hull)):
            a, b = hull[i], hull[(i+1) % len(hull)]
            if a[1] != b[1]:
                jumps.append(a if a[1] == 'b' else b)
        tb = [q[2] for q in jumps]
        t1, t2 = tb[0], tb[1] if len(tb) > 1 else tb[0] + math.pi
    # hidden arc of the bottom: the one containing the point farthest from the viewer
    v = fig.v
    def depth(t): p = bot(t); return p[0]*v[0] + p[1]*v[1] + p[2]*v[2]
    tback = min(ts, key=depth)
    def in_arc(t, a, b):  # t in ccw arc from a to b
        a %= 2*math.pi; b %= 2*math.pi; t %= 2*math.pi
        return (a <= t <= b) if a <= b else (t >= a or t <= b)
    a, b = (t1, t2) if in_arc(tback, t1, t2) else (t2, t1)
    def arc(a, b):
        span = (b - a) % (2*math.pi)
        return [a + span*k/n for k in range(n+1)]
    hid = arc(a, b); vis = arc(b, a + 2*math.pi)
    for i in range(len(vis)-1):
        fig.seg(bot(vis[i]), bot(vis[i+1]))
    # hidden arc: simulated dashes (every other short piece), about 2 mm per dash at 1.5in figures
    m = 2*int(dash_n)
    span = (b - a) % (2*math.pi)
    for k in range(0, m, 2):
        t0 = a + span*k/m; t1_ = a + span*(k+1)/m
        sub = [t0 + (t1_-t0)*j/4 for j in range(5)]
        for j in range(4):
            fig.seg(bot(sub[j]), bot(sub[j+1]), extra="thin")
    if top_r > 0:
        tt = [2*math.pi*k/n for k in range(n+1)]
        for i in range(len(tt)-1):
            fig.seg(top(tt[i]), top(tt[i+1]))
    for t in (t1, t2):
        fig.seg(bot(t), top(t))
    if draw_axis:
        fig.seg((0, 0, base_z), (u[0], u[1], base_z + u[2]), dashed=True, extra="gray")

def hull_faces(pts, eps=1e-7):
    """Faces (vertex index lists, ordered around the face) of the convex hull of a small point set."""
    import itertools
    n = len(pts)
    planes = {}
    for i, j, k in itertools.combinations(range(n), 3):
        a, b, c = pts[i], pts[j], pts[k]
        nr = _cross(_sub(b, a), _sub(c, a))
        L = math.sqrt(_dot(nr, nr))
        if L < eps:
            continue
        nr = tuple(x / L for x in nr)
        d = _dot(nr, a)
        side = [_dot(nr, p) - d for p in pts]
        if all(s <= eps for s in side) or all(s >= -eps for s in side):
            if not all(s <= eps for s in side):
                nr = tuple(-x for x in nr); d = -d
            key = tuple(round(x, 5) for x in nr) + (round(d, 5),)
            on = frozenset(m for m in range(n) if abs(_dot(nr, pts[m]) - d) < 1e-6)
            planes[key] = (nr, on)
    faces = []
    for nr, on in planes.values():
        idx = list(on)
        c = tuple(sum(pts[m][q] for m in idx) / len(idx) for q in range(3))
        u = _norm(_sub(pts[idx[0]], c)); w = _cross(nr, u)
        idx.sort(key=lambda m: math.atan2(_dot(_sub(pts[m], c), w), _dot(_sub(pts[m], c), u)))
        faces.append(idx)
    return faces

def platonic(name, s=1.0):
    phi = (1 + 5 ** 0.5) / 2
    if name == "tetrahedron":
        r3 = 3 ** 0.5
        P = [(0, 0, 0), (2, 0, 0), (1, r3, 0), (1, r3 / 3, (8 / 3) ** 0.5)]
    elif name == "cube":
        P = [(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    elif name == "octahedron":
        P = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]
    elif name == "icosahedron":
        P = []
        for a in (-1, 1):
            for b in (-phi, phi):
                P += [(0, a, b), (a, b, 0), (b, 0, a)]
    elif name == "dodecahedron":
        P = [(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
        for a in (-1, 1):
            for b in (-phi, phi):
                P += [(0, a / phi, b), (a / phi, b, 0), (b, 0, a / phi)]
    P = [tuple(s * c for c in p) for p in P]
    return P, hull_faces(P)
