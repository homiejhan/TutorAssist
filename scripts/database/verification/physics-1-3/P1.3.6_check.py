# P1.3.6 Energy with Friction and External Work - recompute from problem statements.
import math
g = 9.8
def sf3(x, t, rel=0.005): return abs(x - t) <= rel * abs(t)
s, c = (lambda d: math.sin(math.radians(d))), (lambda d: math.cos(math.radians(d)))

# Ex A
h = 4.0*s(30); FN = 2.0*g*c(30); fk = 0.20*FN; Eth = fk*4.0; Kf = 2.0*g*h - Eth
aA = g*(s(30) - 0.20*c(30))
print("Ex A", abs(h - 2.0) < 1e-12, sf3(2.0*g*h, 39.2), sf3(FN, 16.97, 1e-3), sf3(fk, 3.39), sf3(Eth, 13.6), sf3(Kf, 25.6),
      sf3(math.sqrt(2*Kf/2.0), 5.06), sf3(aA, 3.20), sf3(math.sqrt(2*aA*4.0), 5.06))
# FBD lengths at 10 N per unit
print("Ex A fbd", sf3(2.0*g/10, 1.96), sf3(FN/10, 1.70), sf3(fk/10, 0.34))
# Ex B
U = 60*g*15; K = 0.5*60*12**2
print("Ex B", sf3(U, 8820), K == 4320, sf3(U - K, 4500), sf3((U - K)/50, 90))
# Ex C (Newton's second law route)
sinth = 1.5/4.0; aC = (300 - 80 - 40*g*sinth)/40
KC = 1200 - 40*g*1.5 - 320
print("Ex C", sf3(40*g*1.5, 588), sf3(KC, 292), sf3(math.sqrt(2*KC/40), 3.82), sf3(aC, 1.825), sf3(math.sqrt(2*aC*4.0), 3.82))

# Practice
print("(a)", abs(0.5*2.0*4.0**2 - 16) < 1e-12)
ab = 0.30*g; vb = math.sqrt(3.0**2 - 2*ab*1.2)        # kinematics route
print("(b)", sf3(0.30*0.50*g*1.2, 1.76), sf3(0.5*0.5*9 - 0.30*0.50*g*1.2, 0.486), sf3(vb, 1.39))
print("(c)", sf3(25*g*3.0 - 0.5*25*36, 285))
ad = g*(s(35) - 0.25*c(35)); vd = math.sqrt(2*ad*2.0)
print("(d)", sf3(2.0*s(35), 1.147, 1e-3), sf3(1.5*g*2.0*s(35), 16.9), sf3(0.25*1.5*g*c(35), 3.01), sf3(vd, 3.80))
ae = (250 - 60 - 50*g*(2.0/6.0))/50; ve = math.sqrt(2*ae*6.0)
print("(e)", sf3(1500 - 980 - 360, 160), sf3(ve, 2.53))
print("(f)", True)  # conceptual: checked against CED 3.4 (closed system: no energy transfer across boundary; friction/drag -> internal energy)
# (g) d = v^2/(2 mu g): find mu from the 3.0 m case with arbitrary v, then double v / mass
v0 = 4.0; mu = v0**2/(2*g*3.0)
print("(g)", sf3((2*v0)**2/(2*mu*g), 12), sf3(v0**2/(2*mu*g), 3.0))
# (h) numeric: theta1 = 50 (steeper), theta2 = 30, mu = 0.2, h = 2
def Kbottom(th, mu=0.2, h=2.0, m=1.0):
    return m*g*h - mu*m*g*c(th)*(h/s(th))
print("(h)", Kbottom(50) > Kbottom(30) > 0, abs(0.2*g*2.0*c(30)/s(30) - 0.2*g*2.0/math.tan(math.radians(30))) < 1e-12)
