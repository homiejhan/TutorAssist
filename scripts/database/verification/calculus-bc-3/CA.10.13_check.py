from sympy import *
import math
x, t = symbols('x t')
def say(label, ok): print(label, bool(ok))
def taylor(f, a, n):
    return sum(diff(f, x, k).subs(x, a)/factorial(k)*(x-a)**k for k in range(n+1))
def maxabs(expr, lo, hi, N=2001):
    return max(abs(float(expr.subs(t, lo + (hi-lo)*i/(N-1)))) for i in range(N))

# Example A
P4 = taylor(cos(x), 0, 4)
say('A P4', expand(P4) == 1 - x**2/2 + x**4/24)
say('A f5 = -sin', simplify(diff(cos(x),x,5) + sin(x)) == 0)
bA = 0.5**5/120
say('A bound', abs(bA - 0.0002604) < 5e-8)
say('A P4(.5)', abs(float(P4.subs(x,0.5)) - 0.877604) < 5e-7 and abs(math.cos(0.5) - 0.877583) < 5e-7)
errA = abs(math.cos(0.5) - float(P4.subs(x,0.5)))
say('A err', abs(errA - 0.000022) < 5e-7 and errA < bA)
# Example B
P3 = taylor(exp(x), 0, 3)
say('B P3(.5)', abs(float(P3.subs(x,0.5)) - 1.645833) < 5e-7)
say('B M=2 valid', math.exp(0.5) < 2 and math.e < 4)
bB = 2*0.5**4/24
say('B bound', abs(bB - 0.00521) < 5e-6)
errB = math.exp(0.5) - float(P3.subs(x,0.5))
say('B err', abs(errB - 0.002888) < 5e-7 and errB < bB and abs(math.exp(0.5)-1.648721) < 5e-7)
# Example C
P2 = taylor(log(x), 1, 2)
say('C P2', simplify(P2 - ((x-1) - (x-1)**2/2)) == 0)
f3 = diff(log(t), t, 3)
say('C f3 = 2/t^3', simplify(f3 - 2/t**3) == 0)
say('C M=2', abs(maxabs(f3, 1, 1.2) - 2) < 1e-12)
bC = 2*0.2**3/6
say('C bound', abs(bC - 0.00267) < 5e-6)
errC = math.log(1.2) - 0.18
say('C err', abs(float(P2.subs(x,1.2)) - 0.18) < 1e-12 and abs(errC - 0.00232) < 5e-6 and errC < bC and abs(math.log(1.2) - 0.182322) < 5e-7)
say('mistake ln on [0.8,1]', abs(maxabs(f3, 0.8, 1) - 3.91) < 0.005)
say('mistake 1.6 too small', math.exp(0.5) > 1.6)
# Example D
nD = [k for k in range(1,20) if 3/math.factorial(k+1) < 0.001][0]
say('D n=6', nD == 6 and math.factorial(6) == 720 and math.factorial(7) == 5040)
P6 = sum(1/math.factorial(k) for k in range(7))
say('D P6(1)', abs(P6 - 2.718056) < 5e-7 and abs((math.e - P6) - 0.000226) < 5e-7)
say('D bound valid', math.e - P6 < 3/5040)

# (a)
P3 = taylor(exp(x),0,3)
err = math.exp(0.2) - float(P3.subs(x,0.2))
ba = 1.25*0.2**4/24
say('(a) M', math.exp(0.2) < 1.25)
say('(a) bound 8.3e-5', abs(ba - 8.3e-5) < 5e-7 and err < ba)
print('   (a) true error =', err)
say('(a) true err ~0.000069', abs(err - 0.000069) < 5e-7)
# (b)
say('(b) P3 sin', expand(taylor(sin(x),0,3)) == x - x**3/6)
say('(b) f4 = sin', simplify(diff(sin(x),x,4) - sin(x)) == 0)
say('(b) bound', abs(0.4**4/24 - 1.067e-3) < 5e-7 and abs(0.4**4 - 0.0256) < 1e-12 and 0.4**4/24 <= 0.00107)
say('(b) actual within', max(abs(math.sin(v) - (v - v**3/6)) for v in [i*0.4/100 for i in range(-100,101)]) <= 0.4**4/24)
# (c)
f2 = diff(sqrt(1+t), t, 2)
say('(c) f2', simplify(f2 + Rational(1,4)*(1+t)**Rational(-3,2)) == 0)
say('(c) M=1/4', abs(maxabs(f2, 0, 0.1) - 0.25) < 1e-12)
say('(c) bound', abs(0.25/2*0.01 - 0.00125) < 1e-15)
errc = 1.05 - math.sqrt(1.1)
say('(c) err', abs(math.sqrt(1.1) - 1.048809) < 5e-7 and abs(errc - 0.00119) < 5e-6 and errc < 0.00125)
# (d)
say('(d)', 6*0.5**4/24 == 0.015625 and 0.015625 < 0.02)
# (e)
ne = [k for k in range(1,20) if 1/math.factorial(k+1) < 0.0001][0]
say('(e) n=7', ne == 7)
say('(e) P7', expand(taylor(sin(x),0,7)) == x - x**3/6 + x**5/120 - x**7/5040)
say('(e) actual ok', abs(math.sin(1) - (1 - 1/6 + 1/120 - 1/5040)) < 0.0001)
# (f)
P2 = taylor(1/x, 2, 2)
say('(f) P2', simplify(P2 - (Rational(1,2) - (x-2)/4 + (x-2)**2/8)) == 0)
say('(f) P2(2.2)', abs(float(P2.subs(x, 2.2)) - 0.455) < 1e-12)
f3 = diff(1/t, t, 3)
say('(f) M=3/8', abs(maxabs(f3, 2, 2.2) - 0.375) < 1e-12)
bf = 0.375/6*0.2**3
say('(f) bound 0.0005', abs(bf - 0.0005) < 1e-12)
say('(f) err', abs(0.455 - 1/2.2) < bf and abs(1/2.2 - 0.454545) < 5e-7)
# (g)
say('(g) n=10', abs(2**11/math.factorial(11) - 5.1e-5) < 5e-7 and math.factorial(11) == 39916800)
say('(g) -> 0', limit(2**(t+1)/gamma(t+2), t, oo) == 0)
