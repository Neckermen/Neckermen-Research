"""Checks before publishing: every study is complete in both languages, local links resolve, generated files are current."""
import json, pathlib, re, subprocess, sys
import formulas
from urllib.parse import unquote

ROOT = pathlib.Path(__file__).resolve().parents[1]
errors = []
count = lambda t: [len(re.findall(p, t, re.M)) for p in (r"^## ", r"^\|", r"∎", r"\]\(", r"^- ")]
for d in sorted((ROOT / "studies").glob("NKR-*")):
    en, pt = (d / "README.md").read_text(encoding="utf-8"), (d / "README.pt-BR.md").read_text(encoding="utf-8")
    if count(en) != count(pt):
        errors.append(f"{d.name}: languages differ in structure {count(en)} {count(pt)}")
    if json.loads((d / "study.json").read_text(encoding="utf-8"))["id"] != d.name:
        errors.append(f"{d.name}: id")
for en in sorted([*(ROOT / "guides").glob("*.md"), *(ROOT / "compression").glob("BSL5*.md"), *(ROOT / "compression/corpus").glob("*.md")]):
    if not en.name.endswith(".pt-BR.md"):
        pt = en.with_name(en.name[:-3] + ".pt-BR.md")
        if not pt.exists():
            errors.append(f"{en.name}: no Portuguese version")
        elif count(en.read_text(encoding="utf-8")) != count(pt.read_text(encoding="utf-8")):
            errors.append(f"{en.name}: languages differ in structure")
explained = 0
for d in sorted((ROOT / "studies").glob("NKR-*")):
    errors += formulas.problems(d, lambda l: (d / ("README.md" if l == "en" else "README.pt-BR.md")).read_text(encoding="utf-8"))
    explained += len(formulas.load(d))
print(f"{explained} formulas explained part by part")
seen = 0
for f in [p for p in ROOT.rglob("*") if p.suffix in (".md", ".html") and ".git" not in p.parts and ".venv" not in p.parts]:
    t = f.read_text(encoding="utf-8")
    slug = lambda s: re.sub(r"[^\w\- ]", "", re.sub(r"\[([^]]*)\]\([^)]*\)", r"\1", s).lower()).strip().replace(" ", "-")
    for link in re.findall(r"\]\(([^)\s]+)\)", t) + re.findall(r'(?:href|src|srcset)="([^"]+)"', t):
        if re.match(r"(https?:|mailto:|data:)", link):
            continue
        seen += 1
        path, _, frag = link.partition("#")
        target = (f.parent / unquote(path)).resolve() if path else f
        if target.is_dir() and f.suffix == ".html":
            target = target / "index.html"
        if not target.exists():
            errors.append(f"{f.relative_to(ROOT)}: missing {link}")
        elif frag and target.suffix in (".md", ".html"):
            body = target.read_text(encoding="utf-8")
            ids = re.findall(r'id="([^"]+)"', body) + [slug(h) for h in re.findall(r"^#+ (.+)$", body, re.M)]
            if frag not in ids:
                errors.append(f"{f.relative_to(ROOT)}: no anchor {link}")
if "--built" in sys.argv:
    subprocess.run([sys.executable, str(ROOT / "tools/build.py")], check=True)
    if subprocess.run(["git", "diff", "--quiet"], cwd=ROOT).returncode:
        errors.append("generated files are out of date: commit the output of tools/build.py")
print(f"{seen} local links checked, {len(errors)} problems")
print("\n".join(errors))
sys.exit(bool(errors))
