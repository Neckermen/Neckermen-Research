"""NKR-NTE-001: accuracy on attempted questions against coverage."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from _check import save

out = {}
for name, tried, right in (("careful", 10, 10), ("bold", 80, 72)):
    out[name] = {"right_when_tried": right / tried, "coverage": tried / 100, "right": right, "wrong": tried - right, "skipped": 100 - tried}
# score = right - cost * wrong. Equal scores when 72 - 8c = 10.
out["break_even_cost_of_a_mistake"] = (72 - 10) / 8
assert out["break_even_cost_of_a_mistake"] == 7.75
save(__file__, out)
