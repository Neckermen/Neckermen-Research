"""NKR-PRP-003: removing repeats before or after a map."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from _check import save

from itertools import product


def dedup(x):
    return list(dict.fromkeys(x))


def second(x):
    return x[1] if len(x) > 1 else None


f = abs
total = differ = predicted = 0
first = None
for n in range(0, 7):
    for x in product(range(-2, 3), repeat=n):
        total += 1
        before = [f(v) for v in dedup(x)]
        after = dedup([f(v) for v in x])
        assert dedup(before) == after                       # identity (1)
        d = dedup(x)
        clash = len(d) > 1 and f(d[0]) == f(d[1])            # criterion (2)
        assert (second(before) != second(after)) == clash
        differ += second(before) != second(after)
        predicted += clash
        if clash and first is None:
            first = {"input": list(x), "repeats_first": second(before), "map_first": second(after)}
save(__file__, {"lists_checked": total, "lists_that_differ": differ, "predicted": predicted, "smallest_example": first,
                "sum_of_negatives": {"input": [-2, -2, 1], "correct": -4, "after_removing_repeats": -2}})
