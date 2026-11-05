"""A2.6.2 check — recompute every example result and answer-key answer from the problem statement."""
from math import e, exp
res = []
def close(a, b, tol): return abs(a - b) <= tol
# Example A
tab = {1: 2, 2: 2.25, 4: 2.4414, 12: 2.6130, 365: 2.7146, 10000: 2.7182}
res.append(("A table (1+1/n)^n", all(close((1 + 1/n)**n, v, 6e-5) for n, v in tab.items())))
res.append(("A e ≈ 2.71828", close(e, 2.71828, 5e-6)))
# Example B
res.append(("B f points", close(exp(-1), 0.37, 0.005) and close(exp(1), 2.72, 0.005) and close(exp(2), 7.39, 0.005)))
res.append(("B g(0)=-1, g(-1)=e-2≈0.72, g(1)≈-1.63", exp(0) - 2 == -1 and close(e - 2, 0.72, 0.005) and close(exp(-1) - 2, -1.63, 0.005)))
# Example C
q = 5000*(1 + 0.04/4)**24; c = 5000*exp(0.24)
res.append(("C quarterly 6348.67", close(q, 6348.67, 0.005) and close(1.01**24, 1.26973, 5e-6)))
res.append(("C continuous 6356.25", close(c, 6356.25, 0.005) and close(exp(0.24), 1.27125, 5e-6)))
res.append(("C difference 7.58", close(c - q, 7.58, 0.01)))
# Example D
res.append(("D P(0)=300, P(5)≈815", 300*exp(0) == 300 and round(300*exp(1)) == 815))
res.append(("D m(10)≈37.04", close(50*exp(-0.3), 37.04, 0.005) and close(exp(-0.3), 0.74082, 5e-6)))
res.append(("D checks 1.2^5≈2.49, 0.97^10≈0.737", close(1.2**5, 2.49, 0.005) and close(0.97**10, 0.737, 0.001)))
# CM
res.append(("CM 5000*2.7^0.24 ≈ 6345.96", close(5000*2.7**0.24, 6345.96, 0.005)))
res.append(("CM e^0.2 ≈ 1.2214", close(exp(0.2), 1.2214, 5e-5)))
# Practice
res.append(("4a n=10 2.594, n=1000 2.717", close(1.1**10, 2.594, 5e-4) and close((1 + 1/1000)**1000, 2.717, 5e-4)))
res.append(("4a e^3, e^-1.5, 4e^.5", close(exp(3), 20.086, 5e-4) and close(exp(-1.5), 0.223, 5e-4) and close(4*exp(0.5), 6.595, 5e-4)))
res.append(("4b table", all(close(exp(x), v, 5e-4) for x, v in zip((-2, -1, 0, 1, 2), (0.135, 0.368, 1, 2.718, 7.389)))))
res.append(("4c y-int e-3 ≈ -0.282; anchor (-1,-2)", close(e - 3, -0.282, 5e-4) and exp(0) - 3 == -2))
res.append(("4d y-int 2; y(1)=3.264", -2*exp(0) + 4 == 2 and close(-2*exp(-1) + 4, 3.264, 5e-4)))
m = 2500*(1 + 0.036/12)**96; c = 2500*exp(0.288)
res.append(("4e monthly 3332.96, cont 3334.39", close(m, 3332.96, 0.005) and close(c, 3334.39, 0.005) and close(c - m, 1.43, 0.01)))
res.append(("4f P(10)=1882", round(1200*exp(0.45)) == 1882 and close(exp(0.45), 1.56831, 5e-6)))
res.append(("4g N(5)=43.905", close(80*exp(-0.6), 43.905, 5e-4) and close(0.88**5, 0.528, 0.001)))
amts = [1000*1.08, 1000*(1 + 0.08/12)**12, 1000*(1 + 0.08/365)**365, 1000*exp(0.08)]
res.append(("4h 1080.00, 1083.00, 1083.28, 1083.29", all(close(a, b, 0.005) for a, b in zip(amts, (1080.00, 1083.00, 1083.28, 1083.29))) and amts == sorted(amts)))
res.append(("4h increasing and bounded by e^rt", amts[0] < amts[1] < amts[2] < amts[3]))
# Definition of e as the value (1+1/n)^n approaches (Stewart-PC §4.2); formulas A = P(1+r/n)^(nt), A = Pe^(rt) (Blakely-ACA §11.1 "Compound Interest" box; Larson-PWL §3.1 p. 42) — checked against the section text.
for name, ok in res:
    print(ok, name)
print("ALL", all(ok for _, ok in res))
