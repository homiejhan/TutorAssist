"""Verification for A1.5.10 — Transforming Linear Functions. One True/False per item.
Classification rules checked against Holt-A1 §4-10 pp. 301–304: change in b -> vertical translation (up if b
increases); change in m -> rotation about (0, b), steeper if |m| grows; m -> -m -> reflection across the y-axis."""
from fractions import Fraction as F


def kind(f, g):
    """f, g = (m, b). Return the Holt description of the move from f to g."""
    (m1, b1), (m2, b2) = f, g
    out = []
    if m2 == -m1 and m1 != 0:
        out.append('reflect')
    elif m2 != m1:
        out.append('rotate about (0,%s) %s' % (b1, 'steeper' if abs(m2) > abs(m1) else 'less steep'))
    if b2 != b1:
        out.append('translate %s %s' % (abs(b2 - b1), 'up' if b2 > b1 else 'down'))
    return out


def ev(fn, x):
    return fn[0] * x + fn[1]


# Example A
print(kind((1, 3), (1, -2)) == ['translate 5 down'] and ev((1, 3), 2) - ev((1, -2), 2) == 5)
# Example B
print(kind((2, -1), (F(1, 2), -1)) == ['rotate about (0,-1) less steep'] and ev((2, -1), 0) == ev((F(1, 2), -1), 0) == -1)
# Example C
print(kind((F(2, 3), 4), (F(-2, 3), 4)) == ['reflect'] and ev((F(2, 3), 4), 3) == ev((F(-2, 3), 4), -3) == 6)
print(kind((1, 0), (2, 0)) == ['rotate about (0,0) steeper'] and kind((2, 0), (-2, 0)) == ['reflect'] and kind((-2, 0), (-2, 3)) == ['translate 3 up'])
print(ev((-2, 3), 0) == 3)
# Example D
f, g, h = (F(3, 4), 40), (F(3, 4), 35), (F(5, 4), 40)
print(kind(f, g) == ['translate 5 down'] and kind(f, h) == ['rotate about (0,40) steeper'])
print(ev(f, 20) == 55 and ev(g, 20) == 50 and ev(h, 20) == 65 and ev(f, 0) == ev(h, 0) == 40)
# Common mistakes
print(kind((1, 0), (3, 1)) == ['rotate about (0,0) steeper', 'translate 1 up'] and kind((-4, -1), (4, -1)) == ['reflect'])
print(abs(-3) > abs(1))

# Practice
print(kind((1, 0), (1, F(9, 2))) == ['translate 9/2 up'])                                   # (a)
print(kind((1, -1), (4, -1)) == ['rotate about (0,-1) steeper'])                            # (b)
print(kind((F(3, 4), 2), (F(-3, 4), 2)) == ['reflect'] and ev((F(3, 4), 2), 4) == ev((F(-3, 4), 2), -4) == 5)  # (c)
print(kind((-6, 5), (6, 5)) == ['reflect'] and ev((-6, 5), 1) == ev((6, 5), -1) == -1)      # (d)
print(kind((1, 0), (F(1, 3), 0)) == ['rotate about (0,0) less steep'] and kind((F(1, 3), 0), (F(1, 3), -2)) == ['translate 2 down'])  # (e)
print((2, 1 - 6) == (2, -5) and kind((2, 1), (2, -5)) == ['translate 6 down'])              # (f)
print(kind((-1, 3), (-2, 3)) == ['rotate about (0,3) steeper'] and kind((-2, 3), (2, 3)) == ['reflect'] and all(ev(fn, 0) == 3 for fn in [(-1, 3), (-2, 3), (2, 3)]))  # (g)
f, g, h = (F(3, 2), 3), (F(3, 2), 5), (F(5, 4), 3)
print(kind(f, g) == ['translate 2 up'] and kind(f, h) == ['rotate about (0,3) less steep'])  # (h)
print(ev(f, 10) == 18 and ev(g, 10) == 20 and ev(h, 10) == F(31, 2))
