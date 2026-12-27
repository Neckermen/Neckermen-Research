"""NKR-EXP-004: BSL3 picks its transform from one central sample. Needs NumPy and libzstd."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from _check import save

import ctypes, hashlib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "compression"))
import numpy as np
import bsl3
import bsl_v2 as v2

N, NOISE = 1 << 20, 8192
i = np.arange(N // 8, dtype=np.uint64)
clean = (i * i + 3 * i + 1).astype("<u8").tobytes()
noise = np.random.default_rng(20261224).bytes(NOISE)


def with_noise(at):
    return clean[:at] + noise + clean[at + NOISE:]


def measure(data, **kw):
    out = bsl3.encode(data, local=False, **kw)
    assert bsl3.decode(out) == data
    mode = out[bsl3.HEADER.size]
    return {"bytes": len(out), "mode": "raw" if mode == bsl3.RAW else "/".join(map(str, bsl3.MODES[mode]))}


centre = (N - NOISE) // 2
places = sorted({round(k * (N - NOISE) / 16 / 4096) * 4096 for k in range(17)} | {centre + d * 4096 for d in (-3, -2, -1, 0, 1, 2, 3)})
sweep = []
for at in places:
    b = with_noise(at)
    sweep.append({"noise_starts_at": at, "sampled": measure(b), "all_30": measure(b, top=30)})
mid = with_noise(centre)
nested = bsl3.encode(mid)
assert bsl3.decode(nested) == mid
v2.lib.ZSTD_versionString.restype = ctypes.c_char_p
save(__file__, {"numpy": np.__version__, "libzstd": v2.lib.ZSTD_versionString().decode(), "bytes": N, "noise_bytes": NOISE, "central_offset": centre,
                "sha256_central_case": hashlib.sha256(mid).hexdigest(),
                "clean": measure(clean), "central": {"sampled": measure(mid), "nested_default": len(nested),
                "all_30": measure(mid, top=30), "zstd3": len(v2.zc(mid, 3))}, "sweep": sweep})
