import sys, math
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from q import sf
g = 9.8; d = math.radians
def full(v0, th):
    vx = v0 * math.cos(d(th)); vy = v0 * math.sin(d(th)); tu = vy / g
    return vx, vy, tu, vy**2 / (2 * g), 2 * tu, vx * 2 * tu
def land(vy, drop):  # time to fall to `drop` below launch
    return (vy + math.sqrt(vy**2 + 2 * g * drop)) / g
out = []
vx, vy, tu, H, T, R = full(20, 30)
out.append(("A", sf(vx, 3) == 17.3 and sf(vy, 3) == 10.0 and sf(tu, 3) == 1.02 and sf(H, 2) == 5.1 and sf(T, 3) == 2.04
            and sf(R, 3) == 35.3 and sf(400 * math.sin(d(60)) / g, 3) == 35.3))
rows = {th: full(20, th) for th in (30, 45, 60)}
tab = {30: (10.0, 2.04, 5.1, 35.3), 45: (14.1, 2.89, 10.2, 40.8), 60: (17.3, 3.53, 15.3, 35.3)}
okB = True
for th, (vy_, T_, H_, R_) in tab.items():
    r = rows[th]
    okB &= sf(r[1], 3) == vy_ and sf(r[4], 3) == T_ and sf(r[3], 3 if H_ >= 10 else 2) == H_ and sf(r[5], 3) == R_
# parametric curves land at y=0 at given t
okB &= abs(10 * 2.041 - 4.9 * 2.041**2) < 0.01 and abs(14.14 * 2.886 - 4.9 * 2.886**2) < 0.01 and abs(17.32 * 3.535 - 4.9 * 3.535**2) < 0.01
okB &= sf(10.0 * 3.53, 3) == 35.3 and sf(17.3 * 2.04, 3) == 35.3
out.append(("B", okB))
vx = 15 * math.cos(d(37)); vy = 15 * math.sin(d(37)); t = land(vy, 10)
out.append(("C", sf(vx, 3) == 12.0 and sf(vy, 3) == 9.03 and sf(t, 3) == 2.62 and sf(vx * t, 3) == 31.4
            and sf(vy - g * t, 3) == -16.7 and sf(vy**2 + 2 * g * 10, 3) == 277))
vx, vy, tu, H, T, R = full(18, 50)
out.append(("(a)", sf(vx, 3) == 11.6 and sf(vy, 3) == 13.8))
out.append(("(b)", sf(tu, 3) == 1.41 and sf(H, 2) == 9.7 and sf(T, 3) == 2.81 and sf(R, 3) == 32.6 and sf(18**2 * math.sin(d(100)) / g, 3) == 32.6))
out.append(("(c)", sf(vx, 3) == 11.6))
v0 = math.sqrt(120 * g / math.sin(d(50)))
r25, r65 = full(v0, 25), full(v0, 65)
out.append(("(d)", sf(v0, 2) == 39 and abs(r25[5] - 120) < 1e-6 and abs(r65[5] - 120) < 1e-6 and r65[4] > r25[4]))
vx = 12 * math.cos(d(30)); vy = 12 * math.sin(d(30)); t = land(vy, 1.8)
out.append(("(e)", sf(vx, 3) == 10.4 and sf(t, 3) == 1.47 and sf(vx * t, 3) == 15.3 and sf(math.sqrt(36 + 4 * 4.9 * 1.8), 3) == 8.44))
out.append(("mistakes 30/60", abs(full(20, 30)[5] - full(20, 60)[5]) < 1e-9))
out.append(("(f)", abs(full(20, 20)[5] - full(20, 70)[5]) < 1e-9 and full(20, 70)[3] > full(20, 20)[3] and full(20, 70)[4] > full(20, 20)[4]
            and sf(math.sin(d(40)), 3) == 0.643 and abs(math.sin(d(40)) - math.sin(d(140))) < 1e-12))
a, b = full(10, 40), full(20, 40)
out.append(("(g)", abs(b[3] / a[3] - 4) < 1e-9 and abs(b[4] / a[4] - 2) < 1e-9 and abs(b[5] / a[5] - 4) < 1e-9))
out.append(("(h)", sf(13.8 / 9.8, 3) == 1.41))
for n, ok in out:
    print(n, ok)
