"""Stops personal paths, credentials and working files from being published. Usage: python tools/privacy.py"""
import pathlib, re, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
RULES = {
    "personal path": r"[A-Za-z]:\\+Users\\+\w|/(?:home|Users)/(?!runner\b)[a-z][\w.-]+/",
    "private key": r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
    "token": r"\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_\w{30,}|sk-[A-Za-z0-9_-]{24,}|AKIA[0-9A-Z]{16}|xox[abpr]-[\w-]{10,}|AIza[\w-]{35})",
    "e-mail": r"\b[\w.+-]+@(?!users\.noreply\.github\.com)[a-z0-9-]+\.(?:com|net|org|br|dev|io)\b",
    "password": r"(?i)\b(?:password|passwd|senha|secret|api_?key)\s*[:=]\s*[\"'][^\"'\s]{6,}",
}
FORBIDDEN = (".env", ".pem", ".key", ".pfx", ".ipynb_checkpoints", ".sqlite", ".db", ".log")
files = subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, capture_output=True, check=True).stdout.decode().split("\0")[:-1]
found = []
for f in files:
    if f.endswith(FORBIDDEN):
        found.append(f"{f}: file type not published")
    text = (ROOT / f).read_bytes().decode("latin-1")
    if f == "tools/privacy.py":
        continue
    for name, rule in RULES.items():
        found += [f"{f}: {name}" for _ in re.finditer(rule, text)][:3]
print(f"{len(files)} files examined, {len(found)} problems", *found, sep="\n")
sys.exit(bool(found))
