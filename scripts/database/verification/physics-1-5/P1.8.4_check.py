# P1.8.4 check (SI)
import math
pi = math.pi
def close(x, y, rel=5e-3): return abs(x - y) <= rel*abs(y)
out = []
# picture: half diameter -> v2 = 4 v1 ; slugs 1.0 and 4.0 long
out.append(("picture ratio", close((2/1)**2, 4) and close((10.0 - 6.0)/(1.6 - 0.6), 4)))
# Example A
v2 = 1.5*(2.0/0.50)**2; out.append(("A v2", close(v2, 24)))
A1 = pi*0.010**2; Q = A1*1.5; out.append(("A A1", close(A1, 3.14e-4))); out.append(("A Q", close(Q, 4.71e-4)))
A2 = pi*0.0025**2; out.append(("A A2", close(A2, 1.96e-5))); out.append(("A check", close(A2*v2, Q)))
# Example B
t = 0.20/Q; out.append(("B t", close(t, 425))); out.append(("B min", close(t/60, 7.1, 1e-2)))
out.append(("B mdot", close(1000*Q, 0.471))); out.append(("B check", close(1000*Q*t, 200)))
# Example C
v = (12e-4*2.0)/(3*2.0e-4); out.append(("C v", close(v, 4.0)))
# Practice
Q = 0.050*0.80; out.append(("(a) Q", close(Q, 0.040))); out.append(("(a) mdot", close(1000*Q, 40))); out.append(("(a) t", close(12/Q, 300)))
out.append(("(b)", close(2.0*(3.0/1.5)**2, 8.0)))
A = 0.30e-3/12; out.append(("(c) A", close(A, 2.5e-5))); out.append(("(c) cm2", close(A*1e4, 0.25)))
d = 2*math.sqrt(A/pi)*100; out.append(("(c) d cm", close(d, 0.564)))
out.append(("(d)", close(0.30*3.0/2000, 4.5e-4)))
out.append(("(e)", close(0.50*(20*2.0)/(8.0*2.5), 1.0)))
out.append(("(f)(i)", close(1/3**2, 1/9))); out.append(("(f)(ii)", close(2*Q/0.050/(Q/0.050), 2)))
# (g) conceptual: A1 v1 = A2 v2 with fixed flow rate (CED 8.4)
out.append(("(g)", close(1.0e-4*1.0/0.5e-4, 2.0)))
v2 = 1.2*0.30**2/(4*0.10**2); out.append(("(h) v", close(v2, 2.7)))
qin = pi*0.15**2*1.2; qout = 4*pi*0.05**2*v2
out.append(("(h) check", close(qin, 0.0848) and close(qout, 0.0848)))
for n, ok in out: print(ok, n)
print("ALL", all(ok for _, ok in out))
