# P1.7.4 check (SI units, g = 9.8)
import math
g = 9.8
def close(x, y, rel=5e-3, ab=1e-12): return abs(x - y) <= max(rel*abs(y), ab)
out = []
# Example A
m, k, A = 0.50, 200.0, 0.10
E = 0.5*k*A**2; out.append(("A E", close(E, 1.0)))
vmax = math.sqrt(2*E/m); out.append(("A vmax", close(vmax, 2.0))); out.append(("A check", close(A*math.sqrt(k/m), 2.0)))
# Example B
x = 0.060; U = 0.5*k*x**2; K = E - U; v = math.sqrt(2*K/m)
out.append(("B U", close(U, 0.36))); out.append(("B K", close(K, 0.64))); out.append(("B v", close(v, 1.6)))
out.append(("B check", close(math.sqrt(k/m*(A**2 - x**2)), 1.6)))
# bar heights: E -> 4 units
out.append(("B bars", close(4*K/E, 2.56) and close(4*U/E, 1.44)))
# Example C
xe = A/math.sqrt(2); out.append(("C x", close(xe, 0.0707))); out.append(("C U at xe", close(0.5*k*0.0707**2, 0.50, 2e-3)))
out.append(("C A/2", close(0.5*k*(A/2)**2, 0.25) and close(E - 0.5*k*(A/2)**2, 0.75)))
# energy graph: U = 0.5*200*x^2 = 100 x^2 ; turning points at +-0.1 where 100x^2 = 1
out.append(("C graph U", close(0.5*k, 100) and close(100*0.1**2, 1.0)))
# Example D
m, l, th = 0.20, 1.5, math.radians(12)
h = l*(1 - math.cos(th)); out.append(("D h", close(h, 0.0328))); out.append(("D cos", close(math.cos(th), 0.9781, 1e-4)))
E = m*g*h; out.append(("D E", close(E, 0.0642))); v = math.sqrt(2*g*h); out.append(("D v", close(v, 0.80, 3e-3)))
out.append(("D check", close(math.sqrt(2*0.0642/0.20), 0.80, 3e-3)))
# Practice
m, k, A = 1.5, 600.0, 0.050
E = 0.5*k*A**2; out.append(("(a) E", close(E, 0.75))); out.append(("(a) vmax", close(A*math.sqrt(k/m), 1.0)))
x = 0.030; U = 0.5*k*x**2; K = E - U
out.append(("(b) U", close(U, 0.27))); out.append(("(b) K", close(K, 0.48))); out.append(("(b) v", close(math.sqrt(2*K/m), 0.80)))
Ac = 1.2*math.sqrt(0.40/90); out.append(("(c) A", close(Ac, 0.080))); out.append(("(c) back", close(0.5*90*Ac**2, 0.5*0.40*1.2**2)))
# (d) E = 9 units: U = E (x/A)^2 from U = 1/2 k x^2 with E = 1/2 k A^2; bars at +A, 0, A/3
kd, Ad = 37.0, 0.21; Ed = 0.5*kd*Ad**2; scale = 9/Ed
for xd, Uw, Kw in ((Ad, 9, 0), (0.0, 0, 9), (Ad/3, 1, 8)):
    Ud = 0.5*kd*xd**2*scale; Kd = 9 - Ud
    out.append(("(d) x=%.3f U=%g K=%g" % (xd, Uw, Kw), close(Ud, Uw, ab=1e-9) and close(Kd, Kw, ab=1e-9)))
h = 0.90*(1 - math.cos(math.radians(10))); out.append(("(e) h", close(h, 0.01367, 1e-3)))
out.append(("(e) v", close(math.sqrt(2*g*h), 0.518)))
# (f)
k, m, A = 50.0, 2.0, 0.1
E1 = 0.5*k*A**2; v1 = A*math.sqrt(k/m)
out.append(("(f)(i)", close(0.5*k*(2*A)**2/E1, 4) and close(2*A*math.sqrt(k/m)/v1, 2)))
out.append(("(f)(ii)", close(0.5*k*A**2/E1, 1) and close(A*math.sqrt(k/(4*m))/v1, 0.5)))
# (g) speed = vmax/2: K/E, U/E, and the position from x(t) = A cos(w t), v(t) = -A w sin(w t)
w_ = math.sqrt(k/m); tg = math.asin(0.5)/w_          # first instant |v| = vmax/2
xg, vg = A*math.cos(w_*tg), A*w_*math.sin(w_*tg)
out.append(("(g) |v| = vmax/2", close(vg, 0.5*v1)))
out.append(("(g) K = E/4", close(0.5*m*vg**2/E1, 0.25))); out.append(("(g) U = 3E/4", close(0.5*k*xg**2/E1, 0.75)))
out.append(("(g) x = 0.87 A", round(xg/A, 2) == 0.87 and close(xg/A, math.sqrt(3)/2)))
out.append(("(g) K = U at v = vmax/sqrt2 = 0.71 vmax", close(1/math.sqrt(2), 0.71, 5e-3)))
out.append(("(g) not half", abs(0.5*m*vg**2/E1 - 0.5) > 0.1))
# (h)
out.append(("(h)", close((0.080/0.10)**2, 0.64)))
for n, ok in out: print(ok, n)
print("ALL", all(ok for _, ok in out))
