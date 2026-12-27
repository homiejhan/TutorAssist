import math
import numpy as np

out = []
def chk(name, cond):
    out.append((name, bool(cond)))

x = np.arange(7.0); y = np.array([12.2, 15.0, 19.0, 24.5, 31.0, 38.7, 49.0])
# regression from the data (independent of the lesson's numbers)
m, c = np.polyfit(x, y, 1)
chk("A LinReg 6.06x+8.86", round(m, 2) == 6.06 and round(c, 2) == 8.86)
chk("A r=0.981", round(np.corrcoef(x, y)[0, 1], 3) == 0.981)
L = 6.06 * x + 8.86
chk("A predicted", list(np.round(L, 2)) == [8.86, 14.92, 20.98, 27.04, 33.10, 39.16, 45.22])
resL = np.round(y - L, 2)
chk("A residuals", list(resL) == [3.34, 0.08, -1.98, -2.54, -2.10, -0.46, 3.78])
chk("A U pattern", resL[0] > 0 and resL[-1] > 0 and all(r < 0 for r in resL[2:5]))
chk("A sum 0.12", round(sum(resL), 2) == 0.12)
mm, cc = np.polyfit(x, np.log(y), 1)
chk("B ExpReg 12.04(1.2638)^x", round(math.exp(cc), 2) == 12.04 and round(math.exp(mm), 4) == 1.2638)
E = 12.04 * 1.2638 ** x
chk("B predicted", list(np.round(E, 2)) == [12.04, 15.22, 19.23, 24.30, 30.71, 38.82, 49.06])
resE = np.round(y - E, 2)
chk("B residuals", list(resE) == [0.16, -0.22, -0.23, 0.20, 0.29, -0.12, -0.06])
chk("B within 0.3", max(abs(resE)) <= 0.3)
chk("B 1.2638^4=2.551", round(1.2638 ** 4, 3) == 2.551)
chk("graph windows", max(resL) < 5 and min(resL) > -4 and max(abs(resE)) < 0.4)
# Example C
E8 = 12.04 * 1.2638 ** 8; L8 = 6.06 * 8 + 8.86
chk("C E8=78.35", round(E8, 2) == 78.35)
chk("C residual 1.65, 2.1%", round(80 - E8, 2) == 1.65 and round((80 - E8) / 80 * 100, 1) == 2.1)
chk("C L8=57.34, 22.66, 28.3%", round(L8, 2) == 57.34 and round(80 - L8, 2) == 22.66 and round((80 - L8) / 80 * 100, 1) == 28.3)
chk("C 1.2638^8=6.508", round(1.2638 ** 8, 3) == 6.508)

# Practice
xa = np.arange(1, 6.0); ya = np.array([6.8, 9.1, 11.2, 14.3, 16.4])
ra = np.round(ya - (2.5 * xa + 4), 2)
chk("(a) residuals", list(ra) == [0.30, 0.10, -0.30, 0.30, -0.10])
chk("(b) 38.3, overestimate", round(41.5 - 3.2, 1) == 38.3)
A = [2.1, 0.4, -0.9, -1.3, -0.8, 0.5, 2.0]; B = [0.6, -0.9, 0.2, 1.0, -0.4, -1.1, 0.5]; C = [-1.8, -0.2, 0.9, 1.3, 0.8, -0.3, -1.9]
signs = lambda v: ''.join('+' if t > 0 else '-' for t in v)
chk("(c) A U-shape", A[0] > 0 and A[-1] > 0 and min(A) == A[3])
chk("(c) C arch", C[0] < 0 and C[-1] < 0 and max(C) == C[3])
chk("(c) B sign changes >=4", sum(1 for i in range(6) if (B[i] > 0) != (B[i + 1] > 0)) >= 4)
xd = np.arange(5.0); yd = np.array([2.2, 3.4, 5.9, 9.6, 14.1])
md, cd = np.polyfit(xd, yd, 1)
chk("(d) LSRL 3x+1.04", round(md, 2) == 3.00 and round(cd, 2) == 1.04)
rL = np.round(yd - (3 * xd + 1.04), 2); rQ = np.round(yd - (0.5 * xd ** 2 + xd + 2), 2)
chk("(d) L residuals", list(rL) == [1.16, -0.64, -1.14, -0.44, 1.06])
chk("(d) Q residuals", list(rQ) == [0.20, -0.10, -0.10, 0.10, 0.10])
Q6 = 0.5 * 36 + 6 + 2
chk("(e) Q(6)=26, res -0.9, 3.6%", Q6 == 26 and round(25.1 - Q6, 2) == -0.90 and round(0.9 / 25.1 * 100, 1) == 3.6)
f = [-1.1, 0.4, 1.3, 1.2, 0.2, -0.9, -1.5]
chk("(f) arch pattern", f[0] < 0 and f[-1] < 0 and all(t > 0 for t in f[1:5]))
# (g) conceptual: checked against CED 2.6 (residual plot without pattern = appropriate); r of Example A
chk("(g) Example A r near 1", np.corrcoef(x, y)[0, 1] > 0.98)

for n, ok in out:
    print(ok, n)
print("ALL TRUE" if all(ok for _, ok in out) else "SOME FALSE")
