"""Exercise the documented CLI with a real fixture and targeted edge cases."""

import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent


def invoke(path):
    return subprocess.run([sys.executable, "-X", "utf8", "app.py", str(path), "--json"], cwd=ROOT,
                          text=True, capture_output=True, encoding="utf-8", timeout=15)


def rejects(payload):
    with TemporaryDirectory() as temporary:
        path = Path(temporary) / "bad.json"
        path.write_text(json.dumps(payload), encoding="utf-8")
        result = invoke(path)
        assert result.returncode == 2 and "error:" in result.stderr.lower(), result


sample = invoke("sample.json")
assert sample.returncode == 0, sample.stderr
report = json.loads(sample.stdout)
rejects([])

assert report["rack"] == "AAVZMP"
assert report["ranking"] == [{"word":"ZAV","points":15}, {"word":"MAZ","points":14},
                             {"word":"PAZ","points":14}, {"word":"MAP","points":7}]
assert report["submissions"][2]["issues"] == ["missing I x1, M x1"]
assert report["submissions"][4]["issues"] == ["not in dictionary"]
assert report["submissions"][5]["issues"] == ["already tried"]
from core import analyze

one = {"rack": "AAA", "letter_values": {"A": 0}, "dictionary": ["AAA"], "plays": ["AAA"]}
assert analyze(one)["ranking"] == [{"word": "AAA", "points": 0}]
rejects({**one, "plays": ["A A"]})
rejects({**one, "letter_values": {"a": 1, "A": 1}})
rejects({**one, "letter_values": {"A": True}})

print("Synthetic sample and edge cases passed.")

root = Path(__file__).resolve().parent
with TemporaryDirectory() as directory:
    path = Path(directory) / "case.json"
    data = json.loads((root / "sample.json").read_text(encoding="utf-8"))
    data.update({'rack': 'CAT', 'letter_values': {'C': 1, 'A': 1, 'T': 1}, 'dictionary': ['CAT', 'ACT'], 'plays': ['cat', 'CAT', 'ACT']})
    path.write_text(json.dumps(data), encoding="utf-8-sig")
    args = [sys.executable, "app.py"] + [str(path)]
    text = subprocess.check_output(args, cwd=root, timeout=30)
    assert b"Top words:" in text
    args.append("--json")
    actual = json.loads(subprocess.check_output(args, cwd=root, timeout=30))
    assert actual["top_words"] == ['ACT', 'CAT'], actual

    data.update({'rack': 'AA'})
    path.write_text(json.dumps(data), encoding="utf-8")
    bad = subprocess.run(args, cwd=root, capture_output=True, timeout=30)
    assert bad.returncode == 2 and bad.stderr and not bad.stdout, bad
print("top_words and input validation passed.")
