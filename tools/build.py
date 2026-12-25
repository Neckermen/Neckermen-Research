"""Builds the README index, study headers, figures and the site in docs/. Usage: python tools/build.py

Needs: pip install markdown
A new study needs only its folder in studies/. Nothing here has to change unless it opens a new field.
"""
import html, json, pathlib, re
import markdown
import charts
from thumbs import thumb

ROOT = pathlib.Path(__file__).resolve().parents[1]
STUDIES, DOCS, ASSETS = ROOT / "studies", ROOT / "docs", ROOT / "assets"
REPO = "https://github.com/Neckermen/Neckermen-Research"
SITE = "https://neckermen.github.io/Neckermen-Research/docs"  # Pages serves the repository root
SITE_LIVE = True  # shows the site link in the README
LANGS = ("en", "pt")
FILE = {"en": "README.md", "pt": "README.pt-BR.md"}

FIELDS = [
    ("math", {"en": "Mathematics", "pt": "Matemática"}, [
        ("number", {"en": "Number theory", "pt": "Teoria dos números"}),
        ("algebra", {"en": "Algebra", "pt": "Álgebra"}),
        ("comb", {"en": "Combinatorics", "pt": "Combinatória"}),
        ("context", {"en": "Contextual utility", "pt": "Utilidade contextual"})]),
    ("stats", {"en": "Probability and statistics", "pt": "Probabilidade e estatística"}, [
        ("prob", {"en": "Random processes", "pt": "Processos aleatórios"}),
        ("infer", {"en": "Inference and evidence", "pt": "Inferência e evidência"})]),
    ("algo", {"en": "Algorithms", "pt": "Algoritmos"}, [
        ("struct", {"en": "Data structures", "pt": "Estruturas de dados"})]),
    ("dist", {"en": "Distributed systems", "pt": "Sistemas distribuídos"}, [
        ("rel", {"en": "Reliability", "pt": "Confiabilidade"}),
        ("ledger", {"en": "Incomplete records", "pt": "Registros incompletos"})]),
    ("comp", {"en": "Data compression", "pt": "Compressão de dados"}, [
        ("codec", {"en": "Codecs", "pt": "Codificadores"}),
        ("limits", {"en": "Choices and limits", "pt": "Escolhas e limites"})]),
]
EVIDENCE = {
    "proved": ({"en": "Proved", "pt": "Demonstrado"}, {"en": "The argument is complete and holds in every case it covers.", "pt": "O argumento está completo e vale em todos os casos que abrange."}),
    "refuted": ({"en": "Refuted", "pt": "Refutado"}, {"en": "A counterexample shows that a tempting claim is false.", "pt": "Um contraexemplo mostra que uma afirmação tentadora é falsa."}),
    "measured": ({"en": "Measured", "pt": "Medido"}, {"en": "The result describes what was tested. It may not hold elsewhere.", "pt": "O resultado descreve o que foi testado. Pode não valer em outros casos."}),
    "open": ({"en": "Open hypothesis", "pt": "Hipótese aberta"}, {"en": "Stated clearly enough to be tested, not yet settled.", "pt": "Enunciada com clareza suficiente para ser testada, ainda sem resposta."}),
    "example": ({"en": "Worked example", "pt": "Exemplo"}, {"en": "Illustrative numbers that explain an idea. Not an experiment.", "pt": "Números ilustrativos que explicam uma ideia. Não é um experimento."}),
}
NOVELTY = {
    "conjecture": {"en": "General hypothesis by Neckermen, illustrated with known examples", "pt": "Hipótese geral de Neckermen, ilustrada com exemplos conhecidos"},
    "known": {"en": "Known result, rederived or explained here", "pt": "Resultado conhecido, deduzido de novo ou explicado aqui"},
    "elementary": {"en": "Elementary result, no priority claimed", "pt": "Resultado elementar, sem reivindicar prioridade"},
    "own": {"en": "Original measurements of known techniques", "pt": "Medições próprias de técnicas conhecidas"},
}
MONTHS = {"en": "January February March April May June July August September October November December".split(),
          "pt": "janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro".split()}
T = {
    "en": dict(lang="en", visit="Open the interactive site", other="Português", tag="Independent research in mathematics and computing", lead="Each record says what was proved, what was measured, and where it stops holding.",
        browse="Browse the archive", search="Search the archive", all="All", record="record", records="records", read="Read the full study", none="No record matches. Clear the search or choose another kind of evidence.",
        clear="Clear filters", openall="Open all fields", closeall="Close all fields", dark="Dark theme", total="studies", how="How to read a record", hownote="Every record states how its result is supported. The code in the name repeats it: HYP for a hypothesis, PRP for a proposition, CEX for a counterexample, EXP for an experiment and NTE for a note.",
        novel="A separate line says what is new. Most of what is here is known mathematics, explained and checked again. When we looked for an earlier source and did not find one, the record says so and still claims no priority.",
        join="Take part", joinnote="A failed replication is as useful as a successful one.", disc="Ask or discuss", issue="Report an error", contrib="Propose a study", rep="Repeat a compression test", home="Archive", theme="Theme", skip="Skip to content",
        contents="In this study", recorded="Recorded on", src="Source on GitHub", check="Run the check", checknote="This program recomputes the numbers quoted here.", saved="saved results", prev="Previous", next="Next", cite="How to cite", foot="Maintained by Neckermen.",
        field_cap="Combine the magenta numbers by adding and multiplying, as often as you like. Blue squares can be reached. Empty ones never can.", field_hint="Press any square to add or remove a starting number.", why="Why multiplying does not help", status="Evidence"),
    "pt": dict(lang="pt-BR", visit="Abrir o site interativo", other="English", tag="Pesquisa independente em matemática e computação", lead="Cada registro diz o que foi provado, o que foi medido e onde o resultado deixa de valer.",
        browse="Explore o acervo", search="Buscar no acervo", all="Todos", record="registro", records="registros", read="Ler o estudo completo", none="Nenhum registro corresponde. Limpe a busca ou escolha outro tipo de evidência.",
        clear="Limpar filtros", openall="Abrir todas as áreas", closeall="Fechar todas as áreas", dark="Tema escuro", total="estudos", how="Como ler um registro", hownote="Todo registro informa como seu resultado se sustenta. O código no nome repete a informação: HYP para hipótese, PRP para proposição, CEX para contraexemplo, EXP para experimento e NTE para nota.",
        novel="Uma linha separada diz o que há de novo. A maior parte do que está aqui é matemática conhecida, explicada e conferida de novo. Quando procuramos uma fonte anterior e não achamos, o registro diz isso e ainda assim não reivindica prioridade.",
        join="Participe", joinnote="Uma reprodução que falha é tão útil quanto uma que dá certo.", disc="Perguntar ou discutir", issue="Apontar um erro", contrib="Propor um estudo", rep="Repetir um teste de compressão", home="Acervo", theme="Tema", skip="Ir para o conteúdo",
        contents="Neste estudo", recorded="Registrado em", src="Fonte no GitHub", check="Rodar a verificação", checknote="Este programa recalcula os números citados aqui.", saved="resultados salvos", prev="Anterior", next="Próximo", cite="Como citar", foot="Mantido por Neckermen.",
        field_cap="Combine os números em magenta somando e multiplicando, quantas vezes quiser. Os quadrados azuis são alcançáveis. Os vazios nunca são.", field_hint="Toque em qualquer quadrado para incluir ou retirar um número inicial.", why="Por que multiplicar não ajuda", status="Evidência"),
}
WIDGETS = {"NKR-HYP-001": "dial", "NKR-PRP-002": "field", "NKR-PRP-004": "chain", "NKR-PRP-005": "euclid", "NKR-PRP-006": "machines", "NKR-CEX-001": "bound"}
LABS = {"NKR-EXP-001": "bytes", "NKR-EXP-003": "bytes", "NKR-EXP-004": "noise", "NKR-EXP-005": "lag", "NKR-EXP-006": "power", "NKR-CEX-002": "prefix", "NKR-PRP-001": "parity"}  # tools/lab.js
esc = html.escape


def write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content.rstrip() + "\n", encoding="utf-8")


def load():
    out = []
    for d in STUDIES.glob("NKR-*"):
        s = json.loads((d / "study.json").read_text(encoding="utf-8"))
        s["dir"] = d
        for l in LANGS:
            body = re.sub(r"<!-- (head|foot) -->.*?<!-- /\1 -->\s*", "", (d / FILE[l]).read_text(encoding="utf-8"), flags=re.S).strip()
            s.setdefault("body", {})[l] = body
            s.setdefault("sections", {})[l] = re.findall(r"^## (.+?)\n(.*?)(?=^## |\Z)", body, re.S | re.M)
        out.append(s)
    order = [(f, sub) for f, _, subs in FIELDS for sub, _ in subs]
    return sorted(out, key=lambda s: (order.index((s["field"], s["subfield"])), s["order"]))


def date(iso, l):
    y, m, d = iso.split("-")
    return f"{int(d)} {MONTHS['en'][int(m)-1]} {y}" if l == "en" else f"{int(d)} de {MONTHS['pt'][int(m)-1]} de {y}"


def slug(s):
    return re.sub(r"[^\w\- ]", "", s.lower()).strip().replace(" ", "-")


# ---------- GitHub pages ----------
def picture(base, name, l, alt):
    return (f'<picture><source media="(prefers-color-scheme: dark)" srcset="{base}{name}-{l}-dark.svg">'
            f'<img src="{base}{name}-{l}-light.svg" alt="{esc(alt)}"></picture>')


def study_readmes(studies, figs):
    for s in studies:
        key = s["id"][4:]
        for l in LANGS:
            t, o = T[l], "pt" if l == "en" else "en"
            home = "../../" + FILE[l]
            head = [f"<!-- head -->\n[{t['home']}]({home}) / {s['id']} / [{t['other']}]({FILE[o]})\n", f"# {s['title'][l]}\n", f"**{s['question'][l]}**\n\n{s['answer'][l]}\n",
                    f"{EVIDENCE[s['evidence']][0][l]}. {NOVELTY[s['novelty']][l]}. {t['recorded']} {date(s['date'], l)}.\n"]
            if key in figs[l]:
                head.append(picture("../../assets/figures/", s["id"], l, re.search(r"<title>(.*?)</title>", figs[l][key]).group(1)) + "\n")
            foot = ""
            if (s["dir"] / "verify.py").exists():
                foot = f"\n\n<!-- foot -->\n## {t['check']}\n\n{t['checknote']} [verify.py](verify.py), [{t['saved']}](results.json).\n\n```bash\npython studies/{s['id']}/verify.py\n```\n<!-- /foot -->"
            write(s["dir"] / FILE[l], "\n".join(head) + "<!-- /head -->\n\n" + s["body"][l] + foot)


def home_readmes(studies):
    for l in LANGS:
        t, o = T[l], "pt" if l == "en" else "en"
        p = [picture("assets/", "banner", l, "Neckermen Research Lab. " + t["tag"]), f"\n[{t['other']}]({FILE[o]})\n", f"{t['tag']}. {t['lead']}\n"]
        if SITE_LIVE:
            p.append(f"**[{t['visit']}]({SITE}/{l}/index.html)**\n")
        p.append(f"## {t['browse']}\n")
        for f, name, subs in FIELDS:
            mine = [s for s in studies if s["field"] == f]
            if not mine:
                continue
            p.append(f"<details>\n<summary><strong>{name[l]}</strong> ({len(mine)})</summary>\n<br>\n")
            for sub, sname in subs:
                these = [s for s in mine if s["subfield"] == sub]
                if not these:
                    continue
                p.append(f"<blockquote>\n<details>\n<summary>{sname[l]} ({len(these)})</summary>\n<br>\n")
                for s in these:
                    url = f"studies/{s['id']}/{FILE[l]}"
                    links = ", ".join(f"[{h.lower()}]({url}#{slug(h)})" for h, _ in s["sections"][l][1:])
                    p.append(f"<blockquote>\n<details>\n<summary>{esc(s['question'][l])}</summary>\n<br>\n\n**{s['title'][l]}**\n\n{s['answer'][l]}\n\n{EVIDENCE[s['evidence']][0][l]}. {NOVELTY[s['novelty']][l]}.\n\n[{t['read']}, {s['id']}]({url})\n\n{links[0]}{links[1].upper()}{links[2:]}\n\n</details>\n</blockquote>\n")
                p.append("</details>\n</blockquote>\n")
            p.append("</details>\n")
        p.append(f"<details>\n<summary><strong>{t['how']}</strong></summary>\n<br>\n\n{t['hownote']}\n")
        p += [f"- **{a[l]}.** {b[l]}" for a, b in EVIDENCE.values()]
        c = "" if l == "en" else ".pt-BR"
        p.append(f"\n{t['novel']}\n\n</details>\n\n## {t['join']}\n\n{t['joinnote']}\n\n- [{t['disc']}]({REPO}/discussions)\n- [{t['issue']}]({REPO}/issues/new/choose)\n- [{t['contrib']}](CONTRIBUTING{c}.md)\n- [{t['rep']}](guides/README{c}.md)\n- [{t['cite']}](AUTHORS{c}.md)")
        write(ROOT / FILE[l], "\n".join(p))


# ---------- Site ----------
MARK = {
    "proved": '<rect x="2" y="2" width="16" height="16"/>',
    "refuted": '<path d="M2 2h13L2 15z"/><path d="M18 5v13H5z"/>',
    "measured": '<path d="M2 12h4v6H2zM8 7h4v11H8zM14 2h4v16h-4z"/>',
    "open": '<path d="M18 7V2H2v16h16v-5" fill="none" stroke="currentColor" stroke-width="2.5"/>',
    "example": '<rect x="3" y="3" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2"/><rect x="8" y="8" width="4" height="4"/>',
}
mark = lambda e: f'<svg class="mark {e}" viewBox="0 0 20 20" aria-hidden="true" fill="currentColor">{MARK[e]}</svg>'
LOGO = '<svg class="logo" viewBox="0 0 31 31" aria-hidden="true">' + "".join(
    f'<rect x="{k%3*11+.75}" y="{k//3*11+.75}" width="7.5" height="7.5" class="{"s" if k+1 in (3,5) else "r" if charts.reach({3,5},9)[k+1] else "g"}"/>' for k in range(9)) + "</svg>"


def to_html(md, l):
    def link(m):
        text, url = m.group(1), m.group(2)
        k = re.match(r"\.\./(NKR-[A-Z]+-\d+)/README", url)
        if k:
            return f"[{text}]({k.group(1)}.html)"
        if url.startswith("../../"):
            return f"[{text}]({REPO}/blob/main/{url[6:]})"
        return m.group(0)
    h = markdown.markdown(re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", link, md), extensions=["tables", "sane_lists"])
    return re.sub(r"<th([^>]*)></th>", r"<td\1></td>", h).replace("<table>", '<div class="table"><table>').replace("</table>", "</table></div>")


def page(l, name, title, desc, body, depth=1, extra=""):
    t, o = T[l], "pt" if l == "en" else "en"
    up = "../" * depth
    return f"""<!doctype html>
<html lang="{t['lang']}">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title><meta name="description" content="{esc(desc)}">
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:image" content="{SITE}/assets/share-{l}.png"><meta name="twitter:card" content="summary_large_image">
<link rel="alternate" hreflang="{T[o]['lang']}" href="{SITE}/{o}/{name}"><link rel="canonical" href="{SITE}/{l}/{name}">
<meta name="color-scheme" content="light dark">
<link rel="icon" href="{up}assets/icon.svg" type="image/svg+xml"><link rel="stylesheet" href="{up}assets/site.css">
<script>try{{var t=localStorage.getItem("theme");if(t)document.documentElement.dataset.theme=t}}catch(e){{}}</script>
<script src="{up}assets/site.js" defer></script>{extra}
</head>
<body>
<a class="skip" href="#main">{t['skip']}</a>
<header class="bar"><a class="brand" href="index.html">{LOGO}<span>Neckermen Research Lab</span></a>
<nav aria-label="Neckermen Research Lab"><a href="index.html#archive">{t['home']}</a><a href="index.html#how">{t['how']}</a><a href="{REPO}">GitHub</a></nav>
<div class="tools"><a href="../{o}/{name}" lang="{T[o]['lang']}" hreflang="{T[o]['lang']}">{t['other']}</a><button type="button" id="theme" aria-pressed="false" aria-label="{t['dark']}" title="{t['dark']}"><svg viewBox="0 0 20 20" aria-hidden="true"><circle cx="10" cy="10" r="7.500" fill="none" stroke="currentColor" stroke-width="1.800"/><path d="M10 2.500a7.500 7.500 0 0 1 0 15z" fill="currentColor"/></svg></button></div></header>
<main id="main">
{body}
</main>
<footer><p>{t['foot']} <a href="{REPO}/blob/main/AUTHORS{'' if l == 'en' else '.pt-BR'}.md">{t['cite']}</a></p></footer>
</body>
</html>"""


def site(studies, figs):
    for l in LANGS:
        t, c = T[l], "" if l == "en" else ".pt-BR"
        # home
        tree = []
        for f, name, subs in FIELDS:
            mine = [s for s in studies if s["field"] == f]
            if not mine:
                continue
            inner = []
            for sub, sname in subs:
                these = [s for s in mine if s["subfield"] == sub]
                if not these:
                    continue
                rows = []
                for s in these:
                    ev = EVIDENCE[s["evidence"]][0][l]
                    find = esc(" ".join([s["id"], s["title"][l], s["question"][l], s["answer"][l], name[l], sname[l], ev]).lower())
                    rows.append(f'<li class="study" data-evidence="{s["evidence"]}" data-find="{find}">{thumb(s["id"][4:])}<p class="sub">{sname[l]}</p><h4><a href="{s["id"]}.html">{esc(s["question"][l])}</a></h4><p class="answer">{esc(s["answer"][l])}</p>'
                                f'<p class="ev">{mark(s["evidence"])}<span>{ev}</span><span class="id">{s["id"]}</span></p></li>')
                inner += rows
            k = len(mine)
            tree.append(f'<details class="field"{"" if tree else " open"}><summary><h3>{name[l]}</h3><span class="names">{", ".join(n[l] for u, n in subs if any(s["subfield"] == u for s in mine))}</span><span class="n">{k} {t["record"] if k == 1 else t["records"]}</span></summary><ul class="cards">{"".join(inner)}</ul></details>')
        used = [e for e in EVIDENCE if any(s["evidence"] == e for s in studies)]
        chips = f'<button type="button" class="chip" data-kind="" aria-pressed="true">{t["all"]}</button>' + "".join(f'<button type="button" class="chip" data-kind="{e}" aria-pressed="false">{mark(e)}{EVIDENCE[e][0][l]}</button>' for e in used)
        defs = "".join(f"<div><dt>{mark(e)}{EVIDENCE[e][0][l]}</dt><dd>{EVIDENCE[e][1][l]}</dd></div>" for e in EVIDENCE)
        body = f"""<section class="hero"><div class="say"><h1>{t['tag']}</h1><p>{t['lead']}</p><a class="button" href="#archive">{t['browse']}</a></div>
<figure class="play"><div data-widget="field" data-n="96" data-seeds="11 15 24"></div><figcaption>{t['field_cap']} <span class="hint">{t['field_hint']}</span> <a href="NKR-PRP-002.html">{t['why']}</a></figcaption></figure></section>
<section id="archive"><h2>{t['browse']}</h2><div class="filters"><label class="find"><span>{t['search']}</span><input type="search" id="q" autocomplete="off"></label><div class="chips" role="group" aria-label="{t['status']}">{chips}</div></div>
<div class="count"><p id="shown" aria-live="polite" data-word="{t['total']}">{len(studies)} {t['total']}</p><button type="button" id="all" data-open="{t['openall']}" data-close="{t['closeall']}">{t['openall']}</button></div>
<div class="tree">{"".join(tree)}</div><p class="empty" hidden>{t['none']} <button type="button" id="clear">{t['clear']}</button></p></section>
<section id="how"><h2>{t['how']}</h2><p class="wide">{t['hownote']}</p><dl class="kinds">{defs}</dl><p class="wide">{t['novel']}</p></section>
<section id="join"><h2>{t['join']}</h2><p class="wide">{t['joinnote']}</p><ul class="links"><li><a href="{REPO}/discussions">{t['disc']}</a></li><li><a href="{REPO}/issues/new/choose">{t['issue']}</a></li><li><a href="{REPO}/blob/main/CONTRIBUTING{c}.md">{t['contrib']}</a></li><li><a href="{REPO}/blob/main/guides/README{c}.md">{t['rep']}</a></li></ul></section>"""
        write(DOCS / l / "index.html", page(l, "index.html", "Neckermen Research Lab", f"{t['tag']}. {t['lead']}", body))
        # studies
        for i, s in enumerate(studies):
            fname = dict((a, b) for a, b, _ in FIELDS)[s["field"]][l]
            w, key = WIDGETS.get(s["id"]), s["id"][4:]
            show = ""
            if w == "field":
                show = f'<figure class="play"><div data-widget="field" data-n="96"></div><figcaption>{t["field_cap"]} <span class="hint">{t["field_hint"]}</span></figcaption></figure>'
            else:
                if w:
                    show = f'<div class="play" data-widget="{w}"></div>'
                if key in figs[l]:
                    show += f'<figure class="chart">{charts.paint(figs[l][key], "site")}</figure>'
            lab, extra = LABS.get(s["id"]), ""
            if lab:
                data = ""
                if lab in ("noise", "power"):
                    res = json.loads((s["dir"] / "results.json").read_text(encoding="utf-8"))
                    data = (" data-sweep='" + json.dumps([[r["noise_starts_at"], r["sampled"]["bytes"], r["all_30"]["bytes"]] for r in res["sweep"]], separators=(",", ":")) if lab == "noise"
                            else " data-best='" + json.dumps([res["best"][str(n)] for n in range(1, 257)], separators=(",", ":"))) + "'"
                elif lab == "bytes":
                    data = f' data-order="{2 if s["id"].endswith("3") else 1}"'
                show = f'<div class="play" data-lab="{lab}"{data}></div>' + show
                extra = '<script src="../assets/lab.js" defer></script>'
            secs = "".join(f'<details class="sec" id="{slug(h)}" open><summary><h2>{esc(h)}</h2></summary><div class="prose">{to_html(b, l)}</div></details>' + (show if n == 0 else "") for n, (h, b) in enumerate(s["sections"][l]))
            if (s["dir"] / "verify.py").exists():
                base = f"{REPO}/blob/main/studies/{s['id']}"
                secs += f'<details class="sec" id="check" open><summary><h2>{t["check"]}</h2></summary><div class="prose"><p>{t["checknote"]} <a href="{base}/verify.py">verify.py</a>, <a href="{base}/results.json">{t["saved"]}</a>.</p><pre><code>python studies/{s["id"]}/verify.py</code></pre></div></details>'
            toc = "".join(f'<li><a href="#{slug(h)}">{esc(h)}</a></li>' for h, _ in s["sections"][l])
            near = ""
            for j, lab, cls in ((i - 1, t["prev"], "prev"), (i + 1, t["next"], "next")):
                if 0 <= j < len(studies):
                    near += f'<a class="{cls}" href="{studies[j]["id"]}.html"><span>{lab}</span>{esc(studies[j]["title"][l])}</a>'
            body = f"""<article><header class="top"><p class="crumb"><a href="index.html#archive">{t['home']}</a> / {fname} / {s['id']}</p><h1>{esc(s['title'][l])}</h1><p class="ask">{esc(s['question'][l])}</p><p class="answer">{esc(s['answer'][l])}</p>
<p class="state">{mark(s['evidence'])}<strong>{EVIDENCE[s['evidence']][0][l]}.</strong> {NOVELTY[s['novelty']][l]}. {t['recorded']} {date(s['date'], l)}. <a href="{REPO}/blob/main/studies/{s['id']}/{FILE[l]}">{t['src']}</a></p></header>
<div class="cols"><nav class="toc" aria-label="{t['contents']}"><p>{t['contents']}</p><ol>{toc}</ol></nav><div class="text">{secs}</div></div>
<nav class="near">{near}</nav></article>"""
            write(DOCS / l / f"{s['id']}.html", page(l, f"{s['id']}.html", f"{s['title'][l]} | Neckermen Research Lab", s["question"][l] + " " + s["answer"][l], body, extra=extra))
    write(DOCS / "index.html", f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Neckermen Research Lab</title>
<link rel="icon" href="assets/icon.svg"><link rel="stylesheet" href="assets/site.css"><script>location.replace(((navigator.language||"").toLowerCase().indexOf("pt")===0?"pt":"en")+"/index.html"+location.hash)</script></head>
<body><main class="gate"><h1>Neckermen Research Lab</h1><p><a href="pt/index.html" lang="pt-BR">Português</a></p><p><a href="en/index.html">English</a></p></main></body></html>""")
    write(DOCS / ".nojekyll", "")
    write(ROOT / ".nojekyll", "")
    write(ROOT / "index.html", (DOCS / "index.html").read_text(encoding="utf-8").replace('href="', 'href="docs/').replace('location.replace((', 'location.replace("docs/"+('))
    write(DOCS / "catalogue.json", json.dumps([{k: s[k] for k in ("id", "field", "subfield", "evidence", "novelty", "date", "title", "question", "answer")} for s in studies], ensure_ascii=False, indent=1))
    tones = charts.THEMES
    css = lambda th: "".join(f"--{k}:{v};" for k, v in tones[th].items())
    css_file = (pathlib.Path(__file__).with_name("site.css")).read_text(encoding="utf-8")
    write(DOCS / "assets/site.css", css_file.replace("/*LIGHT*/", css("light")).replace("/*DARK*/", css("dark")))
    for js in ("site.js", "lab.js"):
        write(DOCS / "assets" / js, pathlib.Path(__file__).with_name(js).read_text(encoding="utf-8"))
    icon = LOGO.replace('<svg class="logo"', '<svg xmlns="http://www.w3.org/2000/svg"').replace('class="s"', 'fill="#a3155a"').replace('class="r"', 'fill="#1d4ed8"').replace('class="g"', 'fill="#dbe4f3"')
    write(DOCS / "assets/icon.svg", icon)


def main():
    studies = load()
    figs = {l: charts.figures(l) for l in LANGS}
    for l in LANGS:
        for key, drawing in figs[l].items():
            for th in ("light", "dark"):
                write(ASSETS / "figures" / f"NKR-{key}-{l}-{th}.svg", charts.paint(drawing, th))
    study_readmes(studies, figs)
    home_readmes(studies)
    site(studies, figs)
    print(f"{len(studies)} studies built")


if __name__ == "__main__":
    main()
