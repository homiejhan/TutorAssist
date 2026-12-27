# P1.8.3 check (SI, g = 9.8)
g = 9.8
def close(x, y, rel=5e-3): return abs(x - y) <= rel*abs(y)
out = []
# pressure-difference derivation: (P0 + rho g h2 - P0 - rho g h1) A = rho g H A
rho, A, h1, H = 1000, 0.01, 0.3, 0.2
out.append(("derivation", close(((1e5 + rho*g*(h1 + H)) - (1e5 + rho*g*h1))*A, rho*A*H*g)))
out.append(("depth independent", close(((rho*g*(2*h1 + H)) - rho*g*2*h1)*A, rho*A*H*g)))
# Example A
Fb = 1000*2.0e-4*g; Fg = 0.54*g; FT = Fg - Fb
out.append(("A Fb", close(Fb, 1.96))); out.append(("A Fg", close(Fg, 5.29))); out.append(("A FT", close(FT, 3.33)))
out.append(("A ratio", close(Fb/Fg, 1000/2700) and close(1000/2700, 0.370)))
out.append(("A fbd scale 0.3/N", close(0.3*Fg, 1.59) and close(0.3*FT, 1.0) and close(0.3*Fb, 0.59)))
# Example B
frac = 600/1000; out.append(("B depth", close(frac*0.20, 0.12)))
Fb = 600*0.20**3*g; out.append(("B Fb", close(Fb, 47.0))); out.append(("B check", close(1000*0.2*0.2*0.12*g, Fb)))
# Example C
Fg = 2.0*g; Fb = 1000*8.0e-4*g; a = (Fg - Fb)/2.0
out.append(("C Fb", close(Fb, 7.84))); out.append(("C a", close(a, 5.88)))
out.append(("C check", close(g*(1 - 1000/(2.0/8.0e-4)), 5.88)))
out.append(("C fbd ratio", close(0.56/1.4, Fb/Fg)))
# Example D
Fb = 12.0 - 10.5; V = Fb/(1000*g); m = 12.0/g; rho = m/V
out.append(("D V", close(V, 1.53e-4))); out.append(("D rho", close(rho, 8.0e3))); out.append(("D m", close(m, 1.22)))
out.append(("D check", close(12.0/1.5, 8.0)))
# Practice
out.append(("(a)", close(1025*0.0050*g, 50.2)))
Fg = 3.0*g; Fb = 1000*1.2e-3*g; out.append(("(b)", close(Fg - Fb, 17.6)))
out.append(("(b) fbd 0.05/N", close(0.05*Fg, 1.47) and close(0.05*(Fg - Fb), 0.88) and close(0.05*Fb, 0.59)))
fr = 917/1025; out.append(("(c)", close(fr, 0.895) and close(1 - fr, 0.105, 2e-2)))
V = 0.40*0.25*0.10; Fbmax = 1000*V*g; load = Fbmax/g - 50*V
out.append(("(d) V", close(V, 0.010))); out.append(("(d) Fb", close(Fbmax, 98))); out.append(("(d) load", close(load, 9.5)))
Fg = 0.75*g; Fb = Fg - 5.39; out.append(("(e) Fg", close(Fg, 7.35))); out.append(("(e) rho", close(Fb/(2.5e-4*g), 800)))
Fb = 1.2*0.020*g; Fg = 0.010*g; out.append(("(f) Fb", close(Fb, 0.235))); out.append(("(f) T", close(Fb - Fg, 0.137)))
out.append(("(g)", close(1000*2e-3*g/(1000*1e-3*g), 2) and close(1200*1e-3*g/(1000*1e-3*g), 1.2)))
# (h) conceptual: floating => Fb = Fg, independent of fluid (CED 8.3); V_sub = m/rho smaller in denser fluid
m = 5.0; out.append(("(h)", m/1025 < m/1000))
for n, ok in out: print(ok, n)
print("ALL", all(ok for _, ok in out))
