# P1.3.3 Work-Energy Theorem - recompute from problem statements (independent routes where possible).
import math
g = 9.8
def sf3(x, t, rel=0.005): return abs(x - t) <= rel * abs(t)
c, s = lambda d: math.cos(math.radians(d)), lambda d: math.sin(math.radians(d))

# Ex A: kinematics route
a = 12 / 2.0; vA = math.sqrt(2 * a * 3.0)
print("Ex A", abs(vA - 6.0) < 1e-12 and abs(0.5*2.0*vA**2 - 36) < 1e-9)
# Ex B: kinematics route
aB = 0.60 * g; dB = 20**2 / (2 * aB)
print("Ex B", sf3(dB, 34.0), abs(0.60*1200*g - 7056) < 1e-6)
# Ex C: Newton route
FN = 10*g - 60*s(30); fk = 0.30*FN; aC = (60*c(30) - fk)/10; vC = math.sqrt(2*aC*5.0)
Wnet = 60*5*c(30) - fk*5
print("Ex C", abs(FN - 68) < 1e-9, abs(fk - 20.4) < 1e-9, sf3(60*5*c(30), 259.8, 1e-4), sf3(Wnet, 157.8, 1e-3), sf3(vC, 5.62), sf3(aC, 3.156, 1e-3))
# Ex D
KD = 0.5*0.145*30**2
print("Ex D", abs(KD - 65.25) < 1e-9, sf3(KD/0.12, 544), sf3(KD/0.24, 544/2))

# Practice
print("(a)", abs(math.sqrt(2*(20/4.0)*2.5) - 5.0) < 1e-12)
print("(b)", sf3(math.sqrt(2*g*5.0), 9.90))          # free-fall kinematics route
Wc = 0.5*0.80*(4.0**2 - 6.0**2)
print("(c)", abs(Wc + 8.0) < 1e-12, sf3(-Wc/9.0, 0.889))
print("(d)", sf3(25**2/(2*(6000/1500)), 78.1))        # kinematics: a = F/m
ae = (30*c(25) - 8.0)/5.0; ve = math.sqrt(2.0**2 + 2*ae*4.0)
print("(e)", sf3(ve, 5.89), sf3(30*4*c(25), 108.8, 1e-3), sf3(0.5*5*4 + 30*4*c(25) - 32, 86.8, 1e-3))
print("(f)", sf3(0.5*0.010*400**2/0.12, 6.67e3))
# (g): d = m v^2 / (2F); find F from the 18 m case with arbitrary mass
m = 1300.0; F = m*15**2/(2*18)
print("(g)", sf3(m*30**2/(2*F), 72), sf3(2*m*15**2/(2*F), 36))
# (h): v from F d vs 2F d/2 with arbitrary m, F, d
mm, FF, dd = 0.17, 3.3, 1.9
v1 = math.sqrt(2*FF*dd/mm); v2 = math.sqrt(2*(2*FF)*(dd/2)/mm)
print("(h)", abs(v1 - v2) < 1e-12)
