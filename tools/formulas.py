"""Interactive notation: every part of a formula has an explanation written for that study.

studies/<study>/formulas.json holds the formulas and the meaning of each letter there. A letter never has a shared
meaning, because p is a chance in one study and a speed in another. Only signs such as = and + are shared,
in studies/_signs.json. A formula goes where its study says <!-- formula: name -->.
"""
import html, json, pathlib, re
from fractions import Fraction
from math import comb, log2

STUDIES = pathlib.Path(__file__).resolve().parents[1] / "studies"
T = {
    "en": dict(open="Understand this formula", words="In words", numbers="With numbers", part="Part", basic="Basic", exact="Technical", level="Level of the explanation", hint="Press any part of the formula."),
    "pt": dict(open="Entender esta fórmula", words="Em palavras", numbers="Com números", part="Parte", basic="Básico", exact="Técnico", level="Nível da explicação", hint="Toque em qualquer parte da fórmula."),
}
LIMIT = {"name": 34, "basic": 170, "exact": 170, "reading": 170, "numbers": 190}
MARK = re.compile(r"<!-- formula: ([\w-]+) -->(?:\n<details>.*?</details>\n<!-- /formula -->)?", re.S)
esc = html.escape
SMALL = {"sup": ("⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻ⁿⁱᵏ", "0123456789+−nik"), "sub": ("₀₁₂₃₄₅₆₇₈₉₊ₙₗᵣ", "0123456789+nlr")}


def neat(text):
    """Small raised and lowered characters are missing from some fonts, so the site draws them as real sup and sub."""
    out = esc(text)
    for tag, (odd, plain) in SMALL.items():
        out = re.sub(f"[{odd}]+", lambda m: f"<{tag}>{m.group(0).translate(str.maketrans(odd, plain))}</{tag}>", out)
    return out




def load(folder):
    path = folder / "formulas.json"
    if not path.exists():
        return {}
    d = json.loads(path.read_text(encoding="utf-8"))
    signs = json.loads((STUDIES / "_signs.json").read_text(encoding="utf-8"))
    return {f["id"]: {**f, "symbols": {**signs, **d["symbols"]}, "own": d["symbols"]} for f in d["formulas"]}


show = lambda text, l: text[l] if isinstance(text, dict) else text
whole = lambda f, l: "".join(show(text, l) for text, _ in f["parts"])


def entries(f, l):
    """Each part once, in reading order, with every form in which it appears."""
    out = {}
    for text, key in f["parts"]:
        if key:
            forms = out.setdefault(key, [])
            if show(text, l).strip() not in forms:
                forms.append(show(text, l).strip())
    return [(key, " ".join(forms), f["symbols"][key][l]) for key, forms in out.items()]


def for_github(f, l):
    """GitHub runs no scripts, so the same content becomes a table."""
    t, cell = T[l], lambda s: s.replace("|", "\\|")
    rows = [f"| `{cell(forms)}` {e['name']} | {cell(e['basic'])} | {cell(e['exact'])} |" for _, forms, e in entries(f, l)]
    return "\n".join([f"<!-- formula: {f['id']} -->", "<details>", f"<summary>{t['open']}: <code>{esc(whole(f, l))}</code></summary>", "", f"**{t['words']}.** {f['reading'][l]}", "",
                      f"| {t['part']} | {t['basic']} | {t['exact']} |", "|:--|:--|:--|", *rows, "", f"**{t['numbers']}.** {f['numbers'][l]}", "", "</details>", "<!-- /formula -->"])


def for_site(f, l):
    """Complete without scripts. The script turns the parts into buttons and shows one explanation at a time."""
    t = T[l]
    line = "".join(f'<span data-k="{esc(key)}">{neat(show(text, l).strip())}</span>' if key else " " for text, key in f["parts"])
    items = "".join(f'<div data-k="{esc(key)}"><dt><span class="sym">{neat(forms)}</span> {neat(e["name"])}</dt><dd class="basic">{neat(e["basic"])}</dd><dd class="exact">{neat(e["exact"])}</dd></div>' for key, forms, e in entries(f, l))
    return (f'<details class="fx"><summary><span class="ask-fx">{t["open"]}</span> <span class="plain-fx">{neat(whole(f, l))}</span></summary><div class="fx-in">'
            f'<p class="fx-say"><b>{t["words"]}.</b> {neat(f["reading"][l])}</p><div class="fx-line" role="group" aria-label="{t["hint"]}">{line}</div>'
            f'<div class="fx-levels" role="group" aria-label="{t["level"]}" hidden><button type="button" data-level="basic" aria-pressed="true">{t["basic"]}</button><button type="button" data-level="exact" aria-pressed="false">{t["exact"]}</button><span>{t["hint"]}</span></div>'
            f'<dl class="fx-parts" aria-live="polite">{items}</dl><p class="fx-num"><b>{t["numbers"]}.</b> {neat(f["numbers"][l])}</p></div></details>')


def problems(folder, readme):
    """Yes or no checks. readme(language) gives the text of the study."""
    out, forms = [], load(folder)
    bad = lambda text: out.append(f"{folder.name}: {text}")
    for l in T:
        marks = [m.group(1) for m in MARK.finditer(readme(l))]
        if sorted(marks) != sorted(forms):
            bad(f"formulas placed in the {l} text {marks}, written {list(forms)}")
    for f in forms.values():
        for l in T:
            text = MARK.sub("", readme(l))
            if whole(f, l) not in text:
                bad(f"{f['id']}: the {l} text does not contain {whole(f, l)}")
            for field in ("reading", "numbers"):
                if not 0 < len(f[field][l]) <= LIMIT[field]:
                    bad(f"{f['id']}: {field} in {l} has {len(f[field][l])} characters")
        for text, key in f["parts"]:
            if key is None:
                if show(text, "en").strip():
                    bad(f"{f['id']}: {text} has no explanation")
            elif key not in f["symbols"]:
                bad(f"{f['id']}: {key} has no explanation")
            elif key not in f["own"] and re.search(r"[^\W\d_]", show(text, "en")):
                bad(f"{f['id']}: the letter in {text} needs an explanation of its own in this study")
        for test in f["check"]:
            if eval(test, {"F": Fraction, "comb": comb, "log2": log2}) is not True:
                bad(f"{f['id']}: the example is wrong, {test}")
        if not f["check"]:
            bad(f"{f['id']}: the example has no check")
    used = {key for f in forms.values() for _, key in f["parts"]}
    for f in list(forms.values())[:1]:
        for key, e in f["symbols"].items():
            if key in f["own"] and key not in used:
                bad(f"{key} is explained and never used")
            for l in T:
                for field in ("name", "basic", "exact"):
                    if not 0 < len(e[l][field]) <= LIMIT[field]:
                        bad(f"{key}: {field} in {l} has {len(e[l][field])} characters")
    return out
