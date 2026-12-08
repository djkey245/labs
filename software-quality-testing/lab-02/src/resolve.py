"""Зіставлення тест-кейсів з результатами автотестів і обчислення стану."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "lab-01" / "src"))
import results
from cases import CASES

ERRORS = []
SUITES = {"api": results.parse_pest(), "py": results.parse_pytest(), "web": results.parse_vitest()}
SUITE_NAMES = {"api": "Pest (apps/api)", "py": "pytest (services/knowledge)", "web": "Vitest (apps/web)"}
STATUS_UA = {"PASSED": "Passed", "FAILED": "Failed", "ERROR": "не виконано (помилка середовища)", "SKIPPED": "пропущено"}


def find(suite, file_sub, name_sub):
    """Повертає список ((файл, назва), статус); для name_sub='' — усі тести файлу."""
    hits = [(k, v) for k, v in SUITES[suite].items() if file_sub in k[0] and name_sub in k[1]]
    return hits


def resolve_case(c):
    """Додає до тест-кейса: tests (список (suite,file,name,status)), state, id."""
    tests = []
    for suite, f, n in c.get("main", []):
        hits = find(suite, f, n)
        if len(hits) != 1:
            ERRORS.append(f"{c['name'][:40]}: {suite} {f} {n!r} -> {len(hits)}")
            continue
        (fl, nm), st = hits[0]
        tests.append((suite, fl, nm, st))
    extras = []
    for suite, f, n in c.get("extra", []):
        hits = find(suite, f, n)
        if not hits:
            ERRORS.append(f"extra {f} {n!r}: 0")
        for (fl, nm), st in hits:
            extras.append((suite, fl, nm, st))
    c["tests"], c["extras"] = tests, extras
    if c["kind"] == "NA":
        c["state"] = "N/A"
    elif not tests:
        c["state"] = "No run"
    else:
        sts = {t[3] for t in tests}
        if "FAILED" in sts:
            c["state"] = "Failed"
        elif sts == {"PASSED"}:
            c["state"] = "Passed"
        else:
            c["state"] = "No run"
    return c


def build():
    from reqs import REQS  # lab-01/src
    out = []
    for i, c in enumerate(CASES, 1):
        c = dict(c)
        c["id"] = f"TC-{i:02d}"
        out.append(resolve_case(c))
    if ERRORS:
        raise SystemExit("\n".join(ERRORS))
    # покриття
    impl = [r[0] for r in REQS if r[6] == "реалізовано"]
    plan = [r[0] for r in REQS if r[6] == "заплановано"]
    cov = {r[0]: [c for c in out if r[0] in c["reqs"]] for r in REQS}
    for r in impl:
        assert cov[r], f"{r} не покрита"
        assert any(c["kind"] != "NA" for c in cov[r]), f"{r}: лише N/A"
    for r in plan:
        assert cov[r] and all(c["state"] == "N/A" for c in cov[r]), f"{r}: має бути N/A"
    assert all(set(c["reqs"]) <= {r[0] for r in REQS} for c in out)
    return out, cov, REQS
