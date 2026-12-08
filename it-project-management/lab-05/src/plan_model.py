"""Модель плану для ЛР5: рядки MSPDI (фази, роботи, віхи MSF), ітерації, прогноз за статусом. Числа — з _tools/project.py."""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "_tools"))
import project as P  # noqa: E402

CPM = P.cpm(P.DUR)
T = CPM["tasks"]
EVM = P.evm()
EVR = {r["id"]: r for r in EVM["rows"]}
SD = P.STATUS_DAY

# Віхи MSF: (WBS, назва, фаза, попередники)
MILESTONES = [
    ("1.3", "Віха MSF: Vision/Scope Approved (бачення та межі затверджено)", "1", ["1.1"]),
    ("2.5", "Віха MSF: Project Plans Approved (плани проєкту затверджено)", "2", ["1.2", "2.2", "2.3", "2.4"]),
    ("3.8", "Віха MSF: Internal Release 1 (внутрішній реліз 1)", "3", ["3.1", "3.2", "3.3", "3.6"]),
    ("3.9", "Віха MSF: Scope Complete / Internal Release 2", "3", ["3.4", "3.5", "3.7"]),
    ("4.4", "Віха MSF: Release Readiness Approved (готовність до релізу)", "4", ["4.3"]),
    ("5.4", "Віха MSF: Deployment Complete (впровадження завершено)", "5", ["5.3"]),
]
MS_DONE = {m[0]: all(P.EVM_SCENARIO.get(p, {}).get("done", 0) >= 1 for p in m[3]) for m in MILESTONES}

ITERATIONS = [
    dict(n=1, name="Ітерація 1 — внутрішній реліз 1 «Ядро обліку»", ms="3.8",
         funcs="Функція 1 (картки видань), функція 2 (картки читачів, видача/повернення), інтерфейс читача (каркас)",
         tasks=["3.1", "3.2", "3.3", "3.6"]),
    dict(n=2, name="Ітерація 2 — внутрішній реліз 2 «Пошук і адміністратор»", ms="3.9",
         funcs="Функція 3 (пошук за індикаторами, місце зберігання), функція 4 (наявні примірники, останній читач), інтерфейс адміністратора",
         tasks=["3.4", "3.5", "3.7"]),
]


def dstart(es):
    return P.workday(int(math.floor(es + 1e-9)) + 1)


def dend(ef):
    return P.workday(ef)


def rows():
    """Усі рядки плану у порядку MSPDI. kind: project/loe/summary/task/milestone."""
    out = [dict(uid=0, wbs="", name="ІС «Бібліотека» (проєкт)", level=0, kind="project")]
    out.append(dict(uid=1, wbs="0", name="Управління проєктом (рівень зусиль R1, 25%)", level=1, kind="loe", ref="0"))
    uid = 2
    for ph, pname in P.PHASES.items():
        out.append(dict(uid=uid, wbs=ph, name=pname, level=1, kind="summary", phase=ph)); uid += 1
        for t in P.TASKS:
            if t["phase"] == ph:
                out.append(dict(uid=uid, wbs=t["id"], name=t["name"], level=2, kind="task", ref=t["id"])); uid += 1
        for w, nm, mph, pr in MILESTONES:
            if mph == ph:
                out.append(dict(uid=uid, wbs=w, name=nm, level=2, kind="milestone", preds=pr)); uid += 1
    return out


def forecast():
    """Перепланування на дату статусу: {id: dict(start, end, act_dur)} у «межах» днів (дробові дні можливі)."""
    f = {}
    for tid in CPM["order"]:
        dur = P.DUR[tid]
        sc = P.EVM_SCENARIO.get(tid, dict(done=0.0))
        done = sc["done"]
        es = T[tid]["ES"]
        pe = [f[p]["end"] for p in P.PRED[tid]]
        if done >= 1:
            ad = sc.get("ac_days", dur) if "ac_days" in sc else dur
            f[tid] = dict(start=es, end=es + ad, act_dur=ad)
        elif done > 0:
            f[tid] = dict(start=es, end=max([SD] + pe) + (1 - done) * dur, act_dur=None)
        else:
            s = max([SD] + pe)
            f[tid] = dict(start=s, end=s + dur, act_dur=None)
    return f


FC = forecast()
FC_DUR = max(v["end"] for v in FC.values())


def hours(tid):
    return sum(P.task_hours(tid).values())


def pct_done(tid):
    return P.EVM_SCENARIO.get(tid, dict(done=0.0))["done"]
