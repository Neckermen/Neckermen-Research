"""NKR-EXP-008: totals and percentages of the comparison between BSL5 and its rivals, from the size of every file."""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from _check import save

root = pathlib.Path(__file__).resolve().parents[2] / "compression"
data = json.loads((root / "comparison_results.json").read_text(encoding="utf-8"))
manifest = json.loads((root / "corpus" / "manifest.json").read_text(encoding="utf-8"))
MAIN = "BSL5 padrao"
change = lambda new, old: round(100 * (new / old - 1), 1)
total = lambda rows, m: sum(r["encoded"][m] for r in rows)
assert [(r["name"], r["sha256"]) for r in data["sets"]["blind"]] == [(f["name"], f["sha256"]) for f in manifest["files"]]

out = {}
for name, rows in data["sets"].items():
    common = [m for m in rows[0]["encoded"] if all(m in r["encoded"] for r in rows)]
    s = {"files": len(rows), "bytes": sum(r["bytes"] for r in rows), "encoded": {m: total(rows, m) for m in common}}
    s["BSL5_padrao_against_percent"] = {m: change(s["encoded"][MAIN], v) for m, v in s["encoded"].items() if not m.startswith("BSL5")}
    kinds = list(dict.fromkeys(r["type"] for r in rows))
    if len(kinds) > 1:
        s["by_type"] = {}
        for k in kinds:
            mine = [r for r in rows if r["type"] == k]
            s["by_type"][k] = {"files": len(mine), "bytes": sum(r["bytes"] for r in mine)} | {m: total(mine, m) for m in mine[0]["encoded"] if all(m in r["encoded"] for r in mine)}
    others = [m for m in common if not m.startswith("BSL")]
    s["smallest_file_count"] = {m: sum(r["encoded"][m] == min(r["encoded"][x] for x in [MAIN, *others]) for r in rows) for m in [MAIN, *others]}
    out[name] = s
pub = data["published_by_the_authors"]
against = {c: {m: change(out[c]["encoded"][MAIN], v) for m, v in pub[c].items()} for c in ("canterbury", "silesia")}
assert out["canterbury"]["encoded"]["paq8px -8"] == pub["canterbury"]["paq8px v218 -8"]
times = {m: round(sum(r["round_trip_s"][m] for r in data["sets"]["canterbury"]), 1) for m in data["sets"]["canterbury"][0]["round_trip_s"]}

# Where does each side win? The best PAQ result for a file is the smaller of paq8px alone and paq8px after precomp.
blind = data["sets"]["blind"]
best = lambda r: min(r["encoded"]["paq8px -8"], r["encoded"].get("precomp + paq8px -8", 1 << 60))
def duel(rows, rival):
    a, b = total(rows, MAIN), sum(rival(r) for r in rows)
    return {"files": len(rows), "BSL5 padrao": a, "rival": b, "change_percent": change(a, b), "BSL5_smaller_in": sum(r["encoded"][MAIN] < rival(r) for r in rows)}
kinds = list(dict.fromkeys(r["type"] for r in blind))
alone = lambda r: r["encoded"]["paq8px -8"]
opened = [r for r in blind if "precomp + paq8px -8" in r["encoded"]]
missing = [r["name"] for r in blind if r["type"] in ("png", "package") and r not in opened]
measured = [r for r in blind if r["name"] not in missing]
duels = {"paq8px, all": duel(blind, alone), "paq8px, by type": {k: duel([r for r in blind if r["type"] == k], alone) for k in kinds},
         "paq8px, without PNG": duel([r for r in blind if r["type"] != "png"], alone),
         "paq8px, JPEG": {k: duel([r for r in blind if r.get("kind") == k], alone) for k in ("baseline", "progressive")},
         "best PAQ, not measured for": missing, "best PAQ, the other files": duel(measured, best),
         "best PAQ, by type": {k: duel([r for r in measured if r["type"] == k], best) for k in kinds},
         "JPEG XL": duel([r for r in blind if r["type"] == "jpeg"], lambda r: r["encoded"]["JPEG XL"]), "FLAC": duel([r for r in blind if r["type"] == "sound"], lambda r: r["encoded"]["FLAC -8ep"]),
         "precomp + XZ, PNG": duel([r for r in blind if r["type"] == "png"], lambda r: r["encoded"]["precomp + XZ 9e"]),
         "precomp + XZ, JPEG": duel([r for r in blind if r["type"] == "jpeg"], lambda r: r["encoded"]["precomp + XZ 9e"])}
save(__file__, {"sets": out, "BSL5_padrao_against_published_percent": against, "duels": duels, "canterbury_round_trip_s": times})
