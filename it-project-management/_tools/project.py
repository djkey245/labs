"""Наскрізний проєкт «Бібліотека»: дані (з project.md), розрахунки CPM/PERT/EVM/Monte-Carlo, малювання.

Усі роботи (ЛР, СР, ІЗ) імпортують цей модуль. Дані НЕ змінювати без узгодження з project.md.
Нумерація днів: робочі дні 1..20; «межі» ES/EF — 0-based (задача з ES=6, EF=9 займає дні 7, 8, 9).
"""
import datetime as _dt
import math
import os
from collections import OrderedDict

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle

plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["axes.unicode_minus"] = False
DPI = 200

# ----------------------------------------------------------------------------- ДАНІ
START = _dt.date(2026, 2, 2)      # понеділок, 5-денний тиждень, свят немає
HOURS = 8                         # год/день
PROJECT_DAYS = 20                 # обмеження ≤ 4 тижні
LOE_SHARE = 0.25                  # R1: управління проєктом, 25% часу протягом усіх днів
LOE_RESOURCE = "R1"
RESERVE_PCT = 0.10                # управлінський резерв від бюджету робіт
PROJECT_NAME = "ІС «Бібліотека»"

RESOURCES = OrderedDict([
    ("R1", dict(role="Program Management", position="Керівник проєкту", rate=450)),
    ("R2", dict(role="Product Management", position="Бізнес-аналітик / менеджер продукту", rate=400)),
    ("R3", dict(role="Development + Release Management", position="Провідний розробник-архітектор", rate=500)),
    ("R4", dict(role="Development", position="Розробник", rate=400)),
    ("R5", dict(role="Test", position="Тестувальник", rate=300)),
    ("R6", dict(role="User Experience", position="UX-дизайнер / фронтенд-розробник", rate=350)),
])

PHASES = OrderedDict([
    ("1", "Ініціація та планування"),
    ("2", "Проєктування"),
    ("3", "Розробка"),
    ("4", "Тестування (стабілізація)"),
    ("5", "Впровадження"),
])

_T = [  # id, назва, пред., m, o, p, ресурси
    ("1.1", "Аналіз вимог, технічне завдання", [], 2, 1, 4, ["R2", "R1"]),
    ("1.2", "План проєкту (WBS, графік, бюджет, ризики)", ["1.1"], 1, 0.5, 2, ["R1"]),
    ("2.1", "Архітектура клієнт-сервер, вибір стеку", ["1.1"], 1, 0.5, 2, ["R3"]),
    ("2.2", "Проєктування бази даних", ["2.1"], 1, 1, 3, ["R3"]),
    ("2.3", "Прототип інтерфейсів (читач, адміністратор)", ["1.1"], 2, 1, 3, ["R6"]),
    ("2.4", "План тестування, 20+ тест-кейсів", ["1.1"], 2, 1, 3, ["R5"]),
    ("3.1", "БД і серверний каркас (API)", ["2.2"], 2, 1, 4, ["R3"]),
    ("3.2", "Модуль карток видань", ["3.1"], 3, 2, 6, ["R3"]),
    ("3.3", "Модуль карток читачів і видачі/повернення", ["3.1"], 3, 2, 5, ["R4"]),
    ("3.4", "Пошук за індикаторами + місце зберігання", ["3.2"], 3, 2, 6, ["R3"]),
    ("3.5", "Пошук наявних примірників і останнього читача", ["3.2", "3.3"], 2, 1, 4, ["R4"]),
    ("3.6", "Веб-інтерфейс читача", ["2.3", "3.1"], 3, 2, 5, ["R6"]),
    ("3.7", "Веб-інтерфейс адміністратора", ["3.6"], 2, 1, 4, ["R6"]),
    ("4.1", "Функціональне тестування (20+ кейсів)", ["2.4", "3.4", "3.5", "3.7"], 3, 2, 5, ["R5"]),
    ("4.2", "Виправлення дефектів", ["4.1"], 2, 1, 5, ["R3", "R4"]),
    ("4.3", "Регресійне та приймальне тестування", ["4.2"], 1, 0.5, 2, ["R5", "R2"]),
    ("5.1", "Розгортання на сервері", ["4.3"], 1, 0.5, 3, ["R3"]),
    ("5.2", "Документація користувача, навчання персоналу", ["4.1"], 2, 1, 3, ["R2", "R6"]),
    ("5.3", "Здача проєкту, закриття", ["5.1", "5.2"], 1, 0.5, 2, ["R1", "R2"]),
]
TASKS = [dict(id=i, name=n, phase=i.split(".")[0], preds=list(pr), m=m, o=o, p=p, res=list(r))
         for i, n, pr, m, o, p, r in _T]
TASK = OrderedDict((t["id"], t) for t in TASKS)
PRED = OrderedDict((t["id"], list(t["preds"])) for t in TASKS)
DUR = OrderedDict((t["id"], t["m"]) for t in TASKS)
EXPECTED_CRITICAL = ["1.1", "2.1", "2.2", "3.1", "3.2", "3.4", "4.1", "4.2", "4.3", "5.1", "5.3"]

RISKS = [
    dict(code="K1", name="Нечіткі/змінні вимоги замовника", prob=0.40, impact="високий", task="1.1, 3.x",
         mitigation="затверджене ТЗ, процедура змін, демо після кожного модуля"),
    dict(code="K2", name="Недооцінка складності пошуку (УДК/ББК, індекси)", prob=0.35, impact="високий", task="3.4",
         mitigation="спайк на 2.1, повнотекстові індекси PostgreSQL"),
    dict(code="K3", name="Хвороба/відсутність провідного розробника R3", prob=0.15, impact="дуже високий",
         task="критичний шлях", mitigation="парне програмування, код-рев'ю, R4 як дублер"),
    dict(code="K4", name="Велика кількість дефектів після тестування", prob=0.30, impact="середній", task="4.2",
         mitigation="модульні тести, code review, ранній план тестування"),
    dict(code="K5", name="Проблеми імпорту наявного каталогу бібліотеки", prob=0.25, impact="середній", task="3.2",
         mitigation="ранній отримання зразка даних, скрипт імпорту"),
    dict(code="K6", name="Затримка з сервером/доступами у замовника", prob=0.20, impact="середній", task="5.1",
         mitigation="замовити сервер на етапі планування, Docker"),
]

STATUS_DAY = 10
# Сценарій EVM: done — частка виконаного обсягу; ac_days — фактичні дні (× ставки призначених ресурсів × 8 год);
# ac_mult — множник до повної планової вартості; без ac_* — AC = done × планова вартість. Не вказані роботи: done=0, AC=0.
EVM_SCENARIO = OrderedDict([
    ("1.1", dict(done=1.0)), ("1.2", dict(done=1.0)),
    ("2.1", dict(done=1.0)), ("2.2", dict(done=1.0)), ("2.3", dict(done=1.0)), ("2.4", dict(done=1.0)),
    ("3.1", dict(done=1.0)),
    ("3.2", dict(done=1.0, ac_days=4)),
    ("3.3", dict(done=1.0, ac_mult=1.10)),
    ("3.4", dict(done=0.0)),
    ("3.5", dict(done=0.5)),
    ("3.6", dict(done=0.8, ac_days=3)),
    ("3.7", dict(done=0.0)),
])


# ----------------------------------------------------------------------------- КАЛЕНДАР
def workday(n):
    """Дата n-го робочого дня (n=1 → 02.02.2026; 5-денний тиждень, свят немає). n=0 → день перед стартом."""
    if n <= 0:
        return START - _dt.timedelta(days=3 if START.weekday() == 0 else 1)
    n = int(math.ceil(n - 1e-9))
    weeks, rem = divmod(n - 1, 5)
    return START + _dt.timedelta(days=7 * weeks + rem)   # START — понеділок


def fmt_date(d):
    return d.strftime("%d.%m.%Y")


def task_dates(es, ef):
    """(дата початку, дата завершення) для задачі з межами ES, EF (0-based)."""
    return workday(int(math.floor(es + 1e-9)) + 1), workday(ef)


# ----------------------------------------------------------------------------- CPM
def _topo(preds):
    order, done = [], set()
    remaining = list(preds)
    while remaining:
        progressed = False
        for t in list(remaining):
            if all(p in done for p in preds[t]):
                order.append(t); done.add(t); remaining.remove(t); progressed = True
        if not progressed:
            raise ValueError("Цикл у графі залежностей")
    return order


def cpm(durations, preds=None, eps=1e-9):
    """CPM для будь-якого dict {id: тривалість}. preds — {id: [пред.]} (за замовч. PRED проєкту).
    Повертає dict: tasks{id:{dur,ES,EF,LS,LF,TF,FF,critical}}, order, duration, critical (ids у порядку),
    paths (усі критичні шляхи — списки id), path (перший критичний шлях)."""
    preds = PRED if preds is None else preds
    order = _topo(preds)
    succ = {t: [] for t in order}
    for t in order:
        for p in preds[t]:
            succ[p].append(t)
    es, ef = {}, {}
    for t in order:
        es[t] = max((ef[p] for p in preds[t]), default=0)
        ef[t] = es[t] + durations[t]
    total = max(ef.values())
    ls, lf = {}, {}
    for t in reversed(order):
        lf[t] = min((ls[s] for s in succ[t]), default=total)
        ls[t] = lf[t] - durations[t]
    tasks = {}
    for t in order:
        tf = ls[t] - es[t]
        ff = (min(es[s] for s in succ[t]) if succ[t] else total) - ef[t]
        r = lambda x: round(x, 9) + 0.0
        tasks[t] = dict(dur=durations[t], ES=r(es[t]), EF=r(ef[t]), LS=r(ls[t]), LF=r(lf[t]),
                        TF=r(tf if abs(tf) > eps else 0), FF=r(ff if abs(ff) > eps else 0),
                        critical=abs(tf) <= eps)
    crit = [t for t in order if tasks[t]["critical"]]
    starts = [t for t in crit if not any(p in crit and abs(tasks[p]["EF"] - tasks[t]["ES"]) <= eps for p in preds[t])]
    paths = []

    def walk(t, acc):
        nxt = [s for s in succ[t] if tasks[s]["critical"] and abs(tasks[t]["EF"] - tasks[s]["ES"]) <= eps]
        if not nxt:
            paths.append(acc)
        for s in nxt:
            walk(s, acc + [s])
    for s in starts:
        walk(s, [s])
    return dict(tasks=tasks, order=order, duration=round(total, 9), critical=crit, paths=paths,
                path=paths[0] if paths else [], succ=succ)


# ----------------------------------------------------------------------------- ТРУДОМІСТКІСТЬ І ВАРТІСТЬ
def task_hours(tid, durations=None):
    """{ресурс: люд.-год} для роботи (кожен ресурс 100%)."""
    d = (durations or DUR)[tid]
    return {r: d * HOURS for r in TASK[tid]["res"]}


def task_cost(tid, durations=None):
    return sum(h * RESOURCES[r]["rate"] for r, h in task_hours(tid, durations).items())


def work_table(durations=None):
    """Рядки по роботах: id, name, dur, res, hours (сума люд.-год), cost."""
    rows = []
    for t in TASKS:
        h = task_hours(t["id"], durations)
        rows.append(dict(id=t["id"], name=t["name"], dur=(durations or DUR)[t["id"]], res=t["res"],
                         hours=sum(h.values()), cost=task_cost(t["id"], durations)))
    return rows


def loe_hours():
    return PROJECT_DAYS * HOURS * LOE_SHARE


def loe_cost():
    return loe_hours() * RESOURCES[LOE_RESOURCE]["rate"]


def cost_by_resource(durations=None, include_loe=True):
    """{ресурс: dict(hours, cost, loe_hours)} — люд.-год і вартість з урахуванням LOE R1."""
    out = OrderedDict((r, dict(hours=0.0, cost=0.0, loe_hours=0.0)) for r in RESOURCES)
    for t in TASKS:
        for r, h in task_hours(t["id"], durations).items():
            out[r]["hours"] += h
            out[r]["cost"] += h * RESOURCES[r]["rate"]
    if include_loe:
        out[LOE_RESOURCE]["loe_hours"] = loe_hours()
        out[LOE_RESOURCE]["hours"] += loe_hours()
        out[LOE_RESOURCE]["cost"] += loe_cost()
    return out


def budget(durations=None):
    """dict: works (роботи), loe, base=works+loe (BAC), reserve (10% від робіт), total, hours (люд.-год роботи, LOE)."""
    works = sum(task_cost(t["id"], durations) for t in TASKS)
    loe = loe_cost()
    reserve = RESERVE_PCT * works
    return dict(works=works, loe=loe, base=works + loe, reserve=reserve, total=works + loe + reserve,
                works_hours=sum(r["hours"] for r in work_table(durations)), loe_hours=loe_hours())


def pv_curve(durations=None, res=None):
    """Плановий розподіл вартості по днях 1..N (рання схема): dict(day, daily, cum) — numpy-масиви; BAC = cum[-1]."""
    durations = durations or DUR
    res = res or cpm(durations)
    n = int(math.ceil(res["duration"]))
    daily = np.zeros(n)
    for t in TASKS:
        r = res["tasks"][t["id"]]
        cd = task_cost(t["id"], durations) / durations[t["id"]]
        for day in range(1, n + 1):
            ov = max(0.0, min(day, r["EF"]) - max(day - 1, r["ES"]))
            daily[day - 1] += cd * ov
    daily += loe_cost() / n
    return dict(day=np.arange(1, n + 1), daily=daily, cum=np.cumsum(daily))


# ----------------------------------------------------------------------------- ЗАВАНТАЖЕННЯ РЕСУРСІВ
def resource_load(durations=None, res=None, include_loe=True, level_loe=False):
    """{ресурс: масив (N днів) завантаження у частках; 1.0 = 100%}. level_loe=True: LOE R1 (40 год)
    розподіляється рівномірно лише по днях, де R1 вільний (немає призначених робіт)."""
    durations = durations or DUR
    res = res or cpm(durations)
    n = int(math.ceil(res["duration"]))
    load = {r: np.zeros(n) for r in RESOURCES}
    for t in TASKS:
        r = res["tasks"][t["id"]]
        for day in range(1, n + 1):
            ov = max(0.0, min(day, r["EF"]) - max(day - 1, r["ES"]))
            for rc in t["res"]:
                load[rc][day - 1] += ov
    if include_loe:
        if not level_loe:
            load[LOE_RESOURCE] += LOE_SHARE
        else:
            free = [i for i in range(n) if load[LOE_RESOURCE][i] < 1 - 1e-9]
            need = loe_hours() / HOURS
            room = sum(1 - load[LOE_RESOURCE][i] for i in free)
            for i in free:  # пропорційно вільній ємності
                load[LOE_RESOURCE][i] += need * (1 - load[LOE_RESOURCE][i]) / room
    return load


def overloads(load, tol=1e-9):
    """[(ресурс, день, завантаження)] де > 100%."""
    return [(r, i + 1, float(v)) for r, arr in load.items() for i, v in enumerate(arr) if v > 1 + tol]


# ----------------------------------------------------------------------------- PERT
def norm_cdf(z):
    return 0.5 * (1 + math.erf(z / math.sqrt(2)))


def pert(deadline=PROJECT_DAYS, deadlines=None):
    """PERT: te=(o+4m+p)/6, σ=(p−o)/6; CPM по te. Повертає dict: te, sigma, var, cpm, path, Te, var_path,
    sigma_path, prob (P(T≤deadline) за нормальною апроксимацією), probs {D: P}."""
    te = OrderedDict((t["id"], (t["o"] + 4 * t["m"] + t["p"]) / 6) for t in TASKS)
    sg = OrderedDict((t["id"], (t["p"] - t["o"]) / 6) for t in TASKS)
    c = cpm(te)
    path = c["path"]
    Te = c["duration"]
    var = sum(sg[t] ** 2 for t in path)
    s = math.sqrt(var)
    pr = lambda D: norm_cdf((D - Te) / s) if s > 0 else float(D >= Te)
    ds = deadlines or [deadline]
    return dict(te=te, sigma=sg, var={k: v ** 2 for k, v in sg.items()}, cpm=c, path=path, Te=Te,
                var_path=var, sigma_path=s, prob=pr(deadline), probs={D: pr(D) for D in ds})


# ----------------------------------------------------------------------------- MONTE-CARLO
def monte_carlo(n=10000, seed=42, preds=None):
    """Бета-PERT (α=1+4(m−o)/(p−o), β=1+4(p−m)/(p−o)). Повертає dict: samples (тривалості проєкту),
    mean, std, p50, p80, p90, p95, prob_le(20) , crit_index {id: частка симуляцій з TF=0}."""
    preds = PRED if preds is None else preds
    rng = np.random.default_rng(seed)
    order = _topo(preds)
    d = {}
    for t in TASKS:
        o, m, p = t["o"], t["m"], t["p"]
        if p - o <= 0:
            d[t["id"]] = np.full(n, float(m))
        else:
            a = 1 + 4 * (m - o) / (p - o)
            b = 1 + 4 * (p - m) / (p - o)
            d[t["id"]] = o + (p - o) * rng.beta(a, b, n)
    ef = {}
    for t in order:
        es = np.maximum.reduce([ef[p] for p in preds[t]]) if preds[t] else np.zeros(n)
        ef[t] = es + d[t]
    total = np.maximum.reduce(list(ef.values()))
    succ = {t: [s for s in order if t in preds[s]] for t in order}
    ls = {}
    for t in reversed(order):
        lf = np.minimum.reduce([ls[s] for s in succ[t]]) if succ[t] else total
        ls[t] = lf - d[t]
    ci = {t: float(np.mean(np.abs(ls[t] - (ef[t] - d[t])) < 1e-9)) for t in order}
    return dict(samples=total, n=n, mean=float(total.mean()), std=float(total.std()),
                p50=float(np.percentile(total, 50)), p80=float(np.percentile(total, 80)),
                p90=float(np.percentile(total, 90)), p95=float(np.percentile(total, 95)),
                prob_le=lambda D: float(np.mean(total <= D + 1e-9)),
                prob_le_20=float(np.mean(total <= PROJECT_DAYS + 1e-9)), crit_index=ci)


# ----------------------------------------------------------------------------- EVM
def evm(status_day=STATUS_DAY, durations=None):
    """EVM за сценарієм (project.md). Повертає dict: PV, EV, AC, BAC (роботи+LOE, без резерву), SV, CV, SPI, CPI,
    EAC1=BAC/CPI, EAC2=AC+(BAC−EV), ETC1/ETC2 (=EAC−AC), VAC1/VAC2, TCPI (на BAC), forecast_days (=N/SPI),
    forecast_date, rows (по роботах: id, cost, plan_pct, done_pct, PV, EV, AC)."""
    durations = durations or DUR
    res = cpm(durations)
    n = int(math.ceil(res["duration"]))
    rows = []
    for t in TASKS:
        tid = t["id"]
        r = res["tasks"][tid]
        cost = task_cost(tid, durations)
        plan = max(0.0, min(1.0, (status_day - r["ES"]) / durations[tid]))
        sc = EVM_SCENARIO.get(tid, dict(done=0.0))
        done = sc["done"]
        if "ac_days" in sc:
            ac = sc["ac_days"] * HOURS * sum(RESOURCES[x]["rate"] for x in t["res"])
        elif "ac_mult" in sc:
            ac = cost * sc["ac_mult"]
        else:
            ac = cost * done
        rows.append(dict(id=tid, name=t["name"], cost=cost, plan_pct=plan, done_pct=done,
                         PV=cost * plan, EV=cost * done, AC=ac))
    loe_pv = loe_cost() * status_day / n   # рівень зусиль — за планом
    rows.append(dict(id="0", name="Управління проєктом (LOE R1, 25%)", cost=loe_cost(), plan_pct=status_day / n,
                     done_pct=status_day / n, PV=loe_pv, EV=loe_pv, AC=loe_pv))
    PV = sum(r["PV"] for r in rows); EV = sum(r["EV"] for r in rows); AC = sum(r["AC"] for r in rows)
    BAC = sum(r["cost"] for r in rows)
    CPI, SPI = EV / AC, EV / PV
    EAC1, EAC2 = BAC / CPI, AC + (BAC - EV)
    fd = n / SPI
    return dict(status_day=status_day, status_date=workday(status_day), PV=PV, EV=EV, AC=AC, BAC=BAC,
                SV=EV - PV, CV=EV - AC, SPI=SPI, CPI=CPI, EAC1=EAC1, EAC2=EAC2, ETC1=EAC1 - AC, ETC2=EAC2 - AC,
                VAC1=BAC - EAC1, VAC2=BAC - EAC2, TCPI=(BAC - EV) / (BAC - AC), TCPI_eac=(BAC - EV) / (EAC1 - AC),
                forecast_days=fd, forecast_date=workday(math.ceil(fd - 1e-9)), rows=rows)


# ----------------------------------------------------------------------------- МАЛЮВАННЯ
RED, BLUE, GREY = "#d62728", "#4c78a8", "#9aa0a6"
PHASE_COLORS = ["#4c78a8", "#59a14f", "#f28e2b", "#b07aa1", "#76b7b2"]


def _save(fig, path):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    fig.savefig(path, dpi=DPI, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return path


def _num(x):
    return f"{x:g}"


def draw_gantt(path, durations=None, res=None, title=None, show_loe=True, shorten=44):
    """Діаграма Ганта (рання схема): критичні роботи — червоні, інші — сині; жирна лінія — межі тижнів."""
    durations = durations or DUR
    res = res or cpm(durations)
    n = int(math.ceil(res["duration"]))
    rows = ([("0", "Управління проєктом (рівень зусиль)", ["R1 25%"])] if show_loe else []) + \
           [(t["id"], t["name"], t["res"]) for t in TASKS]
    fig, ax = plt.subplots(figsize=(10, 0.36 * len(rows) + 1.6))
    for i, (tid, name, rs) in enumerate(rows):
        y = len(rows) - 1 - i
        if tid == "0":
            ax.barh(y, n, left=0, height=0.55, color="#d0d3d8", edgecolor="#6b6f76", hatch="//")
            lab = "R1 25%"
        else:
            r = res["tasks"][tid]
            ax.barh(y, r["EF"] - r["ES"], left=r["ES"], height=0.55, color=RED if r["critical"] else BLUE,
                    edgecolor="black", linewidth=0.5)
            lab = ", ".join(rs)
            ax.text(r["EF"] + 0.1, y, lab, va="center", fontsize=7, color="#333")
        nm = name if len(name) <= shorten else name[:shorten - 1] + "…"
        rows[i] = rows[i]
        ax.text(-0.15, y, f"{tid}  {nm}", va="center", ha="right", fontsize=8,
                fontweight="bold" if tid != "0" and res["tasks"][tid]["critical"] else "normal")
    ax.set_ylim(-0.7, len(rows) - 0.3)
    ax.set_xlim(0, n + 1.2)
    ax.set_yticks([])
    ax.set_xticks(range(0, n + 1))
    ax.set_xticklabels([str(i) for i in range(0, n + 1)], fontsize=8)
    for w in range(5, n, 5):
        ax.axvline(w, color="black", linewidth=1.0, alpha=0.6)
    ax.grid(axis="x", linestyle=":", alpha=0.5)
    ax.set_xlabel("Робочі дні від старту (межі днів; 02.02.2026 – " + fmt_date(workday(n)) + ")", fontsize=9)
    sec = ax.secondary_xaxis("top")
    sec.set_xticks([2.5 + 5 * k for k in range(n // 5)])
    sec.set_xticklabels([f"Тиждень {k + 1}\n{workday(5 * k + 1).strftime('%d.%m')}–{workday(5 * k + 5).strftime('%d.%m')}"
                         for k in range(n // 5)], fontsize=8)
    sec.tick_params(length=0)
    ax.legend(handles=[Rectangle((0, 0), 1, 1, color=RED), Rectangle((0, 0), 1, 1, color=BLUE)],
              labels=["Критична робота", "Некритична робота"], loc="upper right", bbox_to_anchor=(1, 0.86), fontsize=8)
    if title:
        ax.set_title(title, fontsize=11, pad=34)
    return _save(fig, path)


def _levels(preds):
    lv = {}
    for t in _topo(preds):
        lv[t] = max((lv[p] + 1 for p in preds[t]), default=0)
    return lv


def _layout(preds):
    """x — рівень (довжина найдовшого ланцюга предків), y — порядок за баріцентром."""
    lv = _levels(preds)
    cols = {}
    for t in preds:
        cols.setdefault(lv[t], []).append(t)
    succ = {t: [s for s in preds if t in preds[s]] for t in preds}
    pos = {}
    for l in sorted(cols):
        for i, t in enumerate(cols[l]):
            pos[t] = float(i)
    for sweep in range(6):
        order = sorted(cols) if sweep % 2 == 0 else sorted(cols, reverse=True)
        for l in order:
            def key(t):
                nb = (preds[t] if sweep % 2 == 0 else succ[t]) or (succ[t] if sweep % 2 == 0 else preds[t])
                return np.mean([pos[x] for x in nb]) if nb else pos[t]
            cols[l].sort(key=lambda t: (key(t), pos[t]))
            for i, t in enumerate(cols[l]):
                pos[t] = float(i)
    # центрування колонок по вертикалі
    h = max(len(c) for c in cols.values())
    xy = {}
    for l, c in cols.items():
        off = (h - len(c)) / 2
        for i, t in enumerate(c):
            xy[t] = (l, -(i + off))
    return xy, lv


def draw_network_aon(path, preds=None, durations=None, res=None, title=None, labels=None, figsize=None):
    """Мережний графік «вершини-роботи» (AON). Без durations — лише топологія (кола з позначенням).
    З res=cpm(...) — прямокутники ES·d·EF / id / LS·TF·LF, критичні — червоним. Розкладка за рівнями."""
    preds = PRED if preds is None else preds
    xy, lv = _layout(preds)
    nlev = max(lv.values()) + 1
    nrow = max(-y for _, y in xy.values()) + 1
    detailed = res is not None
    sx, sy = (2.5, 1.35) if detailed else (2.0, 1.1)
    fig, ax = plt.subplots(figsize=figsize or (min(14, 1.2 + nlev * sx * 0.55), max(3.0, 0.7 + nrow * sy * 0.62)))
    bw, bh = (1.5, 0.95) if detailed else (0.6, 0.6)
    crit = (lambda t: res["tasks"][t]["critical"]) if detailed else (lambda t: False)
    P = {t: (xy[t][0] * sx, xy[t][1] * sy) for t in preds}
    for t in preds:
        for p in preds[t]:
            both = crit(t) and crit(p) and abs(res["tasks"][p]["EF"] - res["tasks"][t]["ES"]) < 1e-9
            x0, y0 = P[p][0] + bw / 2, P[p][1]
            x1, y1 = P[t][0] - bw / 2, P[t][1]
            col = RED if both else "#555"
            lw = 1.8 if both else 0.9
            pts = [(x0, y0)]
            for l in range(lv[p] + 1, lv[t]):
                xc = l * sx
                colys = sorted(P[n][1] for n in preds if lv[n] == l)
                want = y0 + (y1 - y0) * (l - lv[p]) / (lv[t] - lv[p])
                cands = [(a_ + b_) / 2 for a_, b_ in zip(colys, colys[1:])] + [colys[0] - sy * 0.75, colys[-1] + sy * 0.75]
                free = lambda yy: all(abs(yy - cy) > bh / 2 + 0.12 for cy in colys)
                yy = want if free(want) else min(cands, key=lambda c_: abs(c_ - want))
                pts.append((xc - bw / 2 - 0.05, yy))
                pts.append((xc + bw / 2 + 0.05, yy))
            pts.append((x1, y1))
            for (ax_, ay_), (bx_, by_) in zip(pts[:-2], pts[1:-1]):
                ax.plot([ax_, bx_], [ay_, by_], color=col, linewidth=lw, zorder=1, solid_capstyle="round")
            ax.add_patch(FancyArrowPatch(pts[-2], pts[-1], arrowstyle="-|>", mutation_scale=11, color=col,
                                         linewidth=lw, zorder=1, shrinkA=0, shrinkB=0))
    for t in preds:
        x, y = P[t]
        c = RED if crit(t) else "#333"
        if detailed:
            r = res["tasks"][t]
            ax.add_patch(Rectangle((x - bw / 2, y - bh / 2), bw, bh, facecolor="#fdecea" if crit(t) else "white",
                                   edgecolor=c, linewidth=1.8 if crit(t) else 1.0, zorder=2))
            ax.plot([x - bw / 2, x + bw / 2], [y + bh / 6, y + bh / 6], color=c, lw=0.6, zorder=3)
            ax.plot([x - bw / 2, x + bw / 2], [y - bh / 6, y - bh / 6], color=c, lw=0.6, zorder=3)
            ax.text(x - bw / 2 + 0.08, y + bh / 3, _num(r["ES"]), fontsize=7, va="center", ha="left", zorder=4)
            ax.text(x, y + bh / 3, _num(r["dur"]), fontsize=7, va="center", ha="center", zorder=4, color="#666")
            ax.text(x + bw / 2 - 0.08, y + bh / 3, _num(r["EF"]), fontsize=7, va="center", ha="right", zorder=4)
            ax.text(x, y, (labels or {}).get(t, t), fontsize=9, va="center", ha="center", fontweight="bold", zorder=4)
            ax.text(x - bw / 2 + 0.08, y - bh / 3, _num(r["LS"]), fontsize=7, va="center", ha="left", zorder=4)
            ax.text(x, y - bh / 3, _num(r["TF"]), fontsize=7, va="center", ha="center", zorder=4, color="#666")
            ax.text(x + bw / 2 - 0.08, y - bh / 3, _num(r["LF"]), fontsize=7, va="center", ha="right", zorder=4)
        else:
            ax.add_patch(plt.Circle((x, y), bw / 2, facecolor="white", edgecolor=c, linewidth=1.2, zorder=2))
            ax.text(x, y, (labels or {}).get(t, t), fontsize=10, va="center", ha="center", fontweight="bold", zorder=4)
    ax.set_xlim(-bw, (nlev - 1) * sx + bw)
    ax.set_ylim(min(y for _, y in P.values()) - bh, max(y for _, y in P.values()) + bh)
    ax.set_aspect("equal")
    ax.axis("off")
    if detailed:
        ax.legend(handles=[Rectangle((0, 0), 1, 1, fc="#fdecea", ec=RED), Rectangle((0, 0), 1, 1, fc="white", ec="#333")],
                  labels=["Критична робота (TF = 0)", "Некритична робота"], loc="lower left", fontsize=7,
                  bbox_to_anchor=(0, -0.08), ncol=2, frameon=False)
        ax.text(0.99, -0.06, "У вершині: ES | тривалість | EF  /  ID  /  LS | TF | LF", transform=ax.transAxes,
                fontsize=7, ha="right", va="top", color="#444")
    if title:
        ax.set_title(title, fontsize=10)
    return _save(fig, path)


def _wrap(s, w):
    words, lines, cur = s.split(), [], ""
    for x in words:
        if len(cur) + len(x) + 1 > w and cur:
            lines.append(cur); cur = x
        else:
            cur = (cur + " " + x).strip()
    lines.append(cur)
    return "\n".join(lines)


def draw_wbs_tree(path, title=None):
    """Ієрархічна WBS (зліва направо): проєкт → фази → роботи (+ «0 Управління проєктом»)."""
    leaves = [("0", "Управління проєктом (рівень зусиль R1, 25%)", "0")] + \
             [(t["id"], t["name"], t["phase"]) for t in TASKS]
    H = 0.62
    ys = {l[0]: -i * H for i, l in enumerate(leaves)}
    fig, ax = plt.subplots(figsize=(10, 0.36 * len(leaves) + 1.2))
    xr, xp, xt = 0.0, 3.0, 8.0
    wr, wp, wt = 2.0, 2.8, 5.0
    ph_y = {}
    for k, name in PHASES.items():
        ids = [t["id"] for t in TASKS if t["phase"] == k]
        ph_y[k] = np.mean([ys[i] for i in ids])
    ys_root = np.mean([ys[l[0]] for l in leaves])
    ax.add_patch(Rectangle((xr - wr / 2, ys_root - 0.5), wr, 1.0, fc="#dbe7f3", ec="black", zorder=2))
    ax.text(xr, ys_root, _wrap("ІС «Бібліотека»", 18), ha="center", va="center", fontsize=10, fontweight="bold", zorder=3)
    # LOE як окрема гілка
    ax.plot([xr + wr / 2, xp - wp / 2 - 0.35, xp - wp / 2 - 0.35], [ys_root, ys_root, ys["0"]], color="#444", lw=0.8)
    ax.plot([xp - wp / 2 - 0.35, xt - wt / 2], [ys["0"], ys["0"]], color="#444", lw=0.8)
    ax.add_patch(Rectangle((xt - wt / 2, ys["0"] - 0.24), wt, 0.48, fc="#e6e6e6", ec="#555", zorder=2))
    ax.text(xt, ys["0"], "0  " + leaves[0][1], ha="center", va="center", fontsize=8, zorder=3)
    for k, name in PHASES.items():
        ci = int(k) - 1
        col = PHASE_COLORS[ci]
        ax.plot([xr + wr / 2, xp - wp / 2 - 0.35, xp - wp / 2 - 0.35], [ys_root, ys_root, ph_y[k]], color="#444", lw=0.8)
        ax.plot([xp - wp / 2 - 0.35, xp - wp / 2], [ph_y[k], ph_y[k]], color="#444", lw=0.8)
        ids = [t["id"] for t in TASKS if t["phase"] == k]
        ax.add_patch(Rectangle((xp - wp / 2, ph_y[k] - 0.3), wp, 0.6, fc=col, ec="black", alpha=0.85, zorder=2))
        ax.text(xp, ph_y[k], _wrap(f"{k}  {name}", 22), ha="center", va="center", fontsize=8.5,
                fontweight="bold", color="white", zorder=3)
        xm = xp + wp / 2 + 0.35
        ax.plot([xp + wp / 2, xm], [ph_y[k], ph_y[k]], color="#444", lw=0.8)
        ax.plot([xm, xm], [ys[ids[0]], ys[ids[-1]]], color="#444", lw=0.8)
        for i in ids:
            ax.plot([xm, xt - wt / 2], [ys[i], ys[i]], color="#444", lw=0.8)
            t = TASK[i]
            ax.add_patch(Rectangle((xt - wt / 2, ys[i] - 0.24), wt, 0.48, fc="white", ec=col, lw=1.4, zorder=2))
            ax.text(xt - wt / 2 + 0.08, ys[i], f"{i}  {t['name']}", ha="left", va="center", fontsize=8, zorder=3)
    ax.set_xlim(-wr / 2 - 0.1, xt + wt / 2 + 0.1)
    ax.set_ylim(min(ys.values()) - 0.5, max(ys.values()) + 0.5)
    ax.axis("off")
    if title:
        ax.set_title(title, fontsize=10)
    return _save(fig, path)


def draw_resource_histogram(path, load=None, codes=None, title=None):
    """Гістограми завантаження по днях (по панелі на ресурс); >100% — червоним, лінія 100%."""
    load = load or resource_load()
    codes = codes or list(RESOURCES)
    n = len(next(iter(load.values())))
    fig, axes = plt.subplots(len(codes), 1, figsize=(9, 1.25 * len(codes) + 0.9), sharex=True, squeeze=False)
    for ax, rc in zip(axes[:, 0], codes):
        v = np.asarray(load[rc]) * 100
        ax.bar(range(1, n + 1), v, color=[RED if x > 100 + 1e-6 else BLUE for x in v], width=0.8, edgecolor="white")
        ax.axhline(100, color="black", linestyle="--", linewidth=0.8)
        ax.set_ylim(0, max(130, v.max() * 1.1))
        ax.set_ylabel(f"{rc}, %", fontsize=8, rotation=0, labelpad=18, va="center")
        ax.tick_params(labelsize=7)
        ax.grid(axis="y", linestyle=":", alpha=0.5)
        for i, x in enumerate(v):
            if x > 0:
                ax.text(i + 1, x + 2, f"{x:.0f}", ha="center", va="bottom", fontsize=6)
    axes[-1, 0].set_xticks(range(1, n + 1))
    axes[-1, 0].set_xlabel("Робочий день", fontsize=9)
    axes[0, 0].legend(handles=[Rectangle((0, 0), 1, 1, color=BLUE), Rectangle((0, 0), 1, 1, color=RED)],
                      labels=["≤ 100%", "> 100% (перевантаження)"], fontsize=7, loc="upper right", ncol=2)
    if title:
        fig.suptitle(title, fontsize=10)
    fig.tight_layout()
    return _save(fig, path)


# ----------------------------------------------------------------------------- САМОПЕРЕВІРКА
if __name__ == "__main__":
    c = cpm(DUR)
    print("== CPM проєкту ==")
    print(f"{'ID':4} {'d':>4} {'ES':>4} {'EF':>4} {'LS':>4} {'LF':>4} {'TF':>4} {'FF':>4}  КШ")
    for t in c["order"]:
        r = c["tasks"][t]
        print(f"{t:4} {r['dur']:>4g} {r['ES']:>4g} {r['EF']:>4g} {r['LS']:>4g} {r['LF']:>4g} {r['TF']:>4g} {r['FF']:>4g}  {'*' if r['critical'] else ''}")
    print("Критичний шлях:", " - ".join(c["path"]), "=", c["duration"], "днів; усі шляхи:", len(c["paths"]))
    print("Очікуваний КШ збігається:", c["path"] == EXPECTED_CRITICAL and c["duration"] == 20)
    print("Старт:", fmt_date(workday(1)), "| завершення (день 20):", fmt_date(workday(20)), "| день 10:", fmt_date(workday(10)))
    b = budget()
    print(f"Бюджет: роботи {b['works']:,.0f}; LOE R1 {b['loe']:,.0f}; BAC {b['base']:,.0f}; резерв {b['reserve']:,.0f}; всього {b['total']:,.0f} грн; "
          f"люд.-год: роботи {b['works_hours']:g} + LOE {b['loe_hours']:g}")
    for r, v in cost_by_resource().items():
        print(f"  {r}: {v['hours']:g} год, {v['cost']:,.0f} грн")
    ov = overloads(resource_load())
    print("Перевантаження (LOE як 25% поверх робіт):", [(r, d, f"{x:.0%}") for r, d, x in ov] or "немає")
    ov2 = overloads(resource_load(level_loe=True))
    print("Після вирівнювання LOE:", ov2 or "немає")
    pc = pv_curve()
    print(f"PV-крива: кінцева {pc['cum'][-1]:,.0f}; день 10 = {pc['cum'][9]:,.0f}")
    e = evm()
    print(f"EVM день {e['status_day']} ({fmt_date(e['status_date'])}): PV={e['PV']:,.0f} EV={e['EV']:,.0f} AC={e['AC']:,.0f} "
          f"SV={e['SV']:,.0f} CV={e['CV']:,.0f} SPI={e['SPI']:.3f} CPI={e['CPI']:.3f} BAC={e['BAC']:,.0f} "
          f"EAC1={e['EAC1']:,.0f} EAC2={e['EAC2']:,.0f} TCPI={e['TCPI']:.3f}; прогноз {e['forecast_days']:.1f} дн → {fmt_date(e['forecast_date'])}")
    p = pert()
    print(f"PERT: Te={p['Te']:.3f}, σ={p['sigma_path']:.3f}, КШ={'-'.join(p['path'])}, P(T≤20)={p['prob']:.3f}")
    mc = monte_carlo()
    print(f"Monte-Carlo: mean={mc['mean']:.2f}, σ={mc['std']:.2f}, P50={mc['p50']:.2f}, P80={mc['p80']:.2f}, "
          f"P90={mc['p90']:.2f}, P(≤20)={mc['prob_le_20']:.3f}")
    ex14 = {"A": 5, "B": 10, "C": 15, "D": 10, "E": 5, "F": 20, "G": 20, "H": 5, "I": 15}
    p14 = {"A": [], "B": [], "C": ["A"], "D": ["A"], "E": ["B"], "F": ["C"], "G": ["E"], "H": ["D", "E", "F"], "I": ["G"]}
    c14 = cpm(ex14, p14)
    print("Задача 14: КШ", "-".join(c14["path"]), "=", c14["duration"])
