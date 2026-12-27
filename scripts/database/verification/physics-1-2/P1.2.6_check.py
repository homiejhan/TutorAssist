"""P1.2.6 Connected Objects — each problem solved as the per-object system of equations
(sum F = m a for every object, unknowns a and the internal force) with sympy, which is the
independent route to the 'whole system' shortcut used in the lesson."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from chk import chk, chk_true, summary, g
import sympy as sp

a, N, T, N2 = sp.symbols("a N T N2")

# Example A: A: 18 - N = 4a ; B: N = 2a
sol = sp.solve([sp.Eq(18 - N, 4.0 * a), sp.Eq(N, 2.0 * a)], [a, N])
chk("Ex A a", float(sol[a]), 3.0, "m/s^2")
chk("Ex A contact", float(sol[N]), 6.0, "N")
chk("Ex A FBD push length", 6.0 / (2.0 * g) * 0.9, 0.28, rel=2e-2)

# Example B Atwood: m1 up: T - m1 g = m1 a ; m2 down: m2 g - T = m2 a
sol = sp.solve([sp.Eq(T - 3.0 * g, 3.0 * a), sp.Eq(5.0 * g - T, 5.0 * a)], [a, T])
chk("Ex B a", float(sol[a]), 2.45, "m/s^2")
chk("Ex B T", float(sol[T]), 36.8, "N")
chk_true("Ex B m1 g < T < m2 g", 3.0 * g < float(sol[T]) < 5.0 * g)
k = 1.4 / (5.0 * g)
chk("Ex B FBD T length", float(sol[T]) * k, 1.05, rel=1e-2)
chk("Ex B FBD m1g length", 3.0 * g * k, 0.84, rel=1e-2)

# Example C table edge: table: T = 4a ; hanging: 1g - T = 1a
sol = sp.solve([sp.Eq(T, 4.0 * a), sp.Eq(1.0 * g - T, 1.0 * a)], [a, T])
chk("Ex C a", float(sol[a]), 1.96, "m/s^2")
chk("Ex C T", float(sol[T]), 7.84, "N")

# Practice
sol = sp.solve([sp.Eq(12 - N, 3.0 * a), sp.Eq(N, 1.0 * a)], [a, N])
chk("(a) a", float(sol[a]), 3.0, "m/s^2"); chk("(a) contact", float(sol[N]), 3.0, "N")
sol = sp.solve([sp.Eq(12 - N, 1.0 * a), sp.Eq(N, 3.0 * a)], [a, N])
chk("(b) contact", float(sol[N]), 9.0, "N")
sol = sp.solve([sp.Eq(24 - T, 2.0 * a), sp.Eq(T, 6.0 * a)], [a, T])
chk("(c) a", float(sol[a]), 3.0, "m/s^2"); chk("(c) T", float(sol[T]), 18, "N")
sol = sp.solve([sp.Eq(T - 2.0 * g, 2.0 * a), sp.Eq(2.5 * g - T, 2.5 * a)], [a, T])
chk("(d) a", float(sol[a]), 1.09, "m/s^2"); chk("(d) T", float(sol[T]), 21.8, "N")
chk("(d) check heavy block net", 2.5 * g - 21.8, 2.72, "N", rel=1e-2)
sol = sp.solve([sp.Eq(T - 5.0, 6.0 * a), sp.Eq(2.0 * g - T, 2.0 * a)], [a, T])
chk("(e) a", float(sol[a]), 1.83, "m/s^2"); chk("(e) T", float(sol[T]), 16.0, "N")
chk("(e) check value 15.95", float(sol[T]), 15.95, "N", rel=1e-3)
m = sp.symbols("m", positive=True)
a1 = sp.solve([sp.Eq(T, m * a), sp.Eq(m * g - T, m * a)], [a, T])[a]
a3 = sp.solve([sp.Eq(T, 3 * m * a), sp.Eq(m * g - T, m * a)], [a, T])[a]
chk("(f) a equal masses", float(a1), 4.90, "m/s^2")
chk("(f) a with 3m", float(a3), 2.45, "m/s^2")
chk("(f) factor", float(a3 / a1), 0.5, "")
chk_true("(g) CER: m1 g < T < m2 g (verified numerically in Ex B and (d))", 2.0 * g < 21.8 < 2.5 * g)
sol = sp.solve([sp.Eq(30 - N, 1.0 * a), sp.Eq(N - N2, 2.0 * a), sp.Eq(N2, 3.0 * a)], [a, N, N2])
chk("(h) a", float(sol[a]), 5.0, "m/s^2")
chk("(h) contact 1-2", float(sol[N]), 25, "N")
chk("(h) contact 2-3", float(sol[N2]), 15, "N")
summary()
