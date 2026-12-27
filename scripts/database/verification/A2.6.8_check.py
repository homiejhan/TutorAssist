"""A2.6.8 check — recompute every example result and answer-key answer from the problem statement."""
from math import log, exp, log10, e
import numpy as np
res = []
def close(a, b, tol): return abs(a - b) <= tol
# Example A
b = (2400/1500)**0.5
res.append(("A b ≈ 1.26491", close(b, 1.26491, 5e-6)))
res.append(("A B(5) ≈ 4857", close(1500*b**5, 4857, 0.5)))
res.append(("A t for 10000 ≈ 8.07", close(log(10000/1500)/log(b), 8.07, 0.005)))
res.append(("A check chain 1500,2400,3840,6144,9830", close(1500*1.6**4, 9830, 1)))
res.append(("CM rounded b=1.26 -> 4764", close(1500*1.26**5, 4764, 1)))
# Example B
res.append(("B monthly 15.43", close(log(2)/(12*log(1 + 0.045/12)), 15.43, 0.005)))
res.append(("B continuous 15.40", close(log(2)/0.045, 15.40, 0.005)))
res.append(("B rule of 70: 15.6", close(70/4.5, 15.6, 0.05)))
# Example C
res.append(("C after 20 d ≈ 8.84", close(50*0.5**(20/8), 8.84, 0.005) and close(0.5**2.5, 0.17678, 5e-6)))
res.append(("C t to 5 mg ≈ 26.6", close(8*log(0.1)/log(0.5), 26.6, 0.05) and close(log(0.1)/log(0.5), 3.3219, 5e-5)))
# Example D
k = -log(48/68)/5
res.append(("D k ≈ 0.06966", close(k, 0.06966, 5e-6)))
res.append(("D t to 50 ≈ 12.7", close(log(68/28)/k, 12.7, 0.05)))
res.append(("D T(10) ≈ 55.9", close(22 + 68*exp(-k*10), 55.9, 0.05)))
# gold
res.append(("gold e^0.405≈1.5; 0.5^(4/8)≈0.707", close(exp(0.405), 1.5, 0.001) and close(0.5**0.5, 0.707, 0.0005)))
# Practice
b = (9700/8200)**0.25
res.append(("4a b≈1.04289", close(b, 1.04289, 5e-6)))
res.append(("4a P(10)≈12480", close(8200*b**10, 12480, 1)))
res.append(("4a t to 15000 ≈ 14.4", close(log(15000/8200)/log(b), 14.4, 0.05)))
res.append(("4a check 8200*1.1829^2.5≈12480", close(8200*(9700/8200)**2.5, 12480, 1)))
res.append(("4b double 11.6; triple 22.0", close(log(2)/(4*log(1.015)), 11.6, 0.05) and close(log(3)/0.05, 22.0, 0.05)))
res.append(("4c age ≈ 8680; 1.515 half-lives", close(5730*log(0.35)/log(0.5), 8680, 5) and close(log(0.35)/log(0.5), 1.515, 0.0005) and close(0.5**1.5, 0.354, 0.0005)))
res.append(("4d h=30; after 100 yr 7.94", 80*0.5**(60/30) == 20 and close(80*0.5**(100/30), 7.94, 0.005)))
k = -log(50/74)/8
res.append(("4e k≈0.0490; t≈23.0; T(16)≈54.8", close(k, 0.0490, 5e-5) and close(log(74/24)/k, 23.0, 0.05) and close(21 + 74*(50/74)**2, 54.8, 0.05)))
res.append(("4f H=1.26e-3; pH 7.40", close(10**-2.9, 1.26e-3, 5e-6) and close(-log10(4.0e-8), 7.40, 0.005)))
res.append(("4g factor 1000", close(10**-2/10**-5, 1000, 1e-6)))
t = np.array([0, 1, 2, 3, 4.]); y = np.array([12, 18, 26, 40, 61.])
m, c = np.polyfit(t, np.log(y), 1); a = exp(c); bb = exp(m); r = np.corrcoef(t, np.log(y))[0, 1]
res.append(("4h a≈11.9, b≈1.50, r≈0.9996", close(a, 11.9, 0.05) and close(bb, 1.50, 0.005) and close(r, 0.9996, 5e-5)))
res.append(("4h predict t=6 ≈ 135; t=4 ≈ 60.2", close(11.9*1.5**6, 135, 1) and close(11.9*1.5**4, 60.2, 0.05)))
# Model forms and procedure checked against Foerster-AT §6-14 Bacteria Problem (pp. 301–302) and Problem 15 (Newton's Law of Cooling, p. 310); Blakely-ACA §11.6 model box (p. 574).
for name, ok in res:
    print(ok, name)
print("ALL", all(ok for _, ok in res))
