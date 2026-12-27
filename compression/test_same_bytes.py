"""BSL5 must write the same bytes on every system. Usage: python test_same_bytes.py [--save]

The inputs are made with whole numbers only. The compressed streams are stored, because each zlib writes its own.
"""
import base64, io, json, pathlib, random, struct, sys, zipfile, zlib
from hashlib import sha256

HERE = pathlib.Path(__file__).resolve().parent
SAVED = HERE / "same_bytes.json"
sys.path.insert(0, str(HERE))


def inputs(stored):
    r = random.Random(20261226)
    words = ["file", "context", "bit", "learns", "from", "the", "past", "and", "pays", "for", "surprise", "\n"]
    yield "text", " ".join(r.choice(words) for _ in range(4000)).encode()
    yield "table", b"".join(struct.pack("<IHh", 1000 + 3 * i, i % 7, r.randrange(-9, 10)) for i in range(3000))
    v, wave = 0, bytearray()
    for i in range(12000):
        v = max(-30000, min(30000, v + r.randrange(-300, 301)))
        wave += struct.pack("<h", v)
    yield "sound", b"RIFF" + struct.pack("<I", 36 + len(wave)) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 1, 2, 44100, 176400, 4, 16) + b"data" + struct.pack("<I", len(wave)) + wave
    yield "noise", bytes(r.randrange(256) for _ in range(3000))
    for name, b in json.loads((HERE / "jpeg_amostras.json").read_text(encoding="utf-8")).items():
        yield "jpeg " + name, base64.b64decode(b)
    for name, b in stored.items():
        yield name, base64.b64decode(b)


def streams():
    """A ZIP and a gzip-like stream, made once and stored."""
    r, s = random.Random(5), io.BytesIO()
    text = " ".join(r.choice(("alpha", "beta", "gamma", "delta", "1", "22", "333")) for _ in range(3000)).encode()
    with zipfile.ZipFile(s, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr(zipfile.ZipInfo("a.txt"), text, zipfile.ZIP_DEFLATED)
        z.writestr(zipfile.ZipInfo("b.bin"), bytes(i * i % 251 for i in range(6000)), zipfile.ZIP_DEFLATED)
    return {"zip": s.getvalue(), "zlib": zlib.compress(text[:7000], 9)}


def main():
    import bsl5
    save = "--save" in sys.argv
    d = {"streams": {k: base64.b64encode(v).decode() for k, v in streams().items()}, "encoded_sha256": {}} if save else json.loads(SAVED.read_text(encoding="utf-8"))
    got = {}
    for name, b in inputs(d["streams"]):
        for profile in ("leve", "padrao"):
            c = bsl5.encode(b, profile)
            assert bsl5.decode(c) == b, name
            got[f"{name}, {profile}"] = [len(c), sha256(c).hexdigest()]
    if save:
        d["encoded_sha256"] = got
        SAVED.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    wrong = [k for k in got if got[k] != d["encoded_sha256"].get(k)]
    print(f"{len(got)} outputs, {len(wrong)} different from the saved ones", *wrong, sep="\n")
    sys.exit(bool(wrong) or len(got) != len(d["encoded_sha256"]))


if __name__ == "__main__":
    main()
