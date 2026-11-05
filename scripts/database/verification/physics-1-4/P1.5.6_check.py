# P1.5.6 Newton's Second Law in Rotational Form — solve the coupled equations with sympy from each statement
from math import isclose
import sympy as sp
g = 9.8
def ok(name, got, want, rel=5e-3):
    got = float(got); print(name, isclose(got, want, rel_tol=rel, abs_tol=1e-9), round(got, 4))
a, T, T1, T2, al = sp.symbols('a T T1 T2 alpha')
# Example A
ok("A alpha 50", 0.50/0.010, 50); ok("A t 4.0", 200/50, 4.0)
# Example B: m=2, disk M=4 R=0.2
m, M, R = 2.0, 4.0, 0.20; I = 0.5*M*R**2
sol = sp.solve([m*g - T - m*a, T*R - I*al, a - R*al], [a, T, al])
ok("B I 0.080", I, 0.08); ok("B a 4.9", sol[a], 4.9); ok("B T 9.8", sol[T], 9.8); ok("B alpha 24.5", sol[al], 24.5)
# Example C: Atwood m1=3, m2=5, disk 2.0 kg R 0.10
m1, m2, M, R = 3.0, 5.0, 2.0, 0.10; I = 0.5*M*R**2
sol = sp.solve([T1 - m1*g - m1*a, m2*g - T2 - m2*a, (T2 - T1)*R - I*al, a - R*al], [a, T1, T2, al])
ok("C a 2.18", sol[a], 2.18); ok("C T1 35.9", sol[T1], 35.9); ok("C T2 38.1", sol[T2], 38.1)
ok("C T2-T1 = 1.0 a", sol[T2] - sol[T1], float(sol[a])); ok("C massless 2.45", (m2 - m1)*g/(m1 + m2), 2.45)
# (a)
ok("a alpha 5", 2.0/0.4, 5); ok("a omega 30", 5*6, 30)
# (b)
ok("b 6.00", (4.0 - 1.0)/0.5, 6.0)
# (c)
ok("c -3.60", 1.2*(0 - 15)/5.0, -3.6)
# (d)
I = 0.5*2.0*0.15**2; alp = 6.0*0.15/I
ok("d alpha 40", alp, 40); ok("d s 12", 0.15*0.5*alp*4, 12)
# (e) hoop M=3 R=0.25, m=1
m, M, R = 1.0, 3.0, 0.25; I = M*R**2
sol = sp.solve([m*g - T - m*a, T*R - I*al, a - R*al], [a, T, al])
ok("e a 2.45", sol[a], 2.45); ok("e T 7.35", sol[T], 7.35); ok("e alpha 9.80", sol[al], 9.8)
# (f) table 4.0 kg, disk pulley 2.0 kg (radius cancels: use R = 0.1), hanging 1.0 kg
R = 0.1; I = 0.5*2.0*R**2
sol = sp.solve([T1 - 4.0*a, 1.0*g - T2 - 1.0*a, (T2 - T1)*R - I*al, a - R*al], [a, T1, T2, al])
ok("f a 1.63", sol[a], 1.63); ok("f T1 6.53", sol[T1], 6.53); ok("f T2 8.17", sol[T2], 8.17)
# (g) rod: alpha = (M g L/2)/(M L^2/3)
Ms, Ls, gs = sp.symbols('M L g', positive=True)
alpha_rod = (Ms*gs*Ls/2)/(Ms*Ls**2/3)
print("g alpha = 3g/2L", sp.simplify(alpha_rod - 3*gs/(2*Ls)) == 0)
ok("g double L -> 1/2", float((alpha_rod.subs(Ls, 2*Ls)/alpha_rod).simplify()), 0.5)
ok("g double M -> 1", float((alpha_rod.subs(Ms, 2*Ms)/alpha_rod).simplify()), 1.0)
# (h) pulley 1 tension < mg (numeric instance: disk M=2, R=0.1, m=1)
m, I, R = 1.0, 0.01, 0.1
sol = sp.solve([m*g - T - m*a, T*R - I*al, a - R*al], [a, T, al])
print("h tension on pulley 1 < mg", float(sol[T]) < m*g, "alpha1 < alpha2", float(sol[al]) < m*g*R/I)
