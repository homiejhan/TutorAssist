import sys, math
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from q import Q, sf, same, dims, M, KG, S, MPS, MPS2, N

km, h, cm, g_, mg, nm, us, L = 1000 * M, 3600 * S, 0.01 * M, 1e-3 * KG, 1e-6 * KG, 1e-9 * M, 1e-6 * S, 1e-3 * M**3
out = []
# Example A
out.append(("A(i)", same(632 * nm, Q(6.32e-7, m=1))))
out.append(("A(ii)", same(325 * mg, Q(3.25e-4, kg=1))))
out.append(("A(iii)", sf(3.6e6, 2) == 3.6e6))
# Example B
vB = 108 * km / h
out.append(("B", same(vB, 30.0 * MPS) and abs(108 / 3.6 - 30) < 1e-12))
# Example C
rho = 2.70 * g_ / cm**3
out.append(("C", same(rho, Q(2700, m=-3, kg=1))))
# Example D: units of v^2/(2a) is m, of v/(2a) is s; value 60 m to 2 s.f.
v, a = 30.0 * MPS, 7.5 * MPS2
d1, d2 = v**2 / (2 * a), v / (2 * a)
out.append(("D units", dims(d1, m=1) and dims(d2, s=1)))
out.append(("D value", sf(d1.v, 2) == 60.0))
# Practice
out.append(("(a)(i)", same(532 * nm, Q(5.32e-7, m=1))))
out.append(("(a)(ii)", same(2.2 * us, Q(2.2e-6, s=1), 2)))
out.append(("(a)(iii)", 1.5 * 1e6 == 1.5e6))
out.append(("(a)(iv)", same(45 * mg, Q(4.5e-5, kg=1), 2)))
vb = 29.0 * MPS
out.append(("(b)", sf((vb / (km / h)).v, 3) == 104))
out.append(("(c)", same(95.0 * cm**2, Q(9.50e-3, m=2))))
V = 2.0 * L
out.append(("(d) vol", same(V, Q(2.0e-3, m=3), 2)))
out.append(("(d) mass", same(Q(1000, kg=1, m=-3) * V, 2.0 * KG, 2)))
hh, gg, vv = 1 * M, 1 * MPS2, 1 * MPS
out.append(("(e)", dims((2 * hh / gg).sqrt(), s=1) and dims(2 * hh / gg, s=2) and dims(hh / vv, s=1)))
# (f) k = F/x has N/m = kg/s^2; N*m*m would not be a force
k = (1 * N) / (1 * M)
out.append(("(f)", dims(k, kg=1, s=-2) and not dims((1 * N * M) * (1 * M), m=1, kg=1, s=-2)))
out.append(("mistakes 1.25/0.80", sf(1.25 / 0.80, 2) == 1.6))
out.append(("(g)(i)", sf(((1.85 * M) / (0.60 * S)).v, 2) == 3.1 and dims((1.85 * M) / (0.60 * S), m=1, s=-1)))
out.append(("(g)(ii)", round(2.38 + 0.6, 1) == 3.0))
mm = 1e-3 * M
out.append(("gold box", abs((M**2 / cm**2).v - 1e4) < 1e-6 and abs((M**3 / cm**3).v - 1e6) < 1e-3))
out.append(("(h)", abs((M / mm).v - 1e3) < 1e-9 and abs((M**2 / mm**2).v - 1e6) < 1e-3))
out.append(("(h) vol", abs((M**3 / mm**3).v - 1e9) < 1 and same(0.25 * M**3 / mm**3, 2.5e8, 2)))
for name, ok in out:
    print(name, ok)
