# GE.10.2 verification: classify from sides using the Law of Cosines angle (independent of c^2 vs a^2+b^2).
import math

def classify(a, b, c):
    s = sorted([a, b, c])
    if s[0] + s[1] <= s[2] + 1e-12:
        return 'none'
    x, y, z = s
    ang = math.degrees(math.acos((x*x + y*y - z*z) / (2*x*y)))
    if abs(ang - 90) < 1e-9: return 'right'
    return 'acute' if ang < 90 else 'obtuse'

def largest_angle(a, b, c):
    x, y, z = sorted([a, b, c]); return math.degrees(math.acos((x*x + y*y - z*z) / (2*x*y)))

# Section 1 hinge figure: a=4, b=5, C = 60, 90, 120 -> c^2 = 21, 41, 61
for C, want in [(60, 21), (90, 41), (120, 61)]:
    print(abs(16 + 25 - 40*math.cos(math.radians(C)) - want) < 1e-9)
# Hinge coordinates: B1=(2,3.4641) is 4 from C1 at 60 deg, B3=(16-18,...) at 120 deg
print(abs(math.dist((0,0),(2,3.4641)) - 4) < 1e-4, abs(math.dist((18,0),(16,3.4641)) - 4) < 1e-4)
# Example A
print(classify(33, 56, 65) == 'right')
# Example B
print(classify(7, 9, 12) == 'obtuse', round(largest_angle(7, 9, 12)) == 96)
print(classify(8, 9, 11) == 'acute', round(largest_angle(8, 9, 11)) == 80)
# Example C
print(math.isclose(math.hypot(15, 36), 39))
# Example D (inches)
print(classify(72, 96, 122) == 'obtuse', math.isclose(math.hypot(72, 96), 120))
# Practice
print(classify(12, 35, 37) == 'right')
print(classify(10, 24, 25) == 'acute')
print(classify(6, 11, 14) == 'obtuse')
print(classify(9, 10, 13) == 'acute')
print(classify(4, 7, 12) == 'none')
print(classify(1.6, 3, 3.4) == 'right' or abs(largest_angle(1.6, 3, 3.4) - 90) < 1e-9, classify(8, 15, 17) == 'right')
# (g) scan x values: obtuse exactly when 17 < x < 23 (x longest, x >= 15)
xs = [15 + i*0.01 for i in range(1, 1000)]
print(all((classify(8, 15, x) == 'obtuse') == (17 < x < 23) for x in xs if abs(x-17) > 1e-6 and abs(x-23) > 1e-6))
# (h)
print(classify(30, 40, 49.5) == 'acute', math.isclose(math.hypot(30, 40), 50))
