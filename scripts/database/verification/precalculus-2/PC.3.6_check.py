import math
lg = math.log10

out = []
def chk(name, cond):
    out.append((name, bool(cond)))

pH = lambda H: -lg(H)
M = lambda I: lg(I / 1e-4)            # Richter, S = 1e-4 cm (Stewart)
B = lambda I: 10 * lg(I / 1e-12)      # decibels, I0 = 1e-12 W/m^2

# Key idea identities
I1, I2 = 3.7, 0.042
chk("M1-M2 = log(I1/I2)", math.isclose(M(I1) - M(I2), lg(I1 / I2)))
H1, H2 = 3e-5, 4e-8
chk("H ratio = 10^(pH2-pH1)", math.isclose(H1 / H2, 10 ** (pH(H2) - pH(H1))))
chk("I ratio = 10^((B1-B2)/10)", math.isclose(I1 / I2, 10 ** ((B(I1) - B(I2)) / 10)))
chk("gold: mag6 vs mag5 factor 10", math.isclose(10 ** (6 - 5), 10))

# Example A
chk("A pH 8.60 basic", round(pH(2.5e-9), 2) == 8.60 and pH(2.5e-9) > 7)
chk("A log2.5=0.398", round(lg(2.5), 3) == 0.398)
r = 10 ** -4.2 / 10 ** -6.6
chk("A ratio 251", round(r) == 251 and round(10 ** 2.4) == 251)
chk("A check values", round(10 ** -4.2 / 1e-5, 2) == 6.31 and round(10 ** -6.6 / 1e-7, 2) == 2.51)
# Example B
chk("B (i) 4.9", round(M(8.2), 1) == 4.9 and math.isclose(8.2 / 1e-4, 82000))
chk("B (ii) 31.6", round(10 ** (7.4 - 5.9), 1) == 31.6)
I48 = 1e-4 * 10 ** 4.8
chk("B (iii) 6.5", round(M(50 * I48), 1) == 6.5 and round(lg(50), 3) == 1.699)
chk("B check 10^1.7~50", round(10 ** 1.7) == 50)
# Example C
chk("C (i) 75.1", round(B(3.2e-5), 1) == 75.1 and round(lg(3.2e7), 3) == 7.505)
chk("C (ii) 316", round(10 ** 2.5) == 316)
chk("C (iii) 3.0", round(10 * lg(2), 1) == 3.0)
chk("C check 10^-3.5", round(1e-12 * 10 ** 8.5 / 1e-4, 2) == 3.16 and math.isclose(1e-12 * 1e6, 1e-6))
# Example D
pos = {n: lg(v) + 3 for n, v in [("mouse", 0.02), ("cat", 4), ("human", 70), ("elephant", 5000)]}
chk("D figure positions", [round(p, 3) for p in pos.values()] == [1.301, 3.602, 4.845, 6.699])
chk("D -1.70 and 3.70, 5.40 apart", round(lg(0.02), 2) == -1.70 and round(lg(5000), 2) == 3.70 and round(lg(5000) - lg(0.02), 2) == 5.40)
chk("D ratio 250000", math.isclose(5000 / 0.02, 250000) and round(10 ** (lg(5000) - lg(0.02))) == 250000)
chk("D (ii) 251 not 460", round(10 ** 2.4) == 251 and 100 + 0.4 * 900 == 460)
# Common mistakes
chk("CM 10^1.8~63", round(10 ** 1.8) == 63)
chk("CM two 70 dB = 73", round(B(2 * 1e-12 * 10 ** 7)) == 73)
chk("CM 10^1.5=31.6", round(10 ** 1.5, 1) == 31.6)
# Practice
chk("(a) pH 3.20", round(pH(6.3e-4), 2) == 3.20 and round(lg(6.3), 3) == 0.799)
chk("(a) H=7.94e-10", round(10 ** -9.1 / 1e-10, 2) == 7.94)
chk("(b) 20.0", round(10 ** 1.3, 1) == 20.0)
chk("(c) 63.1", round(10 ** 1.8, 1) == 63.1)
chk("(d) 6.3", round(M(12 * 1e-4 * 10 ** 5.2), 1) == 6.3 and round(lg(12), 3) == 1.079)
chk("(e) 67.0 dB", round(B(5e-6), 1) == 67.0)
I95 = 1e-12 * 10 ** 9.5
chk("(e) I=3.16e-3", round(I95 / 1e-3, 2) == 3.16 and round(B(I95), 6) == 95)
chk("(f) 100000", math.isclose(10 ** ((110 - 60) / 10), 100000))
chk("(f) 83.0", round(B(20 * 1e-12 * 10 ** 7), 1) == 83.0 and round(10 * lg(20), 1) == 13.0)
chk("(g) 7.4 cm", round(3 * lg(300), 1) == 7.4 and round(lg(300), 3) == 2.477)
chk("(g) 31.6", round(10 ** (4.5 / 3), 1) == 31.6)
# (h): m_A - m_B = -2.5 log(F_A/F_B)
ratio = 10 ** ((1.0 - 6.0) / -2.5)
chk("(h) A brighter by 100", math.isclose(ratio, 100))

for n, ok in out:
    print(ok, n)
print("ALL TRUE" if all(ok for _, ok in out) else "SOME FALSE")
