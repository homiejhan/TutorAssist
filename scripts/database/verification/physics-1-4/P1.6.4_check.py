# P1.6.4 Conservation of Angular Momentum — solve L_i = L_f from statements
from math import isclose, pi
import sympy as sp
def ok(name, got, want, rel=5e-3):
    got = float(got); print(name, isclose(got, want, rel_tol=rel, abs_tol=1e-12), round(got, 5))
w = sp.symbols('w')
# A
wf = sp.solve(3.6*2.0 - 1.2*w, w)[0]; ok("A wf 6.0", wf, 6.0); ok("A Ki 7.2", 0.5*3.6*4, 7.2); ok("A Kf 21.6", 0.5*1.2*float(wf)**2, 21.6)
# B: rod 0.30 kg 0.60 m center pin; clay 0.050 at 4.0 m/s at r = 0.30
Li = 0.05*4*0.3; If = 0.3*0.36/12 + 0.05*0.09; wf = Li/If
ok("B Li 0.060", Li, 0.06); ok("B If 0.0135", If, 0.0135); ok("B wf 4.44", wf, 4.44)
Ki = 0.5*0.05*16; Kf = 0.5*If*wf**2; ok("B Ki 0.40", Ki, 0.4); ok("B Kf 0.133", Kf, 0.133); ok("B lost 67%", 1 - Kf/Ki, 0.67, 0.01)
# C
If = 300 + 40*4
ok("C same 1.30", (360 + 240)/If, 1.30); ok("C opposite 0.261", (360 - 240)/If, 0.261)
# (a)
ok("a 3.75", 4*1.5/1.6, 3.75)
# (b)
wf = 0.04*50/0.1; ok("b wf 20", wf, 20); Ki = 0.5*0.04*2500; Kf = 0.5*0.1*wf**2; ok("b lost 60%", (Ki - Kf)/Ki, 0.6)
# (c)
ok("c 0.673", 30*4*1.5/(200 + 30*1.5**2), 0.673)
# (d)
If = 1.2*0.81/3 + 0.1*0.81; ok("d If 0.405", If, 0.405); ok("d 1.33", 0.1*6*0.9/If, 1.33)
# (e)
ok("e +3.00", (0.3*8 + 0.1*-12)/0.4, 3.0)
# (f) I ∝ R^2, L const
R = 1.0; I1 = 0.4*R**2; I2 = 0.4*(R/2)**2
ok("f I x1/4", I2/I1, 0.25); ok("f w x4", I1/I2, 4); ok("f T x1/4", I2/I1, 0.25)
# (g) numeric instance: K = L^2/(2I) increases as I decreases at fixed L
L = 6.0; print("g K increases", L**2/(2*1.5) > L**2/(2*3.0))
# (h)
ok("h -0.360", -60*1.2*2.5/500, -0.36)
