import math
import sympy as sp

x, t = sp.symbols('x t', real=True)
out = []
def chk(name, cond):
    out.append((name, bool(cond)))

eq = lambda e1, e2: sp.simplify(sp.expand_power_base(sp.powsimp(e1 - e2, force=True), force=True)) == 0
def same(e1, e2, var=x):
    return all(abs(float(e1.subs(var, v)) - float(e2.subs(var, v))) < 1e-9 * max(1, abs(float(e2.subs(var, v)))) for v in [-2.5, -1, 0, 0.7, 1, 3.3])

# Key idea / gold box
chk("2^(x+3)=8*2^x", same(2**(x+3), 8*2**x))
chk("1.18^(1/12)=1.01388", round(1.18**(1/12), 5) == 1.01389)
chk("1.015^12 -> 19.56%", round((1.015**12 - 1)*100, 2) == 19.56)

# Example A
chk("A 5*3^(x-2) = 5/9*3^x", same(5*3**(x-2), sp.Rational(5, 9)*3**x))
chk("A 4^(x+1.5)=8*4^x", same(4**(x+sp.Rational(3, 2)), 8*4**x))
chk("A graph 2^(x+2)=4*2^x and passes (-2,1),(0,4)", same(2**(x+2), 4*2**x) and 2**(-2+2) == 1 and 2**(0+2) == 4)
chk("A window y to 18 covers 2^(3+2)? no: max at x=2 ->16", 2**(2+2) == 16)

# Example B
m1 = 1.18**(1/12); q1 = 1.18**0.25
chk("B monthly 1.013888", round(m1, 6) == 1.013888)
chk("B 1.389%/month", round((m1-1)*100, 3) == 1.389)
chk("B quarterly 1.042247 / 4.225%", round(q1, 6) == 1.042247 and round((q1-1)*100, 3) == 4.225)
chk("B check back", round(1.013888**12, 4) == 1.18 and round(1.042247**4, 4) == 1.18)

# Example C
b = 2**(1/6); k = math.log(2)/6
chk("C b=1.12246", round(b, 5) == 1.12246 and round((b-1)*100, 2) == 12.25)
chk("C k=0.11552", round(k, 5) == 0.11552)
chk("C Q(6)=100", round(50*1.12246**6) == 100 and math.isclose(50*math.exp(k*6), 100))

# Example D
chk("D e^-0.045=0.955997", round(math.exp(-0.045), 6) == 0.955997)
chk("D 4.40%", round((1-math.exp(-0.045))*100, 2) == 4.40)
chk("D ln1.25=0.22314", round(math.log(1.25), 5) == 0.22314)

# Common mistakes
chk("CM 1.06^(1/12)=1.00487", round(1.06**(1/12), 5) == 1.00487)
chk("CM 5*3^2=45 vs 15^2=225", 5*3**2 == 45 and 15**2 == 225)
chk("CM e^0.05-1=5.13%", round((math.exp(0.05)-1)*100, 2) == 5.13)

# Practice
chk("(a) 2^(x+4)=16*2^x", same(2**(x+4), 16*2**x))
h = sp.symbols('h')
hs = sp.solve(sp.Eq(25*5**x, 5**(x-h)).subs(x, 0), h)
chk("(a) h=-2", hs == [-2])
chk("(b) 48*(1/2)^x", same(6*sp.Rational(1, 2)**(x-3), 48*sp.Rational(1, 2)**x))
chk("(c) 9^(x/2)=3^x", same(9**(x/2), 3**x))
chk("(c) 8*4^(x-1)=2^(2x+1)", same(8*4**(x-1), 2**(2*x+1)))
md = 1.08**(1/12)
chk("(d) 1.006434, 0.64%; 8/12 = 0.67", round(md, 6) == 1.006434 and round((md-1)*100, 2) == 0.64 and round(8/12, 2) == 0.67 and round(1.006434**12, 4) == 1.0800)
ye = 0.991**12
chk("(e) 0.897189, 10.28%", round(ye, 6) == 0.897189 and round((1-ye)*100, 2) == 10.28)
bf = math.exp(0.07)
chk("(f) 1.072508, 7.25%", round(bf, 6) == 1.072508 and round((bf-1)*100, 2) == 7.25)
chk("(g) ln0.85=-0.162519", round(math.log(0.85), 6) == -0.162519)
hf = 0.5**0.25
chk("(h) 0.840896, 15.91%", round(hf, 6) == 0.840896 and round((1-hf)*100, 2) == 15.91)
chk("(h) k=-0.173287", round(math.log(0.5)/4, 6) == -0.173287)
A = lambda tt: 300*0.5**(tt/4)
chk("(h) A(t+2)/A(t)=0.707107", all(round(A(tt+2)/A(tt), 6) == 0.707107 for tt in [0, 1.3, 5, 11]))

for n, ok in out:
    print(ok, n)
print("ALL TRUE" if all(ok for _, ok in out) else "SOME FALSE")
