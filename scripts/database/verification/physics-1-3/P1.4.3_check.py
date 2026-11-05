# P1.4.3 Conservation of Linear Momentum - recompute from problem statements.
def sf3(x, t, rel=0.005): return abs(x - t) <= rel * abs(t)
g = 9.8

# Ex A
vr = -(0.010*600)/4.0
print("Ex A", abs(vr + 1.5) < 1e-12, abs(0.010*600 + 4.0*vr) < 1e-12)
# Ex B
vA = -(40*3.0)/60
K = 0.5*40*3.0**2 + 0.5*60*vA**2
print("Ex B", abs(vA + 2.0) < 1e-12, abs(K - 300) < 1e-9, abs(40*3.0 - 60*abs(vA)) < 1e-12)
# Ex C
vc = (3.0*2.0 - 1.0*5.0)/2.0
print("Ex C", abs(vc - 0.50) < 1e-12, abs((1.0*5.0 + 2.0*vc)/3.0 - 2.0) < 1e-12)
# Ex D
dp = 0.50*g*1.0
print("Ex D", abs(dp - 4.9) < 1e-12, sf3(dp/5.97e24, 8.2e-25))

# Practice
print("(a)", abs(-(5.0*90)/150 + 3.0) < 1e-12)
print("(b)", abs(-(2.0*6.0)/80 + 0.15) < 1e-12)
print("(c)", abs(-(0.50*-1.2)/1.5 - 0.40) < 1e-12)
vd = (5.0*4.0 - 2.0*12)/3.0
print("(d)", sf3(vd, -1.33), abs((2.0*12 + 3.0*vd)/5.0 - 4.0) < 1e-12)
ve = (200*2.0 - 50*(-3.0))/150
print("(e)", sf3(ve, 3.67))
print("(f)", sf3(0.20*g*1.5, 2.94))   # (ii) conceptual: gravity internal to ball+Earth (CED 4.3)
mb, vb, M = 0.01, 400.0, 3.5
v0 = mb*vb/M
print("(g)", abs((2*mb*vb/M)/v0 - 2) < 1e-12, abs((mb*vb/(2*M))/v0 - 0.5) < 1e-12)
mB = 45.0; mA = 2*mB; pB = 90.0
vB = pB/mB; vA = pB/mA
print("(h)", abs(vB/vA - 2) < 1e-12, abs((0.5*mB*vB**2)/(0.5*mA*vA**2) - 2) < 1e-12)
