"""Розбір виводу прогонів автотестів курсової: {suite: {(файл, назва): статус}}."""
import re
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "submission" / "output"


def parse_pytest():
    res = {}
    for line in (OUT / "knowledge_pytest.txt").read_text(encoding="utf-8").splitlines():
        m = re.match(r"(tests/\S+?)::(\S.*?) (PASSED|ERROR|FAILED|SKIPPED)\b", line)
        if m:
            res[(m[1], m[2])] = m[3]
    return res


def parse_vitest():
    res = {}
    for line in (OUT / "web_vitest.txt").read_text(encoding="utf-8").splitlines():
        m = re.match(r"\s*(✓|×) (src/\S+) > (.*?)(?: \d+ms)?$", line)
        if m:
            res[(m[2], m[3])] = "PASSED" if m[1] == "✓" else "FAILED"
    return res


def parse_pest():
    """JUnit-звіт Pest: (файл, назва) -> PASSED/FAILED."""
    import html
    res = {}
    txt = (OUT / "api_pest_junit.xml").read_text(encoding="utf-8")
    for m in re.finditer(r'<testcase name="([^"]*)" file="tests/([^:"]*)::[^"]*"[^>]*?(/>|>(.*?)</testcase>)', txt, re.S):
        name = html.unescape(m[1])
        body = m[4] or ""
        st = "FAILED" if ("<failure" in body or "<error" in body) else "PASSED"
        res[("tests/" + m[2], name)] = st
    return res


if __name__ == "__main__":
    import sys
    which = sys.argv[1]
    pat = sys.argv[2] if len(sys.argv) > 2 else ""
    d = {"py": parse_pytest, "web": parse_vitest, "api": parse_pest}[which]()
    for (f, n), s in d.items():
        if pat in f:
            print(f"{s[:4]} {f}::{n[:110]}")
