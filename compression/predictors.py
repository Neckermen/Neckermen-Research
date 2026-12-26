"""Filtros reversíveis do BSL4. A sondagem só ocorre durante a escrita."""

import struct
from itertools import combinations_with_replacement

import numpy as np

LAG, ZIGZAG, PIECES, LANES = 30, 31, 32, 33
SAMPLE = 65536


def peaks(raw, differences, count=2):
    """Lab16/17: picos em nível ou na diferença modular de bytes."""
    if len(raw) < 4:
        return ()
    x = np.frombuffer(raw, dtype="u1")
    y = (np.diff(x) if differences else x).astype(np.float64)
    y -= y.mean()
    nfft = 1 << (2 * len(y) - 1).bit_length()
    spec = np.fft.rfft(y, n=nfft)
    cov = np.fft.irfft(spec.real**2 + spec.imag**2, n=nfft)
    if cov[0] <= 0:
        return ()
    scores = np.round(cov[1 : len(raw) // 2 + 1] / cov[0], 9)
    # argmax escolhe o primeiro índice em empates.
    result = []
    for _ in range(min(count, len(scores))):
        i = int(np.argmax(scores))
        result.append(i + 1)
        scores[i] = -np.inf
    return tuple(result)


def lag_filter(raw, lag, inverse):
    if not 0 < lag < len(raw):
        raise ValueError("distância inválida")
    if inverse:
        buf = np.frombuffer(raw + bytes(-len(raw) % lag), "u1").reshape(-1, lag)
        return np.cumsum(buf, axis=0, dtype="u1").tobytes()[: len(raw)]
    x = np.frombuffer(raw, "u1")
    return raw[:lag] + (x[lag:] - x[:-lag]).tobytes()


def zigzag(raw, width, stride, inverse):
    """Diferenças por coluna, ZigZag modular e transposição dos bytes."""
    if width not in (2, 4, 8) or stride not in (1, 2, 4):
        raise ValueError("largura ou passo inválido")
    n = len(raw) // width * width
    if not n:
        return raw
    dtype = f"<u{width}"
    if inverse:
        planes = np.frombuffer(raw[:n], "u1").reshape(width, -1)
        z = np.frombuffer(planes.T.tobytes(), dtype)
        delta = (z >> 1) ^ (0 - (z & 1))
        values = np.pad(delta, (0, -len(delta) % stride)).reshape(-1, stride)
        return np.cumsum(values, axis=0, dtype=dtype).tobytes()[:n] + raw[n:]
    values = np.frombuffer(raw[:n], dtype)
    delta = values.copy()
    delta[stride:] -= values[:-stride]
    z = (delta << 1) ^ (0 - (delta >> (8 * width - 1)))
    return (
        z.astype(dtype, copy=False).view("u1").reshape(-1, width).T.tobytes() + raw[n:]
    )


def prefix_size(mode, payload):
    if mode == LAG:
        if not payload or not 1 <= payload[0] <= 3:
            raise ValueError("profundidade inválida")
        return 1 + 2 * payload[0]
    return {ZIGZAG: 2, PIECES: 8, LANES: 4}[mode]


def apply(raw, mode, params, inverse=False):
    if len(params) != prefix_size(mode, params):
        raise ValueError("parâmetros incompletos")
    if mode == LAG:
        path = struct.unpack_from(f"<{params[0]}H", params, 1)
        for lag in reversed(path) if inverse else path:
            raw = lag_filter(raw, lag, inverse)
        return raw
    if mode == ZIGZAG:
        return zigzag(raw, *params, inverse)
    if mode == PIECES:
        cut, a, b = struct.unpack("<IHH", params)
        return lag_filter(raw[:cut], a, inverse) + lag_filter(raw[cut:], b, inverse)
    a, b = struct.unpack("<HH", params)
    if inverse:
        half = (len(raw) + 1) // 2
        out = bytearray(len(raw))
        out[::2] = lag_filter(raw[:half], a, True)
        out[1::2] = lag_filter(raw[half:], b, True)
        return bytes(out)
    return lag_filter(raw[::2], a, False) + lag_filter(raw[1::2], b, False)


def _best_distance(data):
    sample = data[:SAMPLE]
    peak = peaks(sample, True, 1)
    if not peak:
        return 1
    return peak[0]


def _boundary(raw, a, b):
    """Procura a divisão que mais preserva diferenças modais, em tempo linear."""
    x = np.frombuffer(raw, "u1")
    mid = len(x) // 2
    left = x[a:] - x[:-a]
    right = x[b:] - x[:-b]
    va = np.bincount(left[: mid - a]).argmax()
    vb = np.bincount(right[mid:]).argmax()
    # Ganho até o corte no primeiro trecho e a partir do corte no segundo.
    scores = np.zeros(len(x) + 1, dtype=np.int32)
    scores[a + 1 :] = np.cumsum(left == va, dtype=np.int32)
    scores[: -b - 1] += np.cumsum((right == vb)[::-1], dtype=np.int32)[::-1]
    return a + 1 + int(np.argmax(scores[a + 1 : len(x) - b]))


def candidates(raw):
    """Catálogo finito. Cada sugestão é medida sobre todos os bytes do bloco."""
    n = len(raw)
    if n < 32:
        return
    for width in (2, 4, 8):
        for stride in (1, 2, 4):
            yield ZIGZAG, bytes((width, stride))
    sample = raw[:SAMPLE]
    detected = (*peaks(sample, False), *peaks(sample, True))
    lags = sorted({1, 2, 4, 8, 16, *detected})
    for k in lags:
        yield LAG, struct.pack("<BH", 1, k)
    for a, b in combinations_with_replacement(lags, 2):
        yield LAG, struct.pack("<BHH", 2, a, b)
    yield LAG, struct.pack("<BHHH", 3, 1, 1, 1)
    if n >= 1024:
        mid = n // 2
        a, b = _best_distance(raw[:mid]), _best_distance(raw[mid:])
        if a != b:
            cut = _boundary(raw, a, b)
            yield PIECES, struct.pack("<IHH", cut, a, b)
        a, b = _best_distance(raw[::2]), _best_distance(raw[1::2])
        yield LANES, struct.pack("<HH", a, b)
