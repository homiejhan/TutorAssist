import math
import numpy as np

out = []
def chk(name, cond):
    out.append((name, bool(cond)))

lg = math.log10
# Key idea: log(a b^x) = log a + x log b  (Stewart Ex. 4.4.81, with ln) — symbolic check
import sympy as sp
a_, b_, x_ = sp.symbols('a b x', positive=True)
chk("identity log(ab^x)=log a + x log b", sp.simplify(sp.expand_log(sp.log(a_*b_**x_), force=True) - (sp.log(a_) + x_*sp.log(b_))) == 0)
chk("gold: 10^0.3 ~ 2", round(10**0.3, 2) == 2.00)

# Example A
x = np.arange(6.0); y = np.array([3.0, 5.1, 8.7, 14.7, 25.1, 42.6]); Y = np.log10(y)
chk("A log row", list(np.round(Y, 3)) == [0.477, 0.708, 0.940, 1.167, 1.400, 1.629])
chk("A differences", list(np.round(np.diff(Y), 3)) == [0.230, 0.232, 0.228, 0.232, 0.230])
m, k = np.polyfit(x, Y, 1)
chk("A regression 0.2304x+0.4773", round(m, 4) == 0.2304 and round(k, 4) == 0.4773)
chk("A b=1.700 a=3.00", round(10**m, 3) == 1.700 and round(10**k, 2) == 3.00)
chk("A check 3*1.7^5=42.6", round(3*1.7**5, 1) == 42.6)
chk("A graph window", max(Y) < 2 and 0.2304*6 + 0.4773 < 2)

# Example B
m = (0.7 - 3.5)/(10 - 2); k = 3.5 - m*2
chk("B slope -0.35 int 4.2", math.isclose(m, -0.35) and math.isclose(k, 4.2))
chk("B a=66.69 b=0.7047", round(math.exp(4.2), 2) == 66.69 and round(math.exp(-0.35), 4) == 0.7047)
chk("B 29.5% decrease", round((1-math.exp(-0.35))*100, 1) == 29.5)

# Example C
xc = np.array([1, 2, 4, 8, 16.0]); yc = np.array([2.5, 7.1, 20.0, 56.6, 160])
lx, ly = np.log10(xc), np.log10(yc)
chk("C logs", list(np.round(lx, 3)) == [0, 0.301, 0.602, 0.903, 1.204] and list(np.round(ly, 3)) == [0.398, 0.851, 1.301, 1.753, 2.204])
semi = [(ly[i+1]-ly[i])/(xc[i+1]-xc[i]) for i in range(4)]
chk("C semi slopes 0.45 0.23 0.11 0.06", [round(s, 2) for s in semi] == [0.45, 0.22, 0.11, 0.06])
loglog = [(ly[i+1]-ly[i])/(lx[i+1]-lx[i]) for i in range(4)]
chk("C loglog slopes ~1.50", all(abs(s-1.5) < 0.01 for s in loglog))
p, c = np.polyfit(lx, ly, 1)
chk("C p=1.50 a=2.50", round(p, 2) == 1.50 and round(10**c, 2) == 2.50)
chk("C check 2.5*16^1.5=160", math.isclose(2.5*16**1.5, 160))

# Example D
chk("D logs 1.301 3.301", round(lg(20), 3) == 1.301 and round(lg(2000), 3) == 3.301)
chk("D b=2.154", round(10**(1/3), 3) == 2.154 and math.isclose(20*10**(6/3), 2000))
chk("CM midpoint 31.6", round(10**1.5, 1) == 31.6)

# Practice
ya = np.array([5, 11, 24, 53, 117.0]); La = np.log10(ya)
chk("(a) logs", list(np.round(La, 3)) == [0.699, 1.041, 1.380, 1.724, 2.068])
chk("(a) diffs", list(np.round(np.diff(La), 3)) == [0.342, 0.339, 0.344, 0.344])
s = (La[-1]-La[0])/8
chk("(a) slope 0.171 b 1.48 a 5", round(s, 3) == 0.171 and round(10**s, 2) == 1.48 and round(10**La[0], 2) == 5.00)
chk("(a) check 24.2", round(5*(10**s)**4, 1) == 24.2)
chk("(b) 20.1(0.819)^x", round(math.exp(3), 1) == 20.1 and round(math.exp(-0.2), 3) == 0.819)
chk("(c) 100(1.12)^x 12.2%", round(10**0.05, 2) == 1.12 and round((10**0.05-1)*100, 1) == 12.2)
chk("(d) 5.01(2.00)^x", round(10**0.7, 2) == 5.01 and round(10**0.3, 2) == 2.00 and math.isclose((2.2-0.7)/5, 0.3))
chk("(e) 0.903 - 0.222x", round(lg(8), 3) == 0.903 and round(lg(0.6), 3) == -0.222)
chk("(f) 2.00 x^1.5", round(10**0.3, 2) == 2.00)
xg = np.array([2, 4, 8, 16.0]); yg = np.array([12, 6, 3, 1.5])
p, c = np.polyfit(np.log10(xg), np.log10(yg), 1)
chk("(g) p=-1, a=24", round(p, 6) == -1 and round(10**c, 6) == 24)
semi_g = [(lg(yg[i+1])-lg(yg[i]))/(xg[i+1]-xg[i]) for i in range(3)]
chk("(g) semi-log not linear", len({round(v, 4) for v in semi_g}) == 3)
chk("(g) log rows", list(np.round(np.log10(yg), 3)) == [1.079, 0.778, 0.477, 0.176])
chk("(h) 10^(1/4)=1.78", round(10**0.25, 2) == 1.78)

for n, ok in out:
    print(ok, n)
print("ALL TRUE" if all(ok for _, ok in out) else "SOME FALSE")
