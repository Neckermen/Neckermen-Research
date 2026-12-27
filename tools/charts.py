"""Small SVG charts. Colours are placeholders so one drawing serves both themes and the site."""
import json, math, pathlib

STUDIES = pathlib.Path(__file__).resolve().parents[1] / "studies"
THEMES = {
    "light": {"ink": "#12294f", "soft": "#56678a", "line": "#cfd8e6", "main": "#1d4ed8", "alt": "#a3155a", "third": "#0a6b62", "pale": "#dbe4f3", "bg": "#ffffff"},
    "dark": {"ink": "#e8eefb", "soft": "#a9b8d6", "line": "#2f4778", "main": "#8fb4ff", "alt": "#ff9bc4", "third": "#7fdccb", "pale": "#1f3868", "bg": "#0f2148"},
    "site": {k: f"var(--{k})" for k in ("ink", "soft", "line", "main", "alt", "third", "pale", "bg")},
}
W = 720


def num(x, lang, digits=None):
    s = f"{x:,.{digits}f}" if digits is not None else f"{x:,}"
    return s.translate(str.maketrans(",.", ".,")) if lang == "pt" else s


def text(x, y, s, size=15, fill="{ink}", anchor="start", weight=400):
    s = str(s).replace("&", "&amp;").replace("<", "&lt;")
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-weight="{weight}">{s}</text>'


def svg(h, title, body, w=W):
    small = ' class="small"' if w < W else ""  # fits a phone without scrolling
    return (f'<svg xmlns="http://www.w3.org/2000/svg"{small} viewBox="-16 -10 {w+32} {h+20}" role="img" aria-label="{title}" '
            f'font-family="Archivo, Helvetica, Arial, sans-serif"><title>{title}</title>'
            f'<rect x="-16" y="-10" width="{w+32}" height="{h+20}" fill="{{bg}}"/>' + "".join(body) + "</svg>")


def bars(title, rows, lang, unit):
    """rows: (label, value, highlight). Bars start at zero."""
    x0, x1, top, step = 190, W - 110, 56, 40
    big = max(r[1] for r in rows)
    out = [text(0, 22, title, 17, weight=600)]
    for i, (label, value, hot) in enumerate(rows):
        y = top + i * step
        w = (x1 - x0) * value / big
        out += [text(x0 - 12, y + 18, label, 15, anchor="end", weight=700 if hot else 400),
                f'<rect x="{x0}" y="{y}" width="{w:.1f}" height="26" fill="{{{"main" if hot else "pale"}}}" stroke="{{main}}"/>',
                text(x0 + w + 8, y + 18, num(value, lang), 14, weight=700 if hot else 400)]
    out.append(text(x0, top + len(rows) * step + 14, unit, 13, "{soft}"))
    return svg(top + len(rows) * step + 28, title, out)


def sides(title, rows, lang, left, right):
    """rows: (label, percent). Bars grow from zero to either side."""
    w0 = 440
    x0, x1, top, step = 104, w0, 92, 34
    low, high = max(-r[1] for r in rows), max(r[1] for r in rows)
    k = (x1 - x0 - 124) / (low + high)
    mid = x0 + 62 + low * k
    out = [text(0, 22, title, 17, weight=600), text(mid - 10, 66, left, 13, "{main}", "end", 600), text(mid + 10, 66, right, 13, "{alt}", "start", 600)]
    for i, (label, v) in enumerate(rows):
        y, w = top + i * step, abs(v) * k
        s = ("+" if v > 0 else "−") + num(abs(v), lang, 1) + "%"
        out += [text(0, y + 16, label, 15), f'<rect x="{mid if v > 0 else mid - w:.1f}" y="{y}" width="{w:.1f}" height="22" fill="{{{"alt" if v > 0 else "main"}}}"/>',
                text(mid + w + 8 if v > 0 else mid - w - 8, y + 16, s, 14, anchor="start" if v > 0 else "end", weight=600)]
    end = top + len(rows) * step
    out.append(f'<line x1="{mid:.1f}" x2="{mid:.1f}" y1="{top - 8}" y2="{end}" stroke="{{ink}}" stroke-width="1.5"/>')
    return svg(end + 10, title, out, w0)


def plot(title, xlabel, ylabel, series, xticks, yticks, xlog=False, ylog=False, hline=None, right=170, h=400):
    """series: (label, points, colour, dash, marker, label_dy). ticks: (value, label)."""
    l, r, t, b = 74, W - right, 66, h - 54
    fx = (lambda v: math.log10(v)) if xlog else (lambda v: v)
    fy = (lambda v: math.log10(v)) if ylog else (lambda v: v)
    ax, bx = fx(xticks[0][0]), fx(xticks[-1][0])
    ay, by = fy(yticks[0][0]), fy(yticks[-1][0])
    X = lambda v: l + 8 + (r - l - 16) * (fx(v) - ax) / (bx - ax)
    Y = lambda v: b - 6 - (b - t - 12) * (fy(v) - ay) / (by - ay)
    o = [text(0, 22, title, 17, weight=600), text(0, 48, ylabel, 13, "{soft}")]
    for v, s in yticks:
        o += [f'<line x1="{l}" x2="{r}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="{{line}}"/>', text(l - 8, Y(v) + 5, s, 13, "{soft}", "end")]
    for v, s in xticks:
        o.append(text(X(v), b + 20, s, 13, "{soft}", "middle"))
    o.append(text((l + r) / 2, b + 44, xlabel, 13, "{soft}", "middle"))
    if hline:
        v, s = hline
        o += [f'<line x1="{l}" x2="{r}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="{{soft}}" stroke-dasharray="2 4" stroke-width="1.5"/>', text(r + 8, Y(v) + 5, s, 13, "{soft}")]
    for label, pts, colour, dash, marker, dy in series:
        d = " ".join(f"{X(x):.1f},{Y(y):.1f}" for x, y in pts)
        o.append(f'<polyline points="{d}" fill="none" stroke="{{{colour}}}" stroke-width="2.5" stroke-dasharray="{dash}"/>')
        for x, y in pts if marker else []:
            if marker == "square":
                o.append(f'<rect x="{X(x)-4:.1f}" y="{Y(y)-4:.1f}" width="8" height="8" fill="{{{colour}}}"/>')
            else:
                o.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="4" fill="{{bg}}" stroke="{{{colour}}}" stroke-width="2"/>')
        x, y = pts[-1]
        for k, part in enumerate(label.split("\n")):
            o.append(text(X(x) + 12, Y(y) + 5 + dy + 17 * k, part, 14, f"{{{colour}}}", weight=600))
    return svg(h, title, o)


def reach(seeds, limit):
    ok = [False] * (limit + 1)
    for n in range(1, limit + 1):
        ok[n] = n in seeds or any(n > s and ok[n - s] for s in seeds)
    return ok


def cells(title, n, cols, size, fill, label=None, legend=()):
    o = [text(0, 22, title, 17, weight=600)]
    gap = 3
    for k in range(n):
        x, y = (k % cols) * (size + gap), 40 + (k // cols) * (size + gap)
        f = fill(k + 1)
        o.append(f'<rect x="{x+.75}" y="{y+.75}" width="{size-1.5}" height="{size-1.5}" fill="{f[0]}" stroke="{f[2]}" stroke-width="1.5"/>')
        if label:
            o.append(text(x + size / 2, y + size / 2 + 5, k + 1, 13, f[1], "middle"))
    y = 40 + math.ceil(n / cols) * (size + gap) + 14
    x = 0
    for colour, stroke, s, width in legend:
        o += [f'<rect x="{x+.75}" y="{y}" width="16" height="16" fill="{colour}" stroke="{stroke}" stroke-width="1.5"/>', text(x + 24, y + 13, s, 14)]
        x += width
    return svg(y + 24, title, o)


def figures(lang):
    pt = lang == "pt"
    L = lambda en, p: p if pt else en
    data = lambda i: json.loads((STUDIES / f"NKR-{i}" / "results.json").read_text(encoding="utf-8"))
    n = lambda v, d=None: num(v, lang, d)
    out = {}
    kb = L("Total size in bytes. Smaller is better.", "Tamanho total em bytes. Menor é melhor.")
    lv = L("level", "nível")
    out["EXP-001"] = bars(L("Eight real files", "Oito arquivos reais"), [("XZ", 4338632, 0), ("BSL2", 4983832, 1), (f"Zstandard, {lv} 9", 5278203, 0), (f"Zstandard, {lv} 3", 5654046, 0)], lang, kb)
    out["EXP-002"] = bars(L("Six audio recordings", "Seis gravações de áudio"), [("FLAC", 1151301, 0), ("BSA3", 1214697, 1), ("BSA2", 1350153, 1), ("BSL2", 1746068, 0)], lang, kb)
    out["EXP-003"] = bars(L("Eleven real files", "Onze arquivos reais"), [("XZ", 4894416, 0), ("BSL3", 5430095, 1), ("BSL2", 5710622, 0), (f"Zstandard, {lv} 9", 5963088, 0), (f"Zstandard, {lv} 3", 6375114, 0)], lang, kb)
    s = data("EXP-004")["sweep"]
    out["EXP-004"] = plot(L("Only one position fools the sample", "Só uma posição engana a amostra"), L("Where the 8 KiB of noise start, in KiB", "Onde começam os 8 KiB de ruído, em KiB"), L("Compressed size, thousands of bytes", "Tamanho comprimido, milhares de bytes"),
        [(L("Sample decides", "Amostra decide"), [(r["noise_starts_at"] / 1024, r["sampled"]["bytes"] / 1000) for r in s], "alt", "", "circle", -12),
         (L("All 30 tested", "As 30 testadas"), [(r["noise_starts_at"] / 1024, r["all_30"]["bytes"] / 1000) for r in s], "main", "6 4", "", 12)],
        [(k, k) for k in (0, 256, 512, 768, 1024)], [(k, k) for k in (0, 20, 40, 60)])
    e = data("EXP-005")
    d = e["median_bytes_by_distance"]
    top, x0, base, hh = 66, 60, 330, 250
    o = [text(0, 22, L("Eight sensors: only multiples of eight help", "Oito sensores: só múltiplos de oito ajudam"), 17, weight=600), text(0, 48, L("Compressed size, thousands of bytes", "Tamanho comprimido, milhares de bytes"), 13, "{soft}")]
    Y = lambda v: base - hh * v / 65000
    for v in (0, 20000, 40000, 60000):
        o += [f'<line x1="{x0}" x2="{W}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="{{line}}"/>', text(x0 - 8, Y(v) + 5, v // 1000, 13, "{soft}", "end")]
    for i, (k, v) in enumerate(d.items()):
        x = x0 + 10 + i * 27
        hot = int(k) % 8 == 0
        o.append(f'<rect x="{x}" y="{Y(v):.1f}" width="19" height="{base-Y(v):.1f}" fill="{{{"main" if hot else "pale"}}}" stroke="{{main}}"/>')
        if hot:
            o.append(text(x + 9.5, Y(v) - 8, n(round(v / 1000, 1), 1), 14, anchor="middle", weight=700))
        if hot or k in ("1", "4", "12", "20"):
            o.append(text(x + 9.5, base + 20, k, 13, "{soft}", "middle"))
    fl = e["floor_bytes_log2_3"]
    o += [f'<line x1="{x0}" x2="{W}" y1="{Y(fl):.1f}" y2="{Y(fl):.1f}" stroke="{{alt}}" stroke-width="2" stroke-dasharray="6 4"/>',
          text(x0, base + 74, L(f"Dashed line: theoretical floor, {n(round(fl/1000,1),1)} thousand bytes", f"Linha tracejada: piso teórico, {n(round(fl/1000,1),1)} mil bytes"), 13, "{alt}"),
          text((x0 + W) / 2, base + 46, L("Distance back, in bytes", "Distância para trás, em bytes"), 13, "{soft}", "middle")]
    out["EXP-005"] = svg(base + 88, L("Compressed size by distance", "Tamanho comprimido por distância"), o)
    p = data("EXP-007")["proofs"]["loose_files"]["encoded"]
    out["EXP-007"] = bars(L("86 files never opened before", "86 arquivos nunca abertos antes"), [(m if k else m.replace("padrao", L("standard", "padrão")), p[m], not k) for k, m in enumerate(("BSL5 padrao", "BSL4", "XZ 9e", "Zstandard 22", "BSL3", "BSL2"))], lang, kb)
    b = data("EXP-008")["duels"]["best PAQ, by type"]
    names = {"program": ("Programs", "Programas"), "code": ("Source code", "Código"), "text": ("Text", "Texto"), "data": ("Data", "Dados"), "png": ("PNG", "PNG"), "jpeg": ("JPEG", "JPEG"), "sound": ("Sound", "Som"), "font": ("Fonts", "Fontes"), "package": ("Packages", "Pacotes")}
    out["EXP-008"] = sides(L("BSL5 file size against the best PAQ result", "Tamanho no BSL5 contra o melhor do PAQ"), sorted(((L(*names[k]), v["change_percent"]) for k, v in b.items()), key=lambda r: r[1]), lang, L("BSL5 is smaller", "BSL5 é menor"), L("BSL5 is larger", "BSL5 é maior"))
    e = data("PRP-007")["energy_after_turns"]
    out["PRP-007"] = plot(L("Energy of a spring that should keep it forever", "Energia de uma mola que deveria conservá-la para sempre"), L("Turns", "Voltas"), L("Energy, starting from 1", "Energia, começando em 1"),
        [(L("Old speed", "Velocidade antiga"), [(k, v) for k, v in e["euler"] if k <= 10], "alt", "", "circle", 0), (L("New speed", "Velocidade nova"), [(k, v) for k, v in e["symplectic"] if k <= 10], "main", "", "square", 0)],
        [(1, "1"), (4, "4"), (7, "7"), (10, "10")], [(0.5, n(0.5, 1)), (1, "1"), (10, "10"), (100, "100"), (1000, n(1000))], ylog=True)
    c = data("PRP-009")["cost_of_each_belief_when_the_truth_is_0.9"]
    out["PRP-009"] = plot(L("What a belief costs when the real chance is 90%", "Quanto custa uma crença quando a chance real é 90%"), L("Chance you believe", "Chance em que você acredita"), L("Bits per event", "Bits por evento"),
        [(L("Cost", "Custo"), c, "main", "", None, 0)], [(0, "0%"), (0.5, "50%"), (1, "100%")], [(0, "0"), (1, "1"), (2, "2"), (3, "3"), (4, "4")], hline=(0.469, L("Lowest: 0.469", "Mínimo: 0,469")))
    a = data("EXP-006")
    gap = {int(k): a["binary"][k] - a["best"][k] for k in a["best"]}
    shade = {0: ("{bg}", "{ink}", "{line}"), 1: ("{pale}", "{ink}", "{pale}"), 2: ("{main}", "{bg}", "{main}"), 4: ("{alt}", "{bg}", "{alt}")}
    out["EXP-006"] = cells(L("Exponents 1 to 256, row by row: steps the usual method wastes", "Expoentes de 1 a 256, linha a linha: passos que o método usual desperdiça"), 256, 32, 19.4, lambda k: shade[gap[k]],
        legend=[("{bg}", "{line}", L("none", "nenhum"), 110), ("{pale}", "{pale}", "1", 70), ("{main}", "{main}", "2", 70), ("{alt}", "{alt}", L("4, only at 255", "4, só em 255"), 150)])
    m = {int(k): v for k, v in data("PRP-005")["means"].items() if int(k) >= 10}
    out["PRP-005"] = plot(L("Average steps to find the common divisor", "Média de passos até achar o divisor comum"), L("n (each step to the right multiplies n by 10)", "n (cada marca à direita multiplica n por 10)"), L("Average steps", "Média de passos"),
        [(L("Subtractions", "Subtrações"), [(k, v["subtractions"]) for k, v in m.items()], "alt", "", "circle", 0), (L("Divisions", "Divisões"), [(k, v["divisions"]) for k, v in m.items()], "main", "", "square", 0)],
        [(10, "10"), (100, "100"), (1000, n(1000)), (10000, n(10000)), (100000, n(100000))], [(k, k) for k in (0, 20, 40, 60, 80)], xlog=True, right=70)
    def two(p, beta):
        ind = sum(math.comb(4, i) * p**i * (1 - p) ** (4 - i) for i in (2, 3, 4))
        return 100 * (beta * p + (1 - beta) * ind)
    ps = [10 ** (-3 + 2 * i / 24) for i in range(25)]
    pc = lambda v: n(v).rstrip("0").rstrip(".,") + "%" if v < 1 else f"{v}%"
    out["PRP-006"] = plot(L("Chance of losing two of four machines", "Chance de perder duas de quatro máquinas"), L("Chance that each machine fails", "Chance de cada máquina falhar"), L("Chance of losing at least two", "Chance de perder pelo menos duas"),
        [(L("Always shared", "Sempre comum"), [(100 * p, two(p, 1)) for p in ps], "alt", "", "", -16), (L("One in ten shared", "Uma em dez comum"), [(100 * p, two(p, .1)) for p in ps], "third", "9 5", "", 2), (L("Independent", "Independentes"), [(100 * p, two(p, 0)) for p in ps], "main", "2 4", "", 20)],
        [(.1, pc(.1)), (.3, pc(.3)), (1, "1%"), (3, "3%"), (10, "10%")], [(.0001, L("0.0001%", "0,0001%")), (.001, pc(.001)), (.01, pc(.01)), (.1, pc(.1)), (1, "1%"), (10, "10%")], True, True)
    f = lambda p, q: [(k, p / (p + q) + (1 - p - q) ** k * (0 - p / (p + q))) for k in range(21)]
    out["PRP-004"] = plot(L("Three systems, all starting in state 0", "Três sistemas, todos partindo do estado 0"), L("Steps", "Passos"), L("Chance of being in state 1", "Chance de estar no estado 1"),
        [("p = q = 1", f(1, 1)[:20], "alt", "4 3", "", 0), (L("p = 0.30, q = 0.40", "p = 0,30 e q = 0,40"), f(.3, .4), "main", "", "", 0), (L("p = 0.03, q = 0.10", "p = 0,03 e q = 0,10"), f(.03, .1), "third", "9 5", "", 4)],
        [(k, k) for k in (0, 5, 10, 15, 20)], [(0, 0), (.25, n(.25)), (.5, n(.5)), (.75, n(.75)), (1, 1)])
    ns = [10 ** (i / 20) for i in range(61)]
    out["CEX-001"] = plot(L("What zero failures still allows", "O que zero falhas ainda permite"), L("Random tests, none failed", "Testes sorteados, nenhum falhou"), L("Highest failure rate compatible with 95% confidence", "Maior taxa de falha compatível com 95% de confiança"),
        [("", [(k, 100 * (1 - .05 ** (1 / k))) for k in ns], "alt", "", "", 0)],
        [(k, n(k)) for k in (1, 3, 10, 30, 100, 300, 1000)], [(k, f"{k}%") for k in (0, 25, 50, 75, 100)], xlog=True, right=20, h=360)
    ok = reach({6, 10, 15}, 60)
    out["PRP-002"] = cells(L("Numbers reachable from 6, 10 and 15", "Números alcançáveis a partir de 6, 10 e 15"), 60, 15, 45, lambda k: ("{alt}", "{bg}", "{alt}") if k in (6, 10, 15) else ("{main}", "{bg}", "{main}") if ok[k] else ("{bg}", "{soft}", "{line}"), True,
        [("{alt}", "{alt}", L("seed", "semente"), 120), ("{main}", "{main}", L("reachable", "alcançável"), 140), ("{bg}", "{line}", L("never reached", "nunca alcançado"), 150)])
    return out


def paint(drawing, theme):
    for k, v in THEMES[theme].items():
        drawing = drawing.replace("{" + k + "}", v)
    return drawing
