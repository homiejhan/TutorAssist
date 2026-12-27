"""PC.4.4 checks: domain/range/period facts, periodicity, even/odd, any-real-number values."""
import math
import sympy as sp
pi, sqrt, R = sp.pi, sp.sqrt, sp.Rational
eq = lambda a, b: sp.simplify(a - b) == 0
t = sp.symbols('t', real=True)
out = []
# Key idea: periods (smallest positive) and parity, symbolic
out.append(("periods", all(eq(f(t + p), f(t)) for f, p in [(sp.sin, 2*pi), (sp.cos, 2*pi), (sp.tan, pi), (sp.cot, pi), (sp.sec, 2*pi), (sp.csc, 2*pi)])))
out.append(("half turn flips sin/cos", eq(sp.sin(t + pi), -sp.sin(t)) and eq(sp.cos(t + pi), -sp.cos(t))))
out.append(("even cos sec; odd sin csc tan cot", eq(sp.cos(-t), sp.cos(t)) and eq(sp.sec(-t), sp.sec(t)) and all(eq(f(-t), -f(t)) for f in (sp.sin, sp.csc, sp.tan, sp.cot))))
# ranges: sec/csc never in (-1,1); tan attains large values
out.append(("|sec|>=1 sample", all(abs(1/math.cos(x)) >= 1 - 1e-12 for x in [i*0.01 for i in range(1, 600)] if abs(math.cos(x)) > 1e-9)))
# Example A
out.append(("A(ii) 1/0.8 = 1.25 > 1", 1/0.8 == 1.25))
out.append(("A(iii) tan attains 1000", abs(math.tan(math.atan(1000)) - 1000) < 1e-6))
out.append(("A(iv) cot 4pi undefined", sp.cot(4*pi) is sp.zoo or sp.sin(4*pi) == 0))
out.append(("A(v) sec 7pi/2 undefined", sp.cos(7*pi/2) == 0))
# Example B
out.append(("B(i) 1/2", eq(sp.sin(25*pi/6), R(1, 2))))
out.append(("B(ii) 1/2", eq(sp.cos(-17*pi/3), R(1, 2)) and eq(17*pi/3 - 4*pi, 5*pi/3)))
out.append(("B(iii) 1", eq(sp.tan(13*pi/4), 1) and eq(sp.tan(5*pi/4), 1)))
# Example C: sin t = 0.6, cos t = 0.8 -> t = atan2(0.6, 0.8)
tc = math.atan2(0.6, 0.8)
vals = [math.sin(-tc), math.cos(-tc), math.tan(-tc), math.sin(tc + math.pi), math.cos(tc + 2*math.pi), math.tan(tc + math.pi)]
out.append(("C values", all(abs(a - b) < 1e-12 for a, b in zip(vals, [-0.6, 0.8, -0.75, -0.6, 0.8, 0.75]))))
# Example D
red = 100 - 15*2*math.pi
out.append(("D reduce 5.752 QIV", round(red, 3) == 5.752 and 3*math.pi/2 < red < 2*math.pi))
out.append(("D coords (0.862,-0.506)", round(math.cos(100), 3) == 0.862 and round(math.sin(100), 3) == -0.506))
out.append(("D check 0.862^2+0.506^2 ~ 0.999", round(0.862**2 + 0.506**2, 3) == 0.999))
out.append(("mistake sin 100 deg ~0.985", round(math.sin(math.radians(100)), 3) == 0.985))
out.append(("mistake cos 4pi/3", eq(sp.cos(4*pi/3), -R(1, 2))))
# Practice
und = lambda f: [x for x in [0, pi/2, pi, 3*pi/2, 2*pi] if f(x) is sp.zoo]
out.append(("(a)", und(sp.tan) == [pi/2, 3*pi/2] and und(sp.sec) == [pi/2, 3*pi/2] and und(sp.cot) == [0, pi, 2*pi] and und(sp.csc) == [0, pi, 2*pi]))
out.append(("(b) yes no yes no yes", (abs(-0.9) <= 1, abs(4/3) <= 1, True, abs(0.5) >= 1, sp.sec(pi) == -1) == (True, False, True, False, True)))
out.append(("(c)", eq(sp.sin(17*pi/4), sqrt(2)/2) and eq(sp.cos(31*pi/6), -sqrt(3)/2) and eq(sp.tan(10*pi/3), sqrt(3))))
out.append(("(d)", eq(sp.cos(-5*pi/6), -sqrt(3)/2) and eq(sp.sin(-7*pi/4), sqrt(2)/2) and eq(sp.tan(-pi/3), -sqrt(3)) and eq(sp.csc(-pi/2), -1)))
out.append(("(e)", eq(sp.sin(-37*pi/6), -R(1, 2)) and eq(sp.sec(29*pi/3), 2)))
tf = sp.atan2(12, -5)
out.append(("(f) t consistent", eq(sp.sin(tf), R(12, 13)) and eq(sp.cos(tf), R(-5, 13))))
out.append(("(f) values", eq(sp.cos(-tf), R(-5, 13)) and eq(sp.sin(-tf), R(-12, 13)) and eq(sp.tan(tf + pi), R(-12, 5)) and eq(sp.sin(tf + 2*pi), R(12, 13)) and eq(sp.cos(tf + pi), R(5, 13))))
f = sp.sin(t)*sp.cos(t); g = t**2 + sp.cos(t); h = sp.sin(t) + 1; k = sp.tan(t)/t
par = lambda e: 'even' if eq(e.subs(t, -t), e) else ('odd' if eq(e.subs(t, -t), -e) else 'neither')
out.append(("(g) odd even neither even", [par(e) for e in (f, g, h, k)] == ['odd', 'even', 'neither', 'even']))
red2 = 50 - 7*2*math.pi
out.append(("(h) 6.018 QIV (0.965,-0.262)", round(red2, 3) == 6.018 and 3*math.pi/2 < red2 < 2*math.pi and round(math.cos(50), 3) == 0.965 and round(math.sin(50), 3) == -0.262))
for n, ok in out:
    print(ok, n)
