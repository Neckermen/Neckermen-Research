"""An extra rival, added after the blind test was opened: precomp undoes deflate and paq8px compresses what comes out.

paq8px reopens only streams that zlib itself can rebuild. precomp reopens many more. JPEG stays with paq8px, which has its own model.
Usage: python compare_opened.py MANIFEST FILES_DIR OUTPUT.json --paq8px PATH --precomp PATH [--workers N]
Files in which precomp opens nothing are saved as null: for them this rival is paq8px alone.
"""
import argparse, hashlib, json, pathlib, tempfile
from concurrent.futures import ProcessPoolExecutor

from compare import paq8px, run


def one(job):
    name, path, sha, tools = job
    b = pathlib.Path(path).read_bytes()
    assert hashlib.sha256(b).hexdigest() == sha, name
    with tempfile.TemporaryDirectory() as t, tempfile.TemporaryDirectory() as u:
        t = pathlib.Path(t)
        (t / "in.bin").write_bytes(b)
        if run(tools["precomp"], "-cn", "-t-j", "-ox.pcf", "in.bin", cwd=t) != 0 or not (t / "x.pcf").exists():
            return name, None, 0
        opened = (t / "x.pcf").read_bytes()
        size, back = paq8px(tools["paq8px"], "-8", opened, pathlib.Path(u))
        assert back == opened, name
        (t / "y.pcf").write_bytes(back)
        run(tools["precomp"], "-r", "-oout", "y.pcf", cwd=t)
        assert (t / "out").read_bytes() == b, name
        return name, size, len(opened)


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("manifest"), a.add_argument("files"), a.add_argument("output")
    a.add_argument("--paq8px", required=True), a.add_argument("--precomp", required=True), a.add_argument("--workers", type=int, default=1)
    a = a.parse_args()
    files = json.loads(pathlib.Path(a.manifest).read_text(encoding="utf-8"))["files"]
    out = {}
    with ProcessPoolExecutor(a.workers) as ex:
        for name, size, opened in ex.map(one, [(f["name"], str(pathlib.Path(a.files) / f["name"]), f["sha256"], {"paq8px": a.paq8px, "precomp": a.precomp}) for f in files]):
            out[name] = size
            print("precomp + paq8px -8", name, size, opened, flush=True)
    pathlib.Path(a.output).write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
