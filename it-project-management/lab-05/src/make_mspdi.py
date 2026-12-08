"""Генерація MS Project XML (MSPDI) для ІС «Бібліотека»: lab-05/submission/Library_project.xml.
Запуск: .venv/bin/python lab-05/src/make_mspdi.py"""
import xml.etree.ElementTree as ET
from pathlib import Path

import plan_model as M
P = M.P

NS = "http://schemas.microsoft.com/project"
ET.register_namespace("", NS)
OUT = Path(__file__).resolve().parent.parent / "submission" / "Library_project.xml"


def q(tag):
    return f"{{{NS}}}{tag}"


def add(parent, tag, text=None):
    e = ET.SubElement(parent, q(tag))
    if text is not None:
        e.text = str(text)
    return e


def iso(d, hhmm):
    return f"{d.isoformat()}T{hhmm}"


def dur(h):
    return f"PT{int(round(h))}H0M0S"


def money(x):
    return int(round(x * 100))   # MSPDI зберігає вартість у копійках (×100)


def build():
    rows = M.rows()
    by_wbs = {r["wbs"]: r for r in rows if r["wbs"]}
    # межі, години, вартість для кожного рядка
    info = {}
    for r in rows:
        k = r["kind"]
        if k == "task":
            t = M.T[r["ref"]]
            info[r["uid"]] = dict(es=t["ES"], ef=t["EF"], d=P.DUR[r["ref"]], work=M.hours(r["ref"]),
                                  cost=P.task_cost(r["ref"]), crit=t["critical"],
                                  done=M.pct_done(r["ref"]), ac=M.EVR[r["ref"]]["AC"])
        elif k == "loe":
            info[r["uid"]] = dict(es=0, ef=P.PROJECT_DAYS, d=P.PROJECT_DAYS, work=P.loe_hours(), cost=P.loe_cost(),
                                  crit=False, done=P.STATUS_DAY / P.PROJECT_DAYS, ac=M.EVR["0"]["AC"])
        elif k == "milestone":
            ef = max(M.T[p]["EF"] for p in r["preds"])
            info[r["uid"]] = dict(es=ef, ef=ef, d=0, work=0, cost=0, crit=M.T[max(r["preds"], key=lambda p: M.T[p]["EF"])]["critical"],
                                  done=1.0 if M.MS_DONE[r["wbs"]] else 0.0, ac=0)
    for r in rows:
        if r["kind"] == "summary":
            ch = [info[c["uid"]] for c in rows if c["kind"] == "task" and c["ref"].split(".")[0] == r["phase"]]
            es, ef = min(c["es"] for c in ch), max(c["ef"] for c in ch)
            cost = sum(c["cost"] for c in ch)
            info[r["uid"]] = dict(es=es, ef=ef, d=ef - es, work=sum(c["work"] for c in ch), cost=cost,
                                  crit=any(c["crit"] for c in ch),
                                  done=sum(c["done"] * c["cost"] for c in ch) / cost, ac=sum(c["ac"] for c in ch))
    top = [info[r["uid"]] for r in rows if r["kind"] in ("loe", "summary")]
    info[0] = dict(es=0, ef=P.PROJECT_DAYS, d=P.PROJECT_DAYS, work=sum(c["work"] for c in top),
                   cost=sum(c["cost"] for c in top), crit=True,
                   done=sum(c["done"] * c["cost"] for c in top) / sum(c["cost"] for c in top),
                   ac=sum(c["ac"] for c in top))

    root = ET.Element(q("Project"))
    add(root, "SaveVersion", 12)
    add(root, "UID", "library-is-2026")
    add(root, "Name", "Library_project.xml")
    add(root, "Title", "Розробка ІС «Бібліотека» (MSF)")
    add(root, "Company", "МЕГУ, ПІ-23")
    add(root, "CreationDate", "2026-01-26T09:00:00")
    add(root, "LastSaved", iso(M.EVM["status_date"], "17:00:00"))
    add(root, "ScheduleFromStart", 1)
    add(root, "StartDate", iso(P.workday(1), "08:00:00"))
    add(root, "FinishDate", iso(P.workday(P.PROJECT_DAYS), "17:00:00"))
    add(root, "CurrencyDigits", 2)
    add(root, "CurrencySymbol", "грн")
    add(root, "CurrencyCode", "UAH")
    add(root, "CurrencySymbolPosition", 3)
    add(root, "CalendarUID", 1)
    add(root, "DefaultStartTime", "08:00:00")
    add(root, "DefaultFinishTime", "17:00:00")
    add(root, "MinutesPerDay", 480)
    add(root, "MinutesPerWeek", 2400)
    add(root, "DaysPerMonth", 20)
    add(root, "DefaultTaskType", 1)
    add(root, "DefaultFixedCostAccrual", 3)
    add(root, "DefaultStandardRate", 0)
    add(root, "DurationFormat", 7)
    add(root, "WorkFormat", 2)
    add(root, "EarnedValueMethod", 0)
    add(root, "NewTasksEffortDriven", 0)
    add(root, "NewTasksEstimated", 0)
    add(root, "WeekStartDay", 1)
    add(root, "StatusDate", iso(M.EVM["status_date"], "17:00:00"))
    add(root, "CurrentDate", iso(M.EVM["status_date"], "17:00:00"))

    # --- календар 5x8
    cals = add(root, "Calendars")
    cal = add(cals, "Calendar")
    add(cal, "UID", 1)
    add(cal, "Name", "Стандартний 5x8")
    add(cal, "IsBaseline", 0)
    add(cal, "IsBaselineCalendar", 0)
    wd = add(cal, "WeekDays")
    for dt in range(1, 8):
        w = add(wd, "WeekDay")
        add(w, "DayType", dt)
        if dt in (1, 7):
            add(w, "DayWorking", 0)
        else:
            add(w, "DayWorking", 1)
            wts = add(w, "WorkingTimes")
            for a, b in (("08:00:00", "12:00:00"), ("13:00:00", "17:00:00")):
                wt = add(wts, "WorkingTime")
                add(wt, "FromTime", a)
                add(wt, "ToTime", b)

    # --- задачі
    tasks = add(root, "Tasks")
    nlinks = 0
    for r in rows:
        i = info[r["uid"]]
        k = r["kind"]
        t = add(tasks, "Task")
        add(t, "UID", r["uid"])
        add(t, "ID", r["uid"])
        add(t, "Name", r["name"])
        add(t, "Type", 1)
        add(t, "IsNull", 0)
        add(t, "WBS", r["wbs"] if r["wbs"] else "0")
        add(t, "OutlineNumber", r["wbs"] if r["wbs"] else "0")
        add(t, "OutlineLevel", r["level"])
        add(t, "Priority", 500)
        if k == "milestone":
            st = fn = iso(M.dend(i["ef"]), "17:00:00")
        else:
            st, fn = iso(M.dstart(i["es"]), "08:00:00"), iso(M.dend(i["ef"]), "17:00:00")
        add(t, "Start", st)
        add(t, "Finish", fn)
        add(t, "Duration", dur(i["d"] * P.HOURS))
        add(t, "DurationFormat", 7)
        add(t, "Work", dur(i["work"]))
        add(t, "EffortDriven", 0)
        add(t, "Estimated", 0)
        add(t, "Milestone", 1 if k == "milestone" else 0)
        add(t, "Summary", 1 if k in ("project", "summary") else 0)
        add(t, "Critical", 1 if i["crit"] else 0)
        add(t, "FixedCostAccrual", 3)
        pc = int(round(i["done"] * 100))
        add(t, "PercentComplete", pc)
        add(t, "PercentWorkComplete", pc)
        add(t, "Cost", money(i["cost"]))
        if k in ("task", "loe") and i["done"] > 0:
            add(t, "ActualStart", iso(M.dstart(i["es"]), "08:00:00"))
            if k == "task" and i["done"] >= 1:
                fe = M.FC[r["ref"]]["end"]
                add(t, "ActualFinish", iso(M.dend(fe), "17:00:00"))
                add(t, "ActualDuration", dur(M.FC[r["ref"]]["act_dur"] * P.HOURS))
            add(t, "ActualCost", money(i["ac"]))
        add(t, "ConstraintType", 0)
        add(t, "CalendarUID", -1)
        preds = P.PRED[r["ref"]] if k == "task" else (r["preds"] if k == "milestone" else [])
        for p in preds:
            pl = add(t, "PredecessorLink")
            add(pl, "PredecessorUID", by_wbs[p]["uid"])
            add(pl, "Type", 1)
            add(pl, "CrossProject", 0)
            add(pl, "LinkLag", 0)
            add(pl, "LagFormat", 7)
            nlinks += 1
        b = add(t, "Baseline")
        add(b, "Number", 0)
        add(b, "Start", st)
        add(b, "Finish", fn)
        add(b, "Duration", dur(i["d"] * P.HOURS))
        add(b, "DurationFormat", 7)
        add(b, "Work", dur(i["work"]))
        add(b, "Cost", money(i["cost"]))

    # --- ресурси
    res = add(root, "Resources")
    ruid = {}
    for n, (code, rr) in enumerate(P.RESOURCES.items(), start=1):
        ruid[code] = n
        e = add(res, "Resource")
        add(e, "UID", n)
        add(e, "ID", n)
        add(e, "Name", f"{code} {rr['position']}")
        add(e, "Type", 1)
        add(e, "IsNull", 0)
        add(e, "Initials", code)
        add(e, "Group", rr["role"])
        add(e, "MaxUnits", 1)
        add(e, "StandardRate", rr["rate"])
        add(e, "StandardRateFormat", 2)
        add(e, "CostPerUse", 0)
        add(e, "CalendarUID", 1)

    # --- призначення
    asg = add(root, "Assignments")
    n = 0
    for r in rows:
        if r["kind"] not in ("task", "loe"):
            continue
        i = info[r["uid"]]
        rcs = r.get("ref") == "0" and [(P.LOE_RESOURCE, P.LOE_SHARE)] or [(c, 1.0) for c in P.TASK[r["ref"]]["res"]]
        for code, units in rcs:
            work = i["d"] * P.HOURS * units
            cost = work * P.RESOURCES[code]["rate"]
            n += 1
            a = add(asg, "Assignment")
            add(a, "UID", n)
            add(a, "TaskUID", r["uid"])
            add(a, "ResourceUID", ruid[code])
            add(a, "PercentWorkComplete", int(round(i["done"] * 100)))
            add(a, "Cost", money(cost))
            add(a, "Start", iso(M.dstart(i["es"]), "08:00:00"))
            add(a, "Finish", iso(M.dend(i["ef"]), "17:00:00"))
            add(a, "Units", units)
            add(a, "Work", dur(work))
            b = add(a, "Baseline")
            add(b, "Number", 0)
            add(b, "Work", dur(work))
            add(b, "Cost", money(cost))
    return root, nlinks


def verify(path):
    tree = ET.parse(path)
    r = tree.getroot()
    ns = {"p": NS}
    tasks = r.findall("p:Tasks/p:Task", ns)
    res = r.findall("p:Resources/p:Resource", ns)
    asg = r.findall("p:Assignments/p:Assignment", ns)
    links = r.findall("p:Tasks/p:Task/p:PredecessorLink", ns)
    ms = [t for t in tasks if t.findtext("p:Milestone", namespaces=ns) == "1"]
    summ = [t for t in tasks if t.findtext("p:Summary", namespaces=ns) == "1" and t.findtext("p:UID", namespaces=ns) != "0"]
    works = [t for t in tasks if t.findtext("p:Milestone", namespaces=ns) == "0" and t.findtext("p:Summary", namespaces=ns) == "0"]
    uids = {t.findtext("p:UID", namespaces=ns) for t in tasks}
    assert all(l.findtext("p:PredecessorUID", namespaces=ns) in uids for l in links)
    assert len(works) == 20 and len(summ) == 5 and len(ms) == 6 and len(res) == 6, (len(works), len(summ), len(ms))
    exp_links = sum(len(v) for v in P.PRED.values()) + sum(len(m[3]) for m in M.MILESTONES)
    assert len(links) == exp_links, (len(links), exp_links)
    assert len(asg) == sum(len(t["res"]) for t in P.TASKS) + 1
    assert r.findtext("p:StartDate", namespaces=ns) == "2026-02-02T08:00:00"
    assert r.findtext("p:FinishDate", namespaces=ns).startswith("2026-02-27")
    cost = sum(int(t.findtext("p:Cost", namespaces=ns)) for t in works) / 100
    assert abs(cost - P.budget()["base"]) < 1e-6, cost
    return dict(tasks=len(tasks), works=len(works), summaries=len(summ), milestones=len(ms), resources=len(res),
                assignments=len(asg), links=len(links), cost=cost)


if __name__ == "__main__":
    root, nl = build()
    ET.indent(root, space="  ")
    OUT.parent.mkdir(exist_ok=True)
    ET.ElementTree(root).write(OUT, encoding="utf-8", xml_declaration=True)
    print("saved", OUT)
    print(verify(OUT))
