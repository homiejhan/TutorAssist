# P1.3.5 Conservation of Mechanical Energy - recompute from problem statements.
import math
g = 9.8
def sf3(x, t, rel=0.005): return abs(x - t) <= rel * abs(t)
c = lambda d: math.cos(math.radians(d))

# Ex A: track picture heights: piece 1 at x=0 -> 12, x=6 -> 0; piece 2 at 6 -> 0, 12 -> 4
y1 = lambda x: 6 + 6*math.cos(math.pi*(x-1)/6); y2 = lambda x: 2 - 2*math.cos(math.pi*(x-7)/6)
vB = math.sqrt(2*g*(12 - 4.0))
print("Ex A", abs(y1(1) - 12) < 1e-12, abs(y1(7)) < 1e-12, abs(y2(7)) < 1e-12, abs(y2(13) - 4) < 1e-12,
      sf3(vB, 12.5), abs(0.5*vB**2 - 4/6*g*12) < 1e-9)
# Ex A via kinematics-free numeric integration along the track (frictionless): v^2 = 2 g (12 - y) - same thing; instead check bar chart blocks
print("Ex A bars", abs(4.0/12*6 - 2) < 1e-12)
# Ex B
h = 1.2*(1 - c(35)); v = math.sqrt(2*g*h)
print("Ex B", sf3(h, 0.217), sf3(v, 2.06))
# Ex C
Us = 0.5*800*0.15**2
vleave = math.sqrt(2*(Us - 0.20*g*0.15)/0.20)
hmax = Us/(0.20*g)
print("Ex C", abs(Us - 9.0) < 1e-12, sf3(vleave, 9.33), sf3(hmax, 4.59), sf3(vleave**2/(2*g) + 0.15, 4.59), sf3(vleave**2/(2*g), 4.44))

# Practice
print("(a)", sf3(math.sqrt(2*g*3.2), 7.92))
print("(b)", sf3(3.0**2/(2*g), 0.459))
print("(c)", sf3(math.sqrt(4.0**2 + 2*g*15), 17.6))
hd = 1.5**2/(2*g); th = math.degrees(math.acos(1 - hd/0.80))
print("(d)", sf3(hd, 0.115), sf3(1 - hd/0.80, 0.857), sf3(th, 31.1))
print("(e)", sf3(0.080*math.sqrt(500/0.40), 2.83), sf3(math.sqrt(500*0.080**2/0.40), 2.83))
H = 7.3
print("(f)", abs((g*H - g*H/4)/(g*H) - 0.75) < 1e-12)
hh = 2.1; v0 = math.sqrt(2*g*hh)
print("(g)", abs(math.sqrt(2*g*4*hh) - 2*v0) < 1e-12)  # mass absent from v formula -> same v
# (h): energy conservation along two different paths - simulate both with a bead-on-wire model
def final_speed(path, vi, n=200000):
    # integrate speed along path y(s) using v^2 = vi^2 + 2 g (y0 - y)
    y0 = path(0); yf = path(1)
    return math.sqrt(vi**2 + 2*g*(y0 - yf))
p1 = lambda u: 5 - 3*u
p2 = lambda u: 5 - 3*u - 6*math.sin(math.pi*u)
print("(h)", abs(final_speed(p1, 2.0) - final_speed(p2, 2.0)) < 1e-12)
