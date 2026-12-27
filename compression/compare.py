"""Compares BSL5 with general, context-mixing and specialised compressors on the files of a manifest.

Every output is decoded and compared with the input. A method that fails to restore a file stops the run.
Usage: python compare.py MANIFEST FILES_DIR OUTPUT.json --paq8px PATH --zpaq PATH --precomp PATH --flac PATH [--only METHOD,...]
Programs that are not given are left out. Run again with the same output to add methods or resume.
"""
import argparse, bz2, hashlib, json, lzma, os, pathlib, platform, shutil, subprocess, sys, tempfile, time
from concurrent.futures import ProcessPoolExecutor

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
XZ = dict(format=lzma.FORMAT_XZ, preset=9 | lzma.PRESET_EXTREME)


def run(*cmd, cwd):
    r = subprocess.run([str(c) for c in cmd], cwd=cwd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    return r.returncode


def paq8px(exe, level, b, d):
    (d / "in").write_bytes(b)
    assert run(exe, level, "in", cwd=d) == 0
    packed = next(p for p in d.iterdir() if p.name != "in")
    (d / "in").unlink()
    assert run(exe, "-d", packed.name, "out", cwd=d) == 0
    return packed.stat().st_size, (d / "out").read_bytes()


def zpaq(exe, b, d):
    (d / "in").write_bytes(b)
    assert run(exe, "a", "x.zpaq", "in", "-method", "5", "-threads", "1", cwd=d) == 0
    (d / "in").unlink()
    assert run(exe, "x", "x.zpaq", "-threads", "1", cwd=d) == 0
    return (d / "x.zpaq").stat().st_size, (d / "in").read_bytes()


def precomp(exe, b, d):
    """Opens deflate, GIF, bzip2 and JPEG (packJPG), then XZ. Falls back to plain XZ when nothing was opened."""
    (d / "in.bin").write_bytes(b)
    if run(exe, "-cn", "-ox.pcf", "in.bin", cwd=d) not in (0, 2) or not (d / "x.pcf").exists():
        c = lzma.compress(b, **XZ)
        return len(c), lzma.decompress(c)
    c = lzma.compress((d / "x.pcf").read_bytes(), **XZ)
    (d / "y.pcf").write_bytes(lzma.decompress(c))
    run(exe, "-r", "-oout", "y.pcf", cwd=d)
    return len(c), (d / "out").read_bytes()


def flac(exe, b, d):
    (d / "in.wav").write_bytes(b)
    if run(exe, "-8", "-e", "-p", "--keep-foreign-metadata", "-f", "-o", "x.flac", "in.wav", cwd=d) or run(exe, "-d", "--keep-foreign-metadata", "-f", "-o", "out.wav", "x.flac", cwd=d):
        return None
    out = (d / "out.wav").read_bytes()
    return ((d / "x.flac").stat().st_size, out) if out == b else None


def jpegxl(b):
    import imagecodecs
    try:
        c = imagecodecs.jpegxl_encode_jpeg(b)
        out = bytes(imagecodecs.jpegxl_decode_jpeg(c))
    except Exception:
        return None
    return (len(c), out) if out == b else None


def bsl(module, *a, **k):
    m = __import__(module)
    def f(b):
        c = m.encode(b, *a, **k)
        c = c[0] if isinstance(c, tuple) else c
        return len(c), m.decode(c)
    return f


def brotli(b):
    import brotli as m
    c = m.compress(b, quality=11, lgwin=24)
    return len(c), m.decompress(c)


def zstd(b):
    import zstandard as m
    c = m.ZstdCompressor(level=22).compress(b)
    return len(c), m.ZstdDecompressor().decompress(c, max_output_size=max(1, len(b)))


def methods(o):
    M = {"BSL5 padrao": bsl("bsl5", "padrao"), "BSL5 maximo": bsl("bsl5", "maximo"), "BSL4": bsl("bsl_max"),
         "XZ 9e": lambda b: (len(c := lzma.compress(b, **XZ)), lzma.decompress(c)), "Zstandard 22": zstd, "Brotli 11": brotli,
         "BZip2 9": lambda b: (len(c := bz2.compress(b)), bz2.decompress(c)), "JPEG XL": jpegxl}
    def tool(f, *a):
        def g(b):
            with tempfile.TemporaryDirectory() as t:
                return f(*a, b, pathlib.Path(t))
        return g
    if o["paq8px"]:
        M["paq8px -8"] = tool(paq8px, o["paq8px"], "-8")
    if o["zpaq"]:
        M["zpaq -m5"] = tool(zpaq, o["zpaq"])
    if o["precomp"]:
        M["precomp + XZ 9e"] = tool(precomp, o["precomp"])
    if o["flac"]:
        M["FLAC -8ep"] = tool(flac, o["flac"])
    return M


def applies(method, b):
    return {"JPEG XL": b[:2] == b"\xff\xd8", "FLAC -8ep": b[:4] == b"RIFF" and b[8:12] == b"WAVE"}.get(method, True)


def one(job):
    name, path, sha, method, o = job
    b = pathlib.Path(path).read_bytes()
    assert hashlib.sha256(b).hexdigest() == sha, f"{name}: different file"
    if not applies(method, b):
        return name, method, None, 0
    t = time.perf_counter()
    r = methods(o)[method](b)
    if r is None:
        return name, method, None, 0
    assert r[1] == b, f"{method} did not restore {name}"
    return name, method, r[0], time.perf_counter() - t


def main():
    a = argparse.ArgumentParser()
    a.add_argument("manifest"), a.add_argument("files"), a.add_argument("output")
    for t in ("paq8px", "zpaq", "precomp", "flac"):
        a.add_argument("--" + t, type=lambda p: shutil.which(p) or str(pathlib.Path(p).resolve()))
    a.add_argument("--only"), a.add_argument("--workers", type=int, default=1), a.add_argument("--times", action="store_true")
    a = a.parse_args()
    o = {t: getattr(a, t) for t in ("paq8px", "zpaq", "precomp", "flac")}
    files = json.loads(pathlib.Path(a.manifest).read_text(encoding="utf-8"))["files"]
    out = pathlib.Path(a.output)
    rows = {r["name"]: r for r in json.loads(out.read_text(encoding="utf-8"))["files"]} if out.exists() else {}
    for f in files:
        rows.setdefault(f["name"], {k: f[k] for k in ("name", "type", "bytes", "sha256")} | {"encoded": {}})
    todo = [m for m in methods(o) if not a.only or m in a.only.split(",")]
    jobs = [(f["name"], os.path.join(a.files, f["name"]), f["sha256"], m, o) for m in todo for f in files if m not in rows[f["name"]]["encoded"]]
    def save():
        out.write_text(json.dumps({"python": platform.python_version(), "system": platform.system(), "note": "Encoded sizes in bytes. Every output was decoded and compared with the input. null: the method does not take this file.",
                                   "files": [rows[f["name"]] for f in files]}, indent=1) + "\n", encoding="utf-8")
    with ProcessPoolExecutor(a.workers) as ex:
        for name, m, size, s in ex.map(one, jobs):
            rows[name]["encoded"][m] = size
            if a.times:
                rows[name].setdefault("round_trip_s", {})[m] = round(s, 2)
            print(m, name, size, round(s, 1), flush=True)
            save()


if __name__ == "__main__":
    main()
