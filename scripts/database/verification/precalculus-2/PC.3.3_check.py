import math
import numpy as np
import sympy as sp

out = []
def chk(name, cond):
    out.append((name, bool(cond)))

def two_point(x1, y1, x2, y2):
    b = (y2 / y1) ** (1 / (x2 - x1))
    return y1 / b ** x1, b

def expreg(x, y):
    x = np.array(x, float); y = np.array(y, float)
    m, c = np.polyfit(x, np.log(y), 1)
    return math.exp(c), math.exp(m), np.corrcoef(x, np.log(y))[0, 1]

# Example A
a, b = two_point(2, 20000, 5, 10240)
chk("A b=0.8", math.isclose(b, 0.8))
chk("A a=31250", math.isclose(a, 31250))
chk("A V(8)=5242.88", round(a * b ** 8, 2) == 5242.88)
chk("A point-ratio agrees", math.isclose(20000 * 0.8 ** (7 - 2), a * b ** 7))
chk("A check V(5)", math.isclose(31250 * 0.8 ** 5, 10240) and math.isclose(0.8 ** 5, 0.32768))

# Example B
cnt = [150, 252, 423, 711, 1195]
rat = [cnt[i + 1] / cnt[i] for i in range(4)]
chk("B ratios 1.680 1.679 1.681 1.681", [round(r, 3) for r in rat] == [1.680, 1.679, 1.681, 1.681])
bh = 1.68 ** (1 / 3)
chk("B b=1.1888, 18.88%", round(bh, 4) == 1.1888 and round((bh - 1) * 100, 2) == 18.88)
chk("B check 150*1.68^4=1194.9", round(150 * 1.68 ** 4, 1) == 1194.9)

# Example C
xC = [0, 1, 2, 3, 4, 5, 6]; yC = [4.1, 5.3, 6.6, 8.8, 11.0, 14.3, 18.2]
a, b, r = expreg(xC, yC)
chk("C a=4.099", round(a, 3) == 4.099)
chk("C b=1.2825", round(b, 4) == 1.2825)
chk("C r=0.9997", round(r, 4) == 0.9997)
chk("C 28.3%", round((b - 1) * 100, 1) == 28.3)
chk("C pred x=8 30.0", round(a * b ** 8, 1) == 30.0)
chk("C model at 6 = 18.24", round(a * b ** 6, 2) == 18.24)
chk("C graph coefs match", math.isclose(a, 4.0987, abs_tol=1e-4) and math.isclose(b, 1.28252, abs_tol=1e-5))
chk("C graph window", a * b ** 9 < 40 and max(yC) < 35)

# Practice
a, b = two_point(1, 18, 4, 486)
chk("(a) 6*3^x", math.isclose(b, 3) and math.isclose(a, 6))
a, b = two_point(2, 80, 5, 5.12)
chk("(b) 500*0.4^x", math.isclose(b, 0.4) and math.isclose(a, 500))
yc = [64, 80, 100, 125]
chk("(c) ratio 1.25", all(math.isclose(yc[i + 1] / yc[i], 1.25) for i in range(3)))
chk("(c) b=1.1180", round(1.25 ** 0.5, 4) == 1.1180 and math.isclose(64 * 1.25 ** 3, 125))
a, b = two_point(3, 12000, 8, 75000)
chk("(d) b=1.4427", round(b, 4) == 1.4427)
chk("(d) a=3996", round(a) == 3996)
chk("(d) 44.3%", round((b - 1) * 100, 1) == 44.3)
chk("(d) V(10)~156000", round(a * b ** 10, -3) == 156000)
chk("(e) 0.93^5=0.696, 30.4%", round(0.93 ** 5, 3) == 0.696 and round((1 - 0.93 ** 5) * 100, 1) == 30.4)
xf = [0, 2, 4, 6, 8, 10]; yf = [92, 71, 55, 44, 33, 26]
a, b, r = expreg(xf, yf)
chk("(f) a=91.8 b=0.8814", round(a, 1) == 91.8 and round(b, 4) == 0.8814)
chk("(f) r=-0.9997", round(r, 4) == -0.9997)
chk("(f) -11.9%", round((1 - b) * 100, 1) == 11.9)
chk("(f) pred 12 = 20.2", round(a * b ** 12, 1) == 20.2)
chk("(f) model at 10 = 25.97", round(a * b ** 10, 2) == 25.97)
chk("(g) 2.1% of 52.6 = 1.1", round(52.6 * 0.021, 1) == 1.1)

for n, ok in out:
    print(ok, n)
print("ALL TRUE" if all(ok for _, ok in out) else "SOME FALSE")
