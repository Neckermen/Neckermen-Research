"""Runs every verify.py in a clean copy and compares its numbers with the saved ones. Nothing in the archive is changed.

Usage: python tools/reproduce.py [--record "English label" "Rótulo em português"]
Exit code 1 if a program fails or a number differs without a saved variant.
"""
import json, pathlib, platform, shutil, subprocess, sys, tempfile, zlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
ENVIRONMENT = ("python", "numpy", "zlib", "libzstd")  # what describes the machine, not the result


def numbers(path):
    d = json.loads(path.read_text(encoding="utf-8"))
    return {k: v for k, v in d.items() if k not in ENVIRONMENT}


def main():
    import numpy
    out = {}
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t)
        for part in ("studies", "compression"):
            shutil.copytree(ROOT / part, t / part, ignore=shutil.ignore_patterns("__pycache__", "files", ".venv"))
        for script in sorted((t / "studies").glob("*/verify.py")):
            name, saved = script.parent.name, ROOT / "studies" / script.parent.name
            r = subprocess.run([sys.executable, "-X", "utf8", str(script)], cwd=t, capture_output=True, text=True, encoding="utf-8")
            if r.returncode:
                out[name] = "failed"
                print(r.stderr[-800:])
            elif numbers(script.with_name("results.json")) == numbers(saved / "results.json"):
                out[name] = "same"
            else:
                got = numbers(script.with_name("results.json"))
                out[name] = "alternative" if any(got == numbers(p) for p in saved.glob("results.*.json")) else "differs"
            print(f"{name}: {out[name]}")
    run = {"python": platform.python_version(), "numpy": numpy.__version__, "zlib": zlib.ZLIB_RUNTIME_VERSION, "system": platform.system(), "studies": out}
    print(json.dumps({k: v for k, v in run.items() if k != "studies"}))
    if "--record" in sys.argv:
        i = sys.argv.index("--record")
        path = ROOT / "studies" / "reproductions.json"
        d = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {"runs": []}
        run = {"where": {"en": sys.argv[i + 1], "pt": sys.argv[i + 2]}, **run}
        d["runs"] = [r for r in d["runs"] if r["where"]["en"] != sys.argv[i + 1]] + [run]
        path.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    sys.exit(any(v in ("failed", "differs") for v in out.values()))


if __name__ == "__main__":
    main()
