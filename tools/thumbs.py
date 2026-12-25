"""One small drawing per study for the archive cards. Each one shows the result, from the published numbers when there are any.

A study without a drawing here simply gets a card without one.
"""
import json, math
from charts import STUDIES, reach

results = lambda key: json.loads((STUDIES / f"NKR-{key}" / "results.json").read_text(encoding="utf-8"))
box = lambda x, y, w, h, c="main", more="": f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="var(--{c})"{more}/>'
ring = lambda x, y, w, h, c="soft", dash="": f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="none" stroke="var(--{c})" stroke-width="1.5"{f" stroke-dasharray={chr(34)}{dash}{chr(34)}" if dash else ""}/>'
line = lambda pts, c="main", w=2, more="": f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="none" stroke="var(--{c})" stroke-width="{w}"{more}/>'
word = lambda x, y, s, c="ink", size=13: f'<text x="{x}" y="{y}" text-anchor="middle" font-size="{size}" font-weight="600" fill="var(--{c})">{s}</text>'


def rows(values, hot):
    big = max(values)
    step = 68 / len(values)
    return "".join(box(4, 3 + i * step, 152 * v / big, step - 4, "alt" if i == hot else "main" if i == 0 else "pale") for i, v in enumerate(values))


def lattice():
    ok = reach({11, 15, 24}, 75)
    return "".join(box(5 + (n - 1) % 15 * 10, 11 + (n - 1) // 15 * 10, 8, 8, "alt" if n in (11, 15, 24) else "main" if ok[n] else "pale") for n in range(1, 76))


def euclid():
    # rectangle 34 by 13 cut into the squares the algorithm subtracts
    out, x, y, a, b, wide, k = [], 5.0, 8.0, 34, 13, True, 4.4
    tones = ["main", "alt", "third", "main", "alt", "third"]
    step = 0
    while b:
        for _ in range(a // b):
            out.append(box(x, y, b * k - 1.5, b * k - 1.5, tones[step % 6]))
            if wide: x += b * k
            else: y += b * k
        a, b, wide, step = b, a % b, not wide, step + 1
    return "".join(out)


def order():
    return (word(24, 24, "−2, 2") + line([(48, 20), (66, 20)], "soft") + word(88, 24, "2, 2") + word(24, 60, "−2, 2") + line([(48, 56), (66, 56)], "soft") + word(82, 60, "2")
            + box(116, 11, 14, 14) + box(134, 11, 14, 14, "alt") + box(116, 47, 14, 14) + ring(134.7, 47.7, 12.6, 12.6, "soft", "3 2"))


def three():
    c = [(80, 25), (68, 45), (92, 45)]
    discs = "".join(f'<circle cx="{x}" cy="{y}" r="22" fill="none" stroke="var(--soft)" stroke-width="1.5"/>' for x, y in c)
    return discs + '<path d="M80 26.600a22 22 0 0 1 9.200 16.600a22 22 0 0 1-18.400 0A22 22 0 0 1 80 26.600z" fill="var(--alt)"/>'


def there_and_back():
    dot = lambda x, y, c: f'<circle cx="{x}" cy="{y}" r="7" fill="var(--{c})"/>'
    return line([(34, 50), (76, 16), (80, 16)], "main", 3) + line([(84, 20), (126, 50), (44, 54)], "alt", 3) + dot(34, 52, "ink") + dot(80, 17, "soft") + dot(126, 52, "soft")


def settle():
    pts = [(6 + n * 7.4, 66 - 150 * (1 / 3 - .7 ** n / 3)) for n in range(21)]
    return line([(4, 16), (156, 16)], "alt", 1.5, ' stroke-dasharray="4 3"') + line(pts) + "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.400" fill="var(--main)"/>' for x, y in pts)


def sweep():
    s = results("EXP-004")["sweep"]
    return "".join(box(5 + i * 6.6, 68 - 62 * r["sampled"]["bytes"] / 57260, 4.6, 62 * r["sampled"]["bytes"] / 57260, "alt" if r["sampled"]["bytes"] > 1e4 else "main") for i, r in enumerate(s))


def lag():
    m = results("EXP-005")["median_bytes_by_distance"]
    return "".join(box(5 + i * 6.3, 68 - v / 1000, 4.6, v / 1000, "main" if v < 3e4 else "pale") for i, v in enumerate(m.values()))


def surprise():
    wave = [(4 + i * 2, 25 - 15 * math.sin(i / 6) - 6 * math.sin(i / 2.3)) for i in range(77)]
    rest = [(4 + i * 2, 60 - 2.2 * math.sin(i * 1.9) - 1.5 * math.sin(i * 3.1)) for i in range(77)]
    return line(wave) + line(rest, "alt", 1.5)


THUMBS = {
    "PRP-002": lattice, "PRP-005": euclid, "PRP-003": order, "PRP-001": three, "HYP-001": there_and_back, "PRP-004": settle,
    "EXP-006": lambda: "".join(box(14 + k * 28, 68 - 60 * v / 121, 22, max(60 * v / 121, 1.5), "main" if k == 0 else "pale") for k, v in ((k, results("EXP-006")["numbers_by_extra_steps"].get(str(k), 0)) for k in range(5))),
    "CEX-001": lambda: "".join(box(5 + i % 20 * 7.6, 17 + i // 20 * 8, 5.6, 5.6, "alt" if i > 96 else "main") for i in range(100)),
    "NTE-001": lambda: "".join(box(5 + i % 20 * 7.6, 17 + i // 20 * 8, 5.6, 5.6, "main" if i < 10 else "pale") for i in range(100)),
    "CEX-002": lambda: word(30, 24, "1, 8") + word(30, 58, "1, 3") + line([(54, 20), (84, 34)], "soft") + line([(54, 53), (84, 39)], "soft") + box(92, 22, 58, 29, "alt") + word(121, 41, "1, 1", "bg"),
    "PRP-006": lambda: "".join(box(13 + i * 35, 10, 28, 28) for i in range(4)) + "".join(line([(27 + i * 35, 38), (27 + i * 35, 54)], "alt") for i in range(4)) + box(13, 54, 133, 9, "alt"),
    "NTE-002": lambda: box(20, 40, 30, 28) + ring(65, 22, 30, 46, "alt", "4 3") + box(110, 26, 30, 42) + word(80, 50, "?", "alt", 18),
    "EXP-001": lambda: rows([4338632, 4983832, 5278203, 5654046, 5896140], 1),
    "EXP-002": surprise, "EXP-003": lambda: rows([4894416, 5430095, 5710622, 5963088, 6375114], 1), "EXP-004": sweep, "EXP-005": lag,
}


def thumb(key):
    return f'<svg class="thumb" viewBox="0 0 160 72" aria-hidden="true">{THUMBS[key]()}</svg>' if key in THUMBS else ""
