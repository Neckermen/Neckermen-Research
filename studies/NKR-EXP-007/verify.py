"""NKR-EXP-007: totals, percentages and speeds quoted for BSL5, from the size of every file in the three proofs."""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from _check import save

data = json.loads((pathlib.Path(__file__).resolve().parents[2] / "compression" / "bsl5_results.json").read_text(encoding="utf-8"))
change = lambda new, old: round(100 * (new / old - 1), 1)
MAIN = "BSL5 padrao"
proofs, smallest, losses, files = {}, 0, [], 0
for name, rows in data["confirmation_sets"].items():
    total = {m: sum(r["encoded"][m] for r in rows) for m in rows[0]["encoded"]}
    kinds = {}
    for r in rows:
        k = kinds.setdefault(r["type"], {"files": 0, "bytes": 0, "XZ 9e": 0, "BSL4": 0, MAIN: 0})
        k["files"] += 1
        k["bytes"] += r["bytes"]
        for m in ("XZ 9e", "BSL4", MAIN):
            k[m] += r["encoded"][m]
        rival = min(v for m, v in r["encoded"].items() if not m.startswith("BSL5"))
        files += 1
        if r["encoded"][MAIN] < rival:
            smallest += 1
        else:
            losses.append({"set": name, "type": r["type"], "bytes": r["encoded"][MAIN], "best_other": rival})
    for k in kinds.values():
        k["change_against_XZ_9e_percent"] = change(k[MAIN], k["XZ 9e"])
    proofs[name] = {"files": len(rows), "bytes": sum(r["bytes"] for r in rows), "encoded": total,
                    "change_percent": {m: change(total[MAIN], v) for m, v in total.items() if not m.startswith("BSL5")},
                    "mean_change_per_file_against_XZ_9e_percent": round(sum(100 * (r["encoded"][MAIN] / r["encoded"]["XZ 9e"] - 1) for r in rows) / len(rows), 1),
                    "self_contained_costs_percent": change(total[MAIN + ", self-contained"], total[MAIN]), "by_type": kinds}

speed = {}
for r in data["speed"]:
    s = speed.setdefault(r["method"], {"bytes": 0, "encoded": 0, "encode_s": 0, "decode_s": 0, "peak_mb": 0})
    for k in ("bytes", "encoded", "encode_s", "decode_s"):
        s[k] += r[k]
    s["peak_mb"] = max(s["peak_mb"], r["encode_peak_mb"], r["decode_peak_mb"])
speed = {m: {"encoded": s["encoded"], "encode_mb_s": round(s["bytes"] / s["encode_s"] / 1e6, 2),
             "decode_mb_s": round(s["bytes"] / s["decode_s"] / 1e6, 2), "peak_mb": round(s["peak_mb"])} for m, s in speed.items()}
cost = {name: {k: change(v, a["encoded_without"]["nothing removed"]) for k, v in a["encoded_without"].items() if k != "nothing removed"}
        for name, a in data["ablation"].items()}
save(__file__, {"proofs": proofs, "files": files, "padrao_is_smallest_in": smallest, "padrao_loses_in": losses,
                "speed": speed, "size_added_without_each_part_percent": cost})
