"""Render one portable UTF-8 application from a process specification."""
import json
from pathlib import Path
import sys


def render(spec):
    def label(s):
        return isinstance(s, str) and s.strip() and len(s) <= 100

    for k in ("name", "unit"):
        if not label(spec[k]):
            raise ValueError(k)
    for k, minimum in (("fields", 1), ("stages", 2)):
        a = spec[k]
        if (not isinstance(a, list) or not minimum <= len(a) <= 16 or
                not all(map(label, a)) or len(set(s.strip().casefold() for s in a)) != len(a)):
            raise ValueError(k)
    rules = spec["required"]
    if (not isinstance(rules, list) or len(rules) != len(spec["stages"]) - 1 or
            not all(isinstance(row, list) and all(f in spec["fields"] for f in row) for row in rules)):
        raise ValueError("required")
    sample = spec["sample"]
    if (not isinstance(sample, list) or len(sample) != len(spec["fields"]) or
            not all(isinstance(s, str) and len(s) <= 500 for s in sample)):
        raise ValueError("sample")
    data = json.dumps({k: spec[k] for k in ("name", "unit", "fields", "stages", "required", "sample")},
                      ensure_ascii=True).replace("<", "\\u003c")
    return Path(__file__).with_name("app.html").read_text(encoding="utf-8").replace("__SPEC__", data)


if __name__ == "__main__":
    html = render(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")))
    with Path(sys.argv[2]).open("x", encoding="utf-8") as output:
        output.write(html)
