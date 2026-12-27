"""Splits the blind test between machines and joins the results.

Usage: python shard.py split N OUT_DIR        writes N smaller manifests, balanced by size
       python shard.py one NAME OUT.json      writes a manifest with a single file
       python shard.py join RESULT.json ...   joins results, and compares them with ../comparison_results.json when it exists
"""
import json, pathlib, sys

HERE = pathlib.Path(__file__).resolve().parent
manifest = json.loads((HERE / "manifest.json").read_text(encoding="utf-8"))

if sys.argv[1] == "split":
    n, out = int(sys.argv[2]), pathlib.Path(sys.argv[3])
    parts = [[] for _ in range(n)]
    for f in sorted(manifest["files"], key=lambda f: -f["bytes"]):
        min(parts, key=lambda p: sum(x["bytes"] + 20000 for x in p)).append(f)
    out.mkdir(parents=True, exist_ok=True)
    for i, p in enumerate(parts):
        (out / f"{i}.json").write_text(json.dumps({"files": p}), encoding="utf-8")
elif sys.argv[1] == "one":
    pathlib.Path(sys.argv[3]).write_text(json.dumps({"files": [f for f in manifest["files"] if f["name"] == sys.argv[2]]}), encoding="utf-8")
else:
    rows = {}
    for path in sys.argv[2:]:
        for r in json.loads(pathlib.Path(path).read_text(encoding="utf-8"))["files"]:
            rows.setdefault(r["name"], {**r, "encoded": {}})["encoded"].update({m: v for m, v in r["encoded"].items() if v is not None})
    files = [rows[f["name"]] for f in manifest["files"]]
    pathlib.Path("blind.json").write_text(json.dumps({"files": files}, indent=1) + "\n", encoding="utf-8")
    for m in files[0]["encoded"]:
        if all(m in f["encoded"] for f in files):
            print(f"{m:18}{sum(f['encoded'][m] for f in files):>12,}")
    saved = HERE.parent / "comparison_results.json"
    if saved.exists():
        old = {r["name"]: r["encoded"] for r in json.loads(saved.read_text(encoding="utf-8"))["sets"]["blind"]}
        wrong = [f"{f['name']} {m}: {v}, saved {old[f['name']].get(m)}" for f in files for m, v in f["encoded"].items() if old[f["name"]].get(m) != v]
        print(f"{len(wrong)} sizes differ from the published ones", *wrong, sep="\n")
        sys.exit(bool(wrong))
