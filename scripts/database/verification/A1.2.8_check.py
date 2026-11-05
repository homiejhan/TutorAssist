"""A1.2.8 Precision and Accuracy — recompute every error, tolerance range and reported value."""
from fractions import Fraction as F

def places(s):
    """number of decimal places in a measurement string"""
    return len(s.split('.')[1]) if '.' in s else 0

# Key idea: 50 kg ± 2% -> 49 to 51
print(F(50)*F(2,100) == 1 and (50 - 1, 50 + 1) == (49, 51))
# Example A: unit sizes (in base units) — smaller unit = more precise
print(F(1, 1000) < F(1, 10))                      # mL vs 0.1 L
print(places('0.80') > places('0.8'))
print(F(1, 16) < 1)                               # oz vs lb
# Example B
errs = [abs(F(0) - F('0.4')), abs(F(0) - F('-0.15')), abs(F(0) - F('0.08'))]
print(errs == [F('0.4'), F('0.15'), F('0.08')] and min(errs) == errs[2])
print([places(s) for s in ('0.4', '-0.15', '0.08')] == [1, 2, 2])
# Example C
lo, hi = F('12.0') - F('0.3'), F('12.0') + F('0.3')
print((lo, hi) == (F('11.7'), F('12.3')))
print([lo <= F(v) <= hi for v in ('11.8', '12.3', '11.6', '12.25')] == [True, True, False, True])
print(F(80)*F('0.025') == 2 and (80 - 2, 80 + 2) == (78, 82))
# Example D
print(F('8.3')*F('5.2') == F('43.16') and round(43.16, 1) == 43.2)
print(round(8.25*5.15, 1) == 42.5 and round(8.35*5.25, 1) == 43.8)
# Common mistakes: 5.033 vs 5.01 on 5.000 ; 1.5% of 125
print(abs(F('5.000') - F('5.033')) > abs(F('5.000') - F('5.01')) and F(125)*F('0.015') == F('1.875'))
# Practice
# (a) conceptual — smaller unit wins; checked against Holt-A1 §1-10 Example 1 (p. 75)
print(F(1, 1000) < 1 and places('12.50') > places('12.5') and F(1, 60) < 1)
# (b)
errs = [abs(F('250.0') - F(v)) for v in ('249.9', '250.27', '250.4')]
print(errs == [F('0.1'), F('0.27'), F('0.4')] and min(errs) == errs[0] and [places(v) for v in ('249.9', '250.27', '250.4')] == [1, 2, 1])
# (c)
lo, hi = F('9.0') - F('0.3'), F('9.0') + F('0.3')
print((lo, hi) == (F('8.7'), F('9.3')) and [lo <= F(v) <= hi for v in ('8.6', '9.2', '9.3', '8.75')] == [False, True, True, True])
# (d)
print(F(120)*F('0.02') == F('2.4') and (120 - F('2.4'), 120 + F('2.4')) == (F('117.6'), F('122.4')) and F('122.4') - F('117.6') == F('4.8'))
# (e)
print(F(64)*F('0.015') == F('0.96') and (64 - F('0.96'), 64 + F('0.96')) == (F('63.04'), F('64.96')) and (F('63.04') + F('64.96'))/2 == 64)
# (f)
t = F(470)*F('0.05')
print(t == F('23.5') and (470 - t, 470 + t) == (F('446.5'), F('493.5')) and F('446.5') <= 452 <= F('493.5') and 470 - 452 == 18 < t)
# (g)
print(F('12.4')*F('7.8') == F('96.72') and round(96.72, 1) == 96.7 and round(12.35*7.75, 1) == 95.7 and round(12.45*7.85, 1) == 97.7)
# (h)
print(abs(F('200.000') - 200) == 0 and abs(F('200.000') - F('200.412')) == F('0.412') and F(1, 1000) < 1)
