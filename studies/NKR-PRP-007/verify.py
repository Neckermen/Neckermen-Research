"""NKR-PRP-007: a simulated spring, three ways of stepping. Energy ratios are exact fractions where the text says exact."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from _check import save

from fractions import Fraction as F
from math import cos, pi, sin


def euler(q, p, h):
    return q + h * p, p - h * q


def symplectic(q, p, h):
    p = p - h * q
    return q + h * p, p


# Exact: Euler multiplies the energy by 1 + h² at each step. The other method keeps q² + p² - hqp.
for h in (F(1, 100), F(1, 10), F(1, 2), F(3, 2)):
    a = b = (F(1), F(0))
    kept = b[0] ** 2 + b[1] ** 2 - h * b[0] * b[1]
    for n in range(1, 41):
        a, b = euler(*a, h), symplectic(*b, h)
        assert a[0] ** 2 + a[1] ** 2 == (1 + h * h) ** n
        assert b[0] ** 2 + b[1] ** 2 - h * b[0] * b[1] == kept
        e = b[0] ** 2 + b[1] ** 2
        assert kept / (1 + h / 2) <= e <= kept / (1 - h / 2)

STEPS = 63
h = 2 * pi / STEPS
curve = {"euler": [], "symplectic": []}
a = b = (1.0, 0.0)
low = high = 1.0
for turn in range(1, 101):
    for _ in range(STEPS):
        a, b = euler(*a, h), symplectic(*b, h)
        e = b[0] ** 2 + b[1] ** 2
        low, high = min(low, e), max(high, e)
    if turn in (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 100):
        curve["euler"].append([turn, float(f"{a[0]**2 + a[1]**2:.4g}")])
        curve["symplectic"].append([turn, float(f"{b[0]**2 + b[1]**2:.4g}")])

# Error after one turn against the exact solution, halving the step.
def error(step, n):
    s = (1.0, 0.0)
    for _ in range(n):
        s = step(*s, 2 * pi / n)
    return ((s[0] - cos(2 * pi)) ** 2 + (s[1] + sin(2 * pi)) ** 2) ** 0.5


order = {f.__name__: [round(error(f, n), 5) for n in (100, 200, 400, 800)] for f in (euler, symplectic)}
save(__file__, {"steps_per_turn": STEPS, "h": round(h, 5), "energy_after_turns": curve,
                "symplectic_energy_range_100_turns": [round(low, 4), round(high, 4)],
                "error_after_one_turn_100_200_400_800_steps": order})
