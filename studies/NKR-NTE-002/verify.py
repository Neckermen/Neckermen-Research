"""NKR-NTE-002: a missing value is not zero."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from _check import save

fees = [4, None, 6]
known = [f for f in fees if f is not None]
out = {"observed_sum": sum(known), "coverage": f"{len(known)} of {len(fees)}",
       "total_if_missing_is": {m: sum(known) + m for m in (0, 5)},
       "range_if_missing_between_0_and_8": [sum(known), sum(known) + 8]}
assert out["total_if_missing_is"] == {0: 10, 5: 15}
save(__file__, out)
