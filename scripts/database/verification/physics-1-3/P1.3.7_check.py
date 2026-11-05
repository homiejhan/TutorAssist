# P1.3.7 Power - recompute from problem statements.
import math
g = 9.8
def sf3(x, t, rel=0.005): return abs(x - t) <= rel * abs(t)

# Ex A
W = 70*g*4.5
print("Ex A", sf3(W, 3087, 1e-6), sf3(W/6.0, 515), sf3(W/6.0/746, 0.69, 0.01), sf3(W/15, 206), abs((W/6.0)/(W/15) - 2.5) < 1e-12)
# Ex B
print("Ex B", 600*25 == 15000)
# Ex C
Pout = 120*g*0.90; t12 = 12/0.90
print("Ex C", sf3(Pout, 1058, 1e-3), sf3(Pout/1500, 0.706), sf3(1500 - Pout, 442), sf3(t12, 13.3),
      sf3(120*g*12, 14100), sf3(1500*t12, 20000), sf3(120*g*12/(1500*t12), 0.706))
# Ex D (two routes)
dK = 0.5*1200*20**2
a = 20/8.0; F = 1200*a
print("Ex D", dK == 240000, dK/8.0 == 30000, a == 2.5, F == 3000, F*10 == 30000)

# Practice
print("(a)", sf3(500*g*20/25, 3920))
print("(b)", sf3(900*5.0*60, 2.70e5), sf3(5.0/60, 0.0833), sf3(900*5.0*60/3.6e6, 0.0750))
print("(c)", 25*8.0 == 200)
print("(d)", sf3(120*2.0*math.cos(math.radians(40)), 184))
print("(e)", sf3(0.5*1000*(25**2 - 10**2)/6.0, 4.38e4))
print("(f)", sf3(8.0*g*15/2000, 0.588))
m, h, t = 3.3, 7.7, 2.9
print("(g)", abs(((2*m)*g*h/(t/2)) / (m*g*h/t) - 4) < 1e-12)
# (h) 60 kg in 6.0 s vs 90 kg in 12 s, same rise h (any h): compare W and P = W/dt
h = 3.7
W60, W90 = 60*g*h, 90*g*h
P60, P90 = W60/6.0, W90/12
print("(h)", W90 > W60, sf3(W90/W60, 1.5, 1e-9), P60 > P90, sf3(P60/P90, 1.33), sf3(60/6.0, 10, 1e-9), sf3(90/12, 7.5, 1e-9))
