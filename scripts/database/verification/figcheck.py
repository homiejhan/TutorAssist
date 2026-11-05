"""Recompute every labeled numeric angle in a lesson's [figure] blocks from the point constructions."""
import re, math, sys
def check(path):
    src = open(path).read()
    out = []
    for fig in re.findall(r'\[figure\](.*?)\[/figure\]', src, re.S):
        pts = {}
        for ln in fig.splitlines():
            ln = ln.strip()
            m = re.match(r'point (\w+) \(([-\d.]+), ([-\d.]+)\)', ln)
            if m: pts[m.group(1)] = (float(m.group(2)), float(m.group(3))); continue
            m = re.match(r'point (\w+) from (\w+) ([-\d.]+) at ([-\d.]+)', ln)
            if m:
                o = pts[m.group(2)]; r = float(m.group(3)); a = math.radians(float(m.group(4)))
                pts[m.group(1)] = (o[0] + r*math.cos(a), o[1] + r*math.sin(a)); continue
            m = re.match(r'angle (\w)(\w)(\w) ([\d.]+)°', ln)
            if m:
                A, B, C = (pts[m.group(i)] for i in (1, 2, 3))
                v1 = (A[0]-B[0], A[1]-B[1]); v2 = (C[0]-B[0], C[1]-B[1])
                ang = math.degrees(math.acos((v1[0]*v2[0]+v1[1]*v2[1]) / (math.hypot(*v1)*math.hypot(*v2))))
                out.append((f"angle {m.group(1)}{m.group(2)}{m.group(3)} labeled {m.group(4)} actual {ang:.1f}", abs(ang - float(m.group(4))) < 0.05))
    return out
if __name__ == "__main__":
    for path in sys.argv[1:]:
        for desc, ok in check(path): print(ok, desc)
