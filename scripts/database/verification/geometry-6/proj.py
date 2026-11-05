"""Cabinet-style oblique projection for space figures (x right, y back, z up)."""
import math
K, ALPHA = 0.6, math.radians(40)

def P(x, y, z):
    return (x + K * y * math.cos(ALPHA), z + K * y * math.sin(ALPHA))

def pt(name, xyz, opt=""):
    X, Y = P(*xyz)
    return f"point {name} ({X:.4f}, {Y:.4f}){(' ' + opt) if opt else ''}"

def plane_rect(prefix, x0, x1, y0, y1, z=0.0):
    """horizontal rectangle as 4 hidden points + polygon line"""
    names = [f"{prefix}{i}" for i in range(1, 5)]
    cs = [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]
    return [pt(n, c, "[hidden]") for n, c in zip(names, cs)], names

def plane_pts(prefix, corners):
    names = [f"{prefix}{i}" for i in range(1, len(corners) + 1)]
    return [pt(n, c, "[hidden]") for n, c in zip(names, corners)], names


def block(lines, size="1.4in", title=None):
    out = ["[figure]", f"size: {size}"] + ([f"title: {title}"] if title else []) + lines + ["[/figure]"]
    return "\n".join(out)


def plane(prefix, corners, opts="[fill, gray]", label=None, at=None):
    L = [pt(f"{prefix}{i+1}", c, "[hidden]") for i, c in enumerate(corners)]
    L.append("polygon " + "".join(f"{prefix}{i+1}" for i in range(len(corners))) + " " + opts)
    if label:
        X, Y = P(*at)
        L.append(f"text ({X:.4f}, {Y:.4f}) {label}")
    return L


def text(xyz, s, dx=0.0, dy=0.0):
    X, Y = P(*xyz)
    return f"text ({X+dx:.4f}, {Y+dy:.4f}) {s}"
