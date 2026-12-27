import sys, math
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from q import sf
d = math.radians
def comp(A, th): return A * math.cos(d(th)), A * math.sin(d(th))
def mag_dir(x, y): return math.hypot(x, y), math.degrees(math.atan2(y, x))
out = []
ax, ay = comp(5.0, 37)
out.append(("A", sf(ax, 2) == 4.0 and sf(ay, 2) == 3.0 and sf(math.hypot(4.0, 3.0), 2) == 5.0 and round(math.degrees(math.atan(0.75))) == 37))
# B: 30 deg west of south = 240 deg from +x
bx, by = comp(12, 240)
out.append(("B", sf(bx, 2) == -6.0 and sf(by, 3) == -10.4 and sf(math.hypot(6.0, 10.4), 2) == 12))
cx, cy = comp(4.0, 120)
Rx, Ry = 6.0 + cx, cy
R, th = mag_dir(Rx, Ry)
out.append(("C", sf(cx, 2) == -2.0 and sf(cy, 3) == 3.46 and sf(R, 2) == 5.3 and round(th) == 41
            and abs(math.sqrt(36 + 16 - 48 * math.cos(d(60))) - R) < 1e-9))
v, th = mag_dir(12 / 4, 16 / 4)
out.append(("D", v == 5.0 and round(th) == 53 and math.hypot(12, 16) / 4 == 5.0))
vx, vy = comp(25, 40)
out.append(("(a)", sf(vx, 2) == 19 and sf(vy, 2) == 16))
bx, by = comp(150, 210)
out.append(("(b)", sf(bx, 2) == -130 and sf(by, 2) == -75))
v, th = mag_dir(-6.0, 8.0)
out.append(("(c)", v == 10 and round(th) == 127 and round(180 - th) == 53))
Ax, Ay = comp(10, 30); Bx, By = comp(6.0, 135)
R, th = mag_dir(Ax + Bx, Ay + By)
out.append(("(d)", sf(Ax, 3) == 8.66 and sf(Bx, 3) == -4.24 and sf(Ax + Bx, 3) == 4.42 and sf(Ay + By, 3) == 9.24
            and sf(R, 3) == 10.2 and round(th) == 64))
v, th = mag_dir((-6 - 2) / 4, (6 - 0) / 4)
out.append(("(e)", v == 2.5 and round(th) == 143 and round(180 - th) == 37))
out.append(("mistakes 3-4-5", 3 + 4 == 7 and math.hypot(3, 4) == 5))
res = [math.hypot(5.0 + 12.0 * math.cos(d(k)), 12.0 * math.sin(d(k))) for k in range(0, 361)]   # 12 m at every angle k to the 5 m
out.append(("(f)", 5.0 + 12.0 == 17.0 and 12.0 - 5.0 == 7.0 and math.hypot(5.0, 12.0) == 13.0
            and abs(max(res) - 17.0) < 1e-9 and abs(min(res) - 7.0) < 1e-9 and abs(res[90] - 13.0) < 1e-9))
x, y = 3.0, 1.7
out.append(("(g)", abs(math.hypot(2 * x, 2 * y) - 2 * math.hypot(x, y)) < 1e-12 and abs(math.atan2(2 * y, 2 * x) - math.atan2(y, x)) < 1e-12))
hx, hy = comp(300, 30)
R, th = mag_dir(hx, hy + 200)
out.append(("(h)", sf(hx, 4) == 259.8 and sf(hy + 200, 3) == 350 and sf(R, 3) == 436 and round(th) == 53))
out.append(("radians note", round(math.cos(37), 2) == 0.77 and round(math.cos(d(37)), 2) == 0.80))
for n, ok in out:
    print(n, ok)
