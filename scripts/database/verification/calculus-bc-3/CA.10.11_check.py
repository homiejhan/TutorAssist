from sympy import *
import math
n = symbols('n', positive=True, integer=True)
def say(label, ok): print(label, bool(ok))
def psum(f, a, b): return sum(f(k) for k in range(a, b+1))

# figure values: alternating harmonic partial sums
S = [psum(lambda k: (-1)**(k+1)/k, 1, m) for m in range(1,5)]
say('fig S1..S4', [round(v,4) for v in S] == [1.0, 0.5, 0.8333, 0.5833] and abs(math.log(2)-0.6931) < 1e-4)

# Example A
S5 = psum(lambda k: (-1)**(k+1)/k**3, 1, 5)
Sx = 0.75*float(zeta(3))
say('A S5', abs(S5 - 0.904412) < 1e-6)
say('A bound 1/216', abs(1/216 - 0.00463) < 1e-5)
say('A exact sum 3/4 zeta3', abs(Sx - 0.901543) < 1e-6 and abs(float(Sum((-1)**(n+1)/n**3,(n,1,oo)).doit()) - Sx) < 1e-12)
say('A error negative, smaller', Sx - S5 < 0 and abs(Sx - S5) < 1/216 and abs((Sx-S5) + 0.00287) < 1e-5)

# Example B
need = [k for k in range(1,50) if 1/((k+1)*2**(k+1)) < 0.001][0]
say('B n=7', need == 7 and 7*2**7 == 896 and 8*2**8 == 2048)
S7 = psum(lambda k: (-1)**(k+1)/(k*2**k), 1, 7)
say('B S7', abs(S7 - 0.405804) < 1e-6)
say('B ln1.5', abs(math.log(1.5) - 0.405465) < 1e-6 and abs(float(Sum((-1)**(n+1)/(n*2**n),(n,1,oo)).doit()) - math.log(1.5)) < 1e-12)
say('B err', abs((S7 - math.log(1.5)) - 0.000338) < 1e-6 and S7 > math.log(1.5) and abs(1/2048 - 0.000488) < 1e-6)

# Example C
sizes = [1/math.factorial(2*k+1) for k in range(5)]
first = [k for k in range(10) if 1/math.factorial(2*k+1) < 0.00005][0]
say('C first n=4', first == 4)
approx = psum(lambda k: (-1)**k/math.factorial(2*k+1), 0, 3)
say('C approx', abs(approx - 0.841468) < 1e-6 and abs(math.sin(1) - 0.841471) < 1e-6)
say('C error', 0 < math.sin(1) - approx < 1/math.factorial(9) and abs((math.sin(1)-approx) - 0.0000027) < 1e-7)

# Example D
S3 = 1 + 1/4 + 1/9
say('D', abs(math.pi**2/6 - S3 - 0.284) < 0.001 and (math.pi**2/6 - S3) > 4*0.0625)

# (a)
say('(a) S4 115/144', Rational(1) - Rational(1,4) + Rational(1,9) - Rational(1,16) == Rational(115,144))
Sa = math.pi**2/12
say('(a) under, < 1/25', 0 < Sa - 115/144 < 1/25)
# (b)
S5b = psum(lambda k: (-1)**(k+1)/math.factorial(k), 1, 5)
say('(b) bound 1/720, over', abs((1-math.exp(-1)) - S5b) < 1/720 and S5b > 1 - math.exp(-1))
# (c)
nc = [k for k in range(1,2000) if 1/(2*k+1) < 0.001][0]
say('(c) 500', nc == 500)
# (d)
Sd = sum(Rational((-1)**k, math.factorial(k)*2**k) for k in range(5))
say('(d) 233/384', Sd == Rational(233,384) and abs(float(Sd) - 0.60677) < 1e-5)
first = [k for k in range(10) if 1/(math.factorial(k)*2**k) < 0.001][0]
say('(d) first n=5', first == 5)
say('(d) err', abs(math.exp(-0.5) - float(Sd)) < 1/3840)
# (e)
say('(e) sign +', (-1)**(11+1) == 1)
say('(e) interval', abs(0.6312 + 0.0040 - 0.6352) < 1e-12)
# (f)
tail = Sum(Rational(1,3)**n, (n,6,oo)).doit()
say('(f) tail 1/486', tail == Rational(1,486) and tail > Rational(1,729))
# (g)
fx = lambda k: (-1)**k*Rational(1,2)**k/(k+1)**2
say('(g) 65/72', fx(0)+fx(1)+fx(2) == Rational(65,72))
say('(g) next 1/128', abs(fx(3)) == Rational(1,128))
true = sum(float(fx(k)) for k in range(200))
say('(g) within 0.01', abs(true - 65/72) < 1/128 < 0.01)
say('(g) decreasing', all(abs(fx(k)) > abs(fx(k+1)) for k in range(50)))
