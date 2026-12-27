"""Builds the blind-test corpus from public packages, by the rule in PROTOCOL.md.

Usage: python build_corpus.py SEED            chooses the files and writes manifest.json
       python build_corpus.py --fetch         downloads again the files listed in manifest.json
SEED is the full hash of the commit that published the protocol. Files go to files/, which is not committed.
"""
import hashlib, io, json, pathlib, sys, tarfile, urllib.request, zipfile

HERE = pathlib.Path(__file__).resolve().parent
FROZEN = "2026-12-26T02:22:00"  # UTC. The BSL5 code was published just before this moment
LOW, HIGH, PACKAGE, QUOTA, LIMIT = 16 << 10, 2 << 20, 20 << 20, 8, 1500
TYPES = {"program": (".so", ".pyd", ".dll", ".exe", ".wasm"), "code": (".py", ".js", ".c", ".h", ".cpp", ".rs", ".ts", ".css"), "text": (".md", ".txt", ".rst", ".html"),
         "data": (".json", ".csv", ".xml", ".yaml", ".tsv", ".svg"), "png": (".png",), "jpeg": (".jpg", ".jpeg"), "sound": (".wav",), "font": (".ttf", ".otf", ".woff", ".woff2")}
sha = lambda b: hashlib.sha256(b).hexdigest()


def get(url, kind="application/json"):
    with urllib.request.urlopen(urllib.request.Request(url, headers={"Accept": kind, "User-Agent": "neckermen-research-corpus"}), timeout=60) as r:
        return r.read()


def members(name, blob):
    if name.endswith((".whl", ".zip")):
        z = zipfile.ZipFile(io.BytesIO(blob))
        return {i.filename: (i.file_size, lambda i=i: z.read(i)) for i in z.infolist() if not i.is_dir()}
    t = tarfile.open(fileobj=io.BytesIO(blob))
    return {m.name: (m.size, lambda m=m: t.extractfile(m).read()) for m in t.getmembers() if m.isfile()}


def known():
    """Inputs of the published BSL5 measurements. They can never enter the corpus."""
    d = json.loads((HERE.parent / "bsl5_results.json").read_text(encoding="utf-8"))
    return {r["sha256"] for rows in d["confirmation_sets"].values() for r in rows if "sha256" in r}


def choose(seed):
    index = json.loads(get("https://pypi.org/simple/", "application/vnd.pypi.simple.v1+json"))
    # Projects with the highest serials changed most recently. The upload time is checked one by one.
    recent = sorted(index["projects"], key=lambda p: -p.get("_last-serial", 0))[:6000]
    names = sorted((p["name"] for p in recent), key=lambda n: sha((seed + n).encode()))
    chosen, count, seen, looked, log = [], dict.fromkeys([*TYPES, "package"], 0), known(), 0, []
    for name in names[:LIMIT]:
        if min(count.values()) >= QUOTA:
            break
        looked += 1
        try:
            page = json.loads(get(f"https://pypi.org/simple/{name}/", "application/vnd.pypi.simple.v1+json"))
            files = [f for f in page["files"] if f.get("upload-time", "") > FROZEN and not f.get("yanked") and f["size"] <= PACKAGE and f["filename"].endswith((".whl", ".tar.gz", ".zip"))]
            files.sort(key=lambda f: (not f["filename"].endswith(".whl"), f["filename"]))
            if not files:
                continue
            f = files[0]
            blob = get(f["url"], "*/*")
            assert sha(blob) == f["hashes"]["sha256"]
            inside = members(f["filename"], blob)
        except Exception as e:
            log.append(f"{name}: {type(e).__name__}")
            continue
        source = {"project": name, "url": f["url"], "package_sha256": f["hashes"]["sha256"], "uploaded": f["upload-time"]}
        options = {t: sorted((m for m, (n, _) in inside.items() if m.lower().endswith(e) and LOW <= n <= HIGH), key=lambda m: sha((seed + name + m).encode())) for t, e in TYPES.items()}
        if LOW <= len(blob) <= HIGH:
            options["package"] = [None]
        for t, ms in options.items():
            if count[t] >= QUOTA:
                continue
            for m in ms:
                b = blob if m is None else inside[m][1]()
                if sha(b) in seen:
                    continue
                seen.add(sha(b))
                count[t] += 1
                chosen.append({"name": f"{t}-{count[t]}", "type": t, "bytes": len(b), "sha256": sha(b), "member": m, **source})
                (HERE / "files").mkdir(exist_ok=True)
                (HERE / "files" / chosen[-1]["name"]).write_bytes(b)
                break
    order = [*TYPES, "package"]
    chosen.sort(key=lambda c: (order.index(c["type"]), c["name"]))
    write({"seed": seed, "index_serial": index["meta"].get("_last-serial"), "projects_examined": looked, "files_by_type": count, "skipped": log, "files": chosen})


def write(d):
    (HERE / "manifest.json").write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8")
    print(d["files_by_type"], d["projects_examined"], "projects,", sum(f["bytes"] for f in d["files"]), "bytes")


def fetch():
    d, cache = json.loads((HERE / "manifest.json").read_text(encoding="utf-8")), {}
    (HERE / "files").mkdir(exist_ok=True)
    for f in d["files"]:
        blob = cache.get(f["url"]) or cache.setdefault(f["url"], get(f["url"], "*/*"))
        assert sha(blob) == f["package_sha256"], f["url"]
        b = blob if f["member"] is None else members(f["url"], blob)[f["member"]][1]()
        assert sha(b) == f["sha256"], f["name"]
        (HERE / "files" / f["name"]).write_bytes(b)
    print(len(d["files"]), "files restored and checked")


if __name__ == "__main__":
    fetch() if sys.argv[1] == "--fetch" else choose(sys.argv[1])
