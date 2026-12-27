"""Builds the README index, study headers, figures and the site in docs/. Usage: python tools/build.py

Needs: python -m pip install --require-hashes -r tools/requirements.txt
A new study needs only its folder in studies/. Nothing here has to change unless it opens a new field.
"""
import base64, hashlib, html, json, pathlib, re
import markdown
import charts, formulas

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
    ("phys", {"en": "Computational physics", "pt": "Física computacional"}, [
        ("sim", {"en": "Simulation", "pt": "Simulação"})]),
    ("info", {"en": "Information theory", "pt": "Teoria da informação"}, [
        ("bounds", {"en": "What cannot be done", "pt": "O que não dá para fazer"}),
        ("cost", {"en": "The cost of a guess", "pt": "O custo de um palpite"})]),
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
    "en": dict(lang="en", visit="Open the interactive site", menu="Main menu", near="Other studies", other="Português", tag="Independent research in mathematics and computing", lead="Each record says what was proved, what was measured, and where it stops holding.",
        browse="Browse the archive", search="Search the archive", all="All", record="record", records="records", read="Read the full study", none="No record matches. Clear the search or choose another kind of evidence.",
        clear="Clear filters", how="How to read a record", hownote="Every record states how its result is supported. The code in the name repeats it: HYP for a hypothesis, PRP for a proposition, CEX for a counterexample, EXP for an experiment and NTE for a note. Where there is a formula, open “Understand this formula” to see what each part means in that study.",
        novel="A separate line says what is new. Most of what is here is known mathematics, explained and checked again. When we looked for an earlier source and did not find one, the record says so and still claims no priority.",
        join="Take part", joinnote="A failed replication is as useful as a successful one.", disc="Ask or discuss", issue="Report an error", contrib="Propose a study", rep="Repeat a compression test", home="Archive", theme="Theme", skip="Skip to content",
        onpage="On this page", contents="In this study", recorded="Recorded on", src="Source on GitHub", check="Run the check", checknote="This program recomputes the numbers quoted here.", saved="saved results", prev="Previous", next="Next", cite="How to cite", foot="Maintained by Neckermen.",
        field_cap="Start from a few numbers. Add and multiply them as often as you like.", seed="starting number", yes="can be reached", no="impossible", tryit="Learn by trying", field_hint="Press any square to add or remove a starting number.", why="Why multiplying does not help", status="Evidence"),
    "pt": dict(lang="pt-BR", visit="Abrir o site interativo", menu="Menu principal", near="Outros estudos", other="English", tag="Pesquisa independente em matemática e computação", lead="Cada registro diz o que foi provado, o que foi medido e onde o resultado deixa de valer.",
        browse="Explore o acervo", search="Buscar no acervo", all="Todos", record="registro", records="registros", read="Ler o estudo completo", none="Nenhum registro corresponde. Limpe a busca ou escolha outro tipo de evidência.",
        clear="Limpar filtros", how="Como ler um registro", hownote="Todo registro informa como seu resultado se sustenta. O código no nome repete a informação: HYP para hipótese, PRP para proposição, CEX para contraexemplo, EXP para experimento e NTE para nota. Onde houver uma fórmula, abra “Entender esta fórmula” para ver o que cada parte significa naquele estudo.",
        novel="Uma linha separada diz o que há de novo. A maior parte do que está aqui é matemática conhecida, explicada e conferida de novo. Quando procuramos uma fonte anterior e não achamos, o registro diz isso e ainda assim não reivindica prioridade.",
        join="Participe", joinnote="Uma reprodução que falha é tão útil quanto uma que dá certo.", disc="Perguntar ou discutir", issue="Apontar um erro", contrib="Propor um estudo", rep="Repetir um teste de compressão", home="Acervo", theme="Tema", skip="Ir para o conteúdo",
        onpage="Nesta página", contents="Neste estudo", recorded="Registrado em", src="Fonte no GitHub", check="Rodar a verificação", checknote="Este programa recalcula os números citados aqui.", saved="resultados salvos", prev="Anterior", next="Próximo", cite="Como citar", foot="Mantido por Neckermen.",
        field_cap="Comece com alguns números. Some e multiplique quantas vezes quiser.", seed="número inicial", yes="dá para alcançar", no="impossível", tryit="Aprenda mexendo", field_hint="Toque em qualquer quadrado para incluir ou retirar um número inicial.", why="Por que multiplicar não ajuda", status="Evidência"),
}
WIDGETS = {"NKR-HYP-001": "dial", "NKR-PRP-002": "field", "NKR-PRP-004": "chain", "NKR-PRP-005": "euclid", "NKR-PRP-006": "machines", "NKR-CEX-001": "bound", "NKR-PRP-007": "spring", "NKR-PRP-009": "coin", "NKR-EXP-007": "guess"}
# Pages written in guides/ and shown on the site: file, address, menu label.
PAGES = [("METHOD", "method", {"en": "Method", "pt": "Método"}), ("LEARN", "learn", {"en": "Learn", "pt": "Aprender"}),
         ("PROGRESS", "progress", {"en": "Progress", "pt": "Andamento"}), ("REPRODUCTIONS", "reproductions", {"en": "Reproductions", "pt": "Reproduções"})]
MENU = ("method", "learn", "progress")
esc = html.escape
THEME_JS = 'try{var t=localStorage.getItem("theme");if(t==="dark"||t==="light")document.documentElement.dataset.theme=t}catch(e){}'
GATE_JS = 'location.replace(BASE((navigator.language||"").toLowerCase().indexOf("pt")===0?"pt":"en")+"/index.html"+location.hash)'


def policy(inline):
    """Content policy: only files of this site and this exact inline script may run. Nothing can be sent out."""
    digest = base64.b64encode(hashlib.sha256(inline.encode()).digest()).decode()
    return (f'<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; script-src \'self\' \'sha256-{digest}\'; style-src \'self\'; '
            f'img-src \'self\'; font-src \'self\'; base-uri \'none\'; form-action \'none\'">\n<meta name="referrer" content="strict-origin-when-cross-origin">')


def board(l, n, seeds):
    """The number board as static HTML, so the page does not jump when the script starts."""
    ok = charts.reach(set(seeds), n)
    last = max(k for k in range(1, n + 1) if not ok[k])
    cells = "".join(f'<button type="button" class="{"s" if k in seeds else "r" if ok[k] else ""}">{k}</button>' for k in range(1, n + 1))
    text = {"en": f"The last gap is {last}. Everything after it can be reached.", "pt": f"A última lacuna é {last}. Depois dela, tudo pode ser alcançado."}[l]
    return f'<div data-widget="field" data-n="{n}" data-seeds="{" ".join(map(str, seeds))}"><div class="cells">{cells}</div><p class="sum" aria-live="polite">{text}</p></div>'


def legend(t):
    return f'<span class="key"><span><i class="s"></i>{t["seed"]}</span><span><i class="r"></i>{t["yes"]}</span><span><i></i>{t["no"]}</span></span>'


def write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content.rstrip() + "\n", encoding="utf-8")


def load():
    out = []
    for d in STUDIES.glob("NKR-*"):
        s = json.loads((d / "study.json").read_text(encoding="utf-8"))
        s["dir"], s["formulas"] = d, formulas.load(d)
        for l in LANGS:
            body = re.sub(r"<!-- (head|foot) -->.*?<!-- /\1 -->\s*", "", (d / FILE[l]).read_text(encoding="utf-8"), flags=re.S).strip()
            body = formulas.MARK.sub(lambda m: f"<!-- formula: {m.group(1)} -->", body)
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
            write(s["dir"] / FILE[l], "\n".join(head) + "<!-- /head -->\n\n" + formulas.MARK.sub(lambda m: formulas.for_github(s["formulas"][m.group(1)], l), s["body"][l]) + foot)


def home_readmes(studies):
    for l in LANGS:
        t, o = T[l], "pt" if l == "en" else "en"
        p = [picture("assets/", "banner", l, "Neckermen Research Lab. " + t["tag"]), f"\n[{t['other']}]({FILE[o]})\n", f"{t['tag']}. {t['lead']}\n"]
        if SITE_LIVE:
            p.append(f"**[{t['visit']}]({SITE}/{l}/index.html)**\n")
        c = "" if l == "en" else ".pt-BR"
        p.append(" · ".join(f"[{n[l]}](guides/{f}{c}.md)" for f, _, n in PAGES) + "\n")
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


def to_html(md, l, ident="", forms=None):
    def link(m):
        text, url = m.group(1), m.group(2)
        k = re.match(r"\.\./(NKR-[A-Z]+-\d+)/README", url)
        if k:
            return f"[{text}]({k.group(1)}.html)"
        g = {f"../../guides/{f}{'' if l == 'en' else '.pt-BR'}.md": a for f, a, _ in PAGES}
        if url in g:
            return f"[{text}]({g[url]}.html)"
        if url.startswith("../../"):
            return f"[{text}]({REPO}/blob/main/{url[6:]})"
        if re.fullmatch(r"[\w.-]+\.(json|py)", url):
            return f"[{text}]({REPO}/blob/main/studies/{ident}/{url})"
        return m.group(0)
    h = markdown.markdown(re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", link, md), extensions=["tables", "sane_lists"])
    h = re.sub(r' style="text-align: (\w+);"', r' class="\1"', h)
    h = formulas.MARK.sub(lambda m: formulas.for_site(forms[m.group(1)], l) if forms else "", h)
    return h.replace("<table>", '<div class="table"><table>').replace("</table>", "</table></div>")


def guide_html(md, l):
    """Links from guides/ point to the site when the target has a page there, otherwise to GitHub."""
    pages = {f"{f}{'' if l == 'en' else '.pt-BR'}.md": f"{a}.html" for f, a, _ in PAGES}
    def link(m):
        text, url = m.group(1), m.group(2)
        path, _, frag = url.partition("#")
        k = re.match(r"\.\./studies/(NKR-[A-Z]+-\d+)/README", path)
        if k:
            return f"[{text}]({k.group(1)}.html)"
        if path in pages:
            return f"[{text}]({pages[path]}{'#' + frag if frag else ''})"
        if path.startswith("../"):
            return f"[{text}]({REPO}/blob/main/{url[3:]})"
        return f"[{text}]({REPO}/blob/main/guides/{url})" if path and "://" not in path else m.group(0)
    md = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", link, md)
    h = markdown.markdown(md, extensions=["tables", "sane_lists", "fenced_code"])
    h = re.sub(r' style="text-align: (\w+);"', r' class="\1"', h)
    h = re.sub(r"<!-- widget: (\w+) -->", r'<div class="play" data-widget="\1"></div>', h)
    return h.replace("<table>", '<div class="table"><table>').replace("</table>", "</table></div>")


def reproductions():
    """Writes the generated table of guides/REPRODUCTIONS from studies/reproductions.json."""
    d = json.loads((STUDIES / "reproductions.json").read_text(encoding="utf-8"))
    word = {"en": {"same": "same", "alternative": "same as the other saved version", "differs": "different", "failed": "failed"},
            "pt": {"same": "igual", "alternative": "igual à outra versão salva", "differs": "diferente", "failed": "falhou"}}
    head = {"en": ["Environment", "Python", "NumPy", "zlib", "Programs", "Same numbers", "Divergent"], "pt": ["Ambiente", "Python", "NumPy", "zlib", "Programas", "Números iguais", "Divergentes"]}
    for l in LANGS:
        rows = ["| " + " | ".join(head[l]) + " |", "|:--|:--|:--|:--|--:|--:|:--|"]
        for r in d["runs"]:
            odd = [f"{k[4:]}: {word[l][v]}" for k, v in r["studies"].items() if v != "same"]
            rows.append(f"| {r['where'][l]} | {r['python']} | {r['numpy']} | {r['zlib']} | {len(r['studies'])} | {sum(v == 'same' for v in r['studies'].values())} | {', '.join(odd) or '0'} |")
        path = ROOT / "guides" / f"REPRODUCTIONS{'' if l == 'en' else '.pt-BR'}.md"
        write(path, re.sub(r"<!-- table -->.*?<!-- /table -->", lambda m: "<!-- table -->\n" + "\n".join(rows) + "\n<!-- /table -->", path.read_text(encoding="utf-8"), flags=re.S))


def guide_pages():
    for l in LANGS:
        for f, address, _ in PAGES:
            md = (ROOT / "guides" / f"{f}{'' if l == 'en' else '.pt-BR'}.md").read_text(encoding="utf-8")
            md = re.sub(r"<!-- github -->.*?<!-- /github -->", "", md, flags=re.S)  # makes sense only on GitHub
            title = re.search(r"^# (.+)$", md, re.M).group(1)
            intro, *_ = md[md.index("\n", md.index("# " + title)):].split("\n## ")
            secs = re.findall(r"^## (.+?)\n(.*?)(?=^## |\Z)", md, re.S | re.M)
            toc = "".join(f'<li><a href="#{slug(h)}">{esc(h)}</a></li>' for h, _ in secs)
            text = "".join(f'<details class="sec" id="{slug(h)}" open><summary><h2>{esc(h)}</h2></summary><div class="prose">{guide_html(b, l)}</div></details>' for h, b in secs)
            body = f"""<article{" class=\"course\"" if address == "learn" else ""}><header class="top"><p class="crumb"><a href="index.html">Neckermen Research Lab</a> / {esc(title)}</p><h1>{esc(title)}</h1><div class="lead">{guide_html(intro.strip(), l)}</div></header>
<div class="cols"><nav class="toc" aria-label="{T[l]['onpage']}"><p>{T[l]['onpage']}</p><ol>{toc}</ol></nav><div class="text">{text}</div></div></article>"""
            write(DOCS / l / f"{address}.html", page(l, f"{address}.html", f"{title} | Neckermen Research Lab", re.sub(r"[*\[\]]|\(.*?\)", "", intro.strip().split("\n\n")[0]), body))


current = lambda a, name: ' aria-current="page"' if name == a + ".html" else ""


def page(l, name, title, desc, body, depth=1):
    t, o = T[l], "pt" if l == "en" else "en"
    up = "../" * depth
    return f"""<!doctype html>
<html lang="{t['lang']}">
<head>
<meta charset="utf-8">{policy(THEME_JS)}<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title><meta name="description" content="{esc(desc)}">
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:image" content="{SITE}/assets/share-{l}.png"><meta name="twitter:card" content="summary_large_image">
<link rel="alternate" hreflang="{T[o]['lang']}" href="{SITE}/{o}/{name}"><link rel="canonical" href="{SITE}/{l}/{name}">
<link rel="icon" href="{up}assets/icon.svg" type="image/svg+xml"><link rel="stylesheet" href="{up}assets/site.css">
<script>{THEME_JS}</script>
<script src="{up}assets/site.js" defer></script>
</head>
<body>
<a class="skip" href="#main">{t['skip']}</a>
<header class="bar"><a class="brand" href="index.html">{LOGO}<span>Neckermen Research Lab</span></a>
<nav aria-label="{t['menu']}"><a href="index.html#archive">{t['home']}</a>{"".join(f'<a href="{a}.html"{current(a, name)}>{n[l]}</a>' for _, a, n in PAGES if a in MENU)}<a href="{REPO}">GitHub</a></nav>
<div class="tools"><a href="../{o}/{name}" lang="{T[o]['lang']}" hreflang="{T[o]['lang']}">{t['other']}</a><button type="button" id="theme">{t['theme']}</button></div></header>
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
                    parts = "".join(f'<details class="part"><summary>{esc(h)}</summary><div class="prose">{to_html(b, l, s["id"])}</div></details>' for h, b in s["sections"][l])
                    find = esc(" ".join([s["id"], s["title"][l], s["question"][l], s["answer"][l], name[l], sname[l], ev]).lower())
                    rows.append(f'<details class="study" data-evidence="{s["evidence"]}" data-find="{find}"><summary>{mark(s["evidence"])}<span class="q">{esc(s["question"][l])}</span><span class="ev">{ev}</span></summary>'
                                f'<div class="open"><p class="answer">{esc(s["answer"][l])}</p><a class="go" href="{s["id"]}.html">{t["read"]}</a><span class="id">{s["id"]}</span><div class="parts">{parts}</div></div></details>')
                inner.append(f'<details class="sub" open><summary>{sname[l]}</summary>{"".join(rows)}</details>')
            k = len(mine)
            tree.append(f'<details class="field"><summary><h3>{name[l]}</h3><span class="row-marks" aria-hidden="true">{"".join(mark(s["evidence"]) for s in mine)}</span><span class="n">{k} {t["record"] if k == 1 else t["records"]}</span></summary><div class="subs">{"".join(inner)}</div></details>')
        used = [e for e in EVIDENCE if any(s["evidence"] == e for s in studies)]
        chips = f'<button type="button" class="chip" data-kind="" aria-pressed="true">{t["all"]}</button>' + "".join(f'<button type="button" class="chip" data-kind="{e}" aria-pressed="false">{mark(e)}{EVIDENCE[e][0][l]}</button>' for e in used)
        defs = "".join(f"<div><dt>{mark(e)}{EVIDENCE[e][0][l]}</dt><dd>{EVIDENCE[e][1][l]}</dd></div>" for e in EVIDENCE)
        body = f"""<section class="hero"><div class="say"><h1>{t['tag']}</h1><p>{t['lead']}</p><div class="doors"><a class="button" href="learn.html">{t['tryit']}</a><a class="button line" href="#archive">{t['browse']}</a></div></div>
<figure class="play">{board(l, 96, (11, 15, 24))}<figcaption>{t['field_cap']}{legend(t)} <span class="hint">{t['field_hint']}</span> <a href="NKR-PRP-002.html">{t['why']}</a></figcaption></figure></section>
<section id="archive"><h2>{t['browse']}</h2><div class="filters"><label class="find"><span>{t['search']}</span><input type="search" id="q" autocomplete="off"></label><div class="chips" role="group" aria-label="{t['status']}">{chips}</div></div>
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
                show = f'<figure class="play">{board(l, 96, (6, 10, 15))}<figcaption>{t["field_cap"]}{legend(t)} <span class="hint">{t["field_hint"]}</span></figcaption></figure>'
            else:
                if w:
                    show = f'<div class="play" data-widget="{w}"></div>'
                if key in figs[l]:
                    show += f'<figure class="chart">{charts.paint(figs[l][key], "site")}</figure>'
            secs = "".join(f'<details class="sec" id="{slug(h)}" open><summary><h2>{esc(h)}</h2></summary><div class="prose">{to_html(b, l, s["id"], s["formulas"])}</div></details>' + (show if n == 0 else "") for n, (h, b) in enumerate(s["sections"][l]))
            if (s["dir"] / "verify.py").exists():
                base = f"{REPO}/blob/main/studies/{s['id']}"
                secs += f'<details class="sec" id="check" open><summary><h2>{t["check"]}</h2></summary><div class="prose"><p>{t["checknote"]} <a href="{base}/verify.py">verify.py</a>, <a href="{base}/results.json">{t["saved"]}</a>.</p><pre><code>python studies/{s["id"]}/verify.py</code></pre></div></details>'
            toc = "".join(f'<li><a href="#{slug(h)}">{esc(h)}</a></li>' for h, _ in s["sections"][l])
            near = ""
            for j, lab, cls in ((i - 1, t["prev"], "prev"), (i + 1, t["next"], "next")):
                if 0 <= j < len(studies):
                    near += f'<a class="{cls}" href="{studies[j]["id"]}.html"><span>{lab}</span>{esc(studies[j]["title"][l])}</a>'
            body = f"""<article><header class="top {s['evidence']}">{mark(s['evidence'])}<p class="crumb"><a href="index.html#archive">{t['home']}</a> / {fname} / {s['id']}</p><h1>{esc(s['title'][l])}</h1><p class="ask">{esc(s['question'][l])}</p><p class="answer">{esc(s['answer'][l])}</p>
<p class="state">{mark(s['evidence'])}<strong>{EVIDENCE[s['evidence']][0][l]}.</strong> {NOVELTY[s['novelty']][l]}. {t['recorded']} {date(s['date'], l)}. <a href="{REPO}/blob/main/studies/{s['id']}/{FILE[l]}">{t['src']}</a></p></header>
<div class="cols"><nav class="toc" aria-label="{t['contents']}"><p>{t['contents']}</p><ol>{toc}</ol></nav><div class="text">{secs}</div></div>
<nav class="near" aria-label="{t['near']}">{near}</nav></article>"""
            write(DOCS / l / f"{s['id']}.html", page(l, f"{s['id']}.html", f"{s['title'][l]} | Neckermen Research Lab", s["question"][l] + " " + s["answer"][l], body))
    for where, up in ((DOCS, ""), (ROOT, "docs/")):
        js = GATE_JS.replace("BASE", f'"{up}"+')
        write(where / "index.html", f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">{policy(js)}<meta name="viewport" content="width=device-width,initial-scale=1"><title>Neckermen Research Lab</title>
<link rel="icon" href="{up}assets/icon.svg"><link rel="stylesheet" href="{up}assets/site.css"><script>{js}</script></head>
<body><main class="gate"><h1>Neckermen Research Lab</h1><p><a href="{up}pt/index.html" lang="pt-BR">Português</a></p><p><a href="{up}en/index.html">English</a></p></main></body></html>""")
    write(DOCS / ".nojekyll", "")
    write(ROOT / ".nojekyll", "")
    write(DOCS / "catalogue.json", json.dumps([{k: s[k] for k in ("id", "field", "subfield", "evidence", "novelty", "date", "title", "question", "answer")} for s in studies], ensure_ascii=False, indent=1))
    tones = charts.THEMES
    css = lambda th: "".join(f"--{k}:{v};" for k, v in tones[th].items())
    css_file = (pathlib.Path(__file__).with_name("site.css")).read_text(encoding="utf-8")
    write(DOCS / "assets/site.css", css_file.replace("/*LIGHT*/", css("light")).replace("/*DARK*/", css("dark")))
    write(DOCS / "assets/site.js", pathlib.Path(__file__).with_name("site.js").read_text(encoding="utf-8"))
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
    reproductions()
    guide_pages()
    site(studies, figs)
    print(f"{len(studies)} studies built")


if __name__ == "__main__":
    main()
