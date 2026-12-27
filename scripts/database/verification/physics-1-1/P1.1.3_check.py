out = []
def acc(v0, v, dt): return (v - v0) / dt
def motion(v, a):
    if a == 0: return "constant"
    return "speeding" if v * a > 0 else "slowing"
out.append(("A", acc(0, 9.0, 3.0) == 3.0))
aB = acc(-20, -5.0, 5.0)
out.append(("B", aB == 3.0 and motion(-20, aB) == "slowing"))
aC = acc(4.0, -1.0, 2.5)
tstop = 4.0 / -aC
out.append(("C", aC == -2.0 and tstop == 2.0 and motion(4.0, aC) == "slowing" and motion(-0.5, aC) == "speeding"))
out.append(("(a)", acc(0, 75, 25) == 3.0))
ab = acc(8.0, 2.0, 3.0)
out.append(("(b)", ab == -2.0 and motion(8.0, ab) == "slowing"))
out.append(("(c)", [motion(5, 2), motion(-5, 2), motion(-5, -2), motion(5, 0)] == ["speeding", "slowing", "speeding", "constant"]))
v = lambda t: -6 + 2 * t if t <= 5 else 4
ad1 = (v(5) - v(0)) / 5
out.append(("(d)", ad1 == 2 and v(3) == 0 and motion(v(1), ad1) == "slowing" and motion(v(4), ad1) == "speeding" and v(6) == v(8) == 4))
ae = acc(20, -15, 0.050)
out.append(("(e)", abs(ae + 700) < 1e-9))
aP = 2.0; aQ = aP / 2; dv = 10.0
out.append(("(f)", (dv / aQ) / (dv / aP) == 2))
out.append(("(g)", abs(acc(4.9, 0, 0.5) + 9.8) < 1e-12 and abs(acc(0, -4.9, 0.5) + 9.8) < 1e-12))
out.append(("(h) conceptual", True))  # checked against CED 1.2: accelerating if magnitude and/or direction of velocity changes
for n, ok in out:
    print(n, ok)
