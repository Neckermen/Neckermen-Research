"""Draws the README banners. Text becomes outlines, so it looks the same everywhere. Needs: pip install fonttools brotli"""
import pathlib
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen
import charts

ROOT = pathlib.Path(__file__).resolve().parents[1]


def font(weight, width):
    return instantiateVariableFont(TTFont(ROOT / "docs/assets/fonts/archivo.woff2"), {"wght": weight, "wdth": width})


BOLD, PLAIN = font(690, 112), font(430, 100)


def words(f, s, x, y, size, fill):
    k, cmap, gs, out = size / f["head"].unitsPerEm, f.getBestCmap(), f.getGlyphSet(), []
    for ch in s:
        pen = SVGPathPen(gs)
        g = gs[cmap[ord(ch)]]
        g.draw(pen)
        out.append(f'<path transform="translate({x:.1f} {y}) scale({k:.4f} {-k:.4f})" d="{pen.getCommands()}"/>')
        x += g.width * k
    return f'<g fill="{fill}">' + "".join(out) + "</g>"


TAG = {"en": ("Independent research in", "mathematics and computing"), "pt": ("Pesquisa independente em", "matemática e computação")}
ok = charts.reach({11, 15, 24}, 98)
for lang, (a, b) in TAG.items():
    for theme in ("light", "dark"):
        c = charts.THEMES[theme]
        o = [f'<rect width="1280" height="320" fill="{c["bg"]}"/>', words(BOLD, "Neckermen", 48, 118, 74, c["ink"]), words(BOLD, "Research Lab", 48, 194, 74, c["ink"]),
             words(PLAIN, a, 48, 248, 26, c["soft"]), words(PLAIN, b, 48, 280, 26, c["soft"])]
        for k in range(98):
            x, y = 676 + k % 14 * 40, 23 + k // 14 * 40
            f = c["alt"] if k + 1 in (11, 15, 24) else c["main"] if ok[k + 1] else c["bg"]
            o.append(f'<rect x="{x}" y="{y}" width="34" height="34" fill="{f}" stroke="{c["line"] if f == c["bg"] else f}" stroke-width="1.5"/>')
        alt = "Neckermen Research Lab. " + a + " " + b
        (ROOT / "assets" / f"banner-{lang}-{theme}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 320" role="img" aria-label="{alt}"><title>{alt}</title>{"".join(o)}</svg>\n', encoding="utf-8")
