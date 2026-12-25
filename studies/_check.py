"""Shared helper: save the numbers a study quotes next to the study."""
import json, pathlib


def save(script, data):
    path = pathlib.Path(script).with_name("results.json")
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(data, indent=2, ensure_ascii=False))
