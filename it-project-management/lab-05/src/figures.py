"""Рисунки ЛР5: Гант з фазами/віхами MSF, Гант baseline vs факт, діаграма Ішікави. Вихід — lab-05/src/out/."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon

import plan_model as M
P = M.P
OUT = Path(__file__).resolve().parent / "out"
OUT.mkdir(exist_ok=True)
STATUS = M.SD


def _cut(s, n=46):
    return s if len(s) <= n else s[:n - 1] + "…"


def _axes_weeks(ax, n):
    ax.set_xlim(0, n + 1.5)
    ax.set_xticks(range(0, n + 1))
    ax.set_xticklabels([str(i) for i in range(0, n + 1)], fontsize=8)
    for w in range(5, n, 5):
        ax.axvline(w, color="black", lw=1.0, alpha=0.6)
    ax.grid(axis="x", linestyle=":", alpha=0.5)
    sec = ax.secondary_xaxis("top")
    k = n // 5
    sec.set_xticks([2.5 + 5 * i for i in range(k)])
    sec.set_xticklabels([f"Тиждень {i + 1}\n{P.workday(5 * i + 1):%d.%m}–{P.workday(5 * i + 5):%d.%m}" for i in range(k)], fontsize=8)
    sec.tick_params(length=0)


def gantt_msf():
    rows = M.rows()[1:]
    n = P.PROJECT_DAYS
    fig, ax = plt.subplots(figsize=(10.5, 0.33 * len(rows) + 1.8))
    ymax = len(rows)
    for i, r in enumerate(rows):
        y = ymax - 1 - i
        k = r["kind"]
        if k == "loe":
            ax.barh(y, n, height=0.5, color="#d0d3d8", edgecolor="#6b6f76", hatch="//")
            ax.text(n + 0.1, y, "R1 25%", va="center", fontsize=7)
            lab, bold = f"0  {_cut(r['name'])}", False
        elif k == "summary":
            ch = [x for x in M.rows() if x["kind"] == "task" and x["ref"].split(".")[0] == r["phase"]]
            es = min(M.T[c["ref"]]["ES"] for c in ch)
            ef = max(M.T[c["ref"]]["EF"] for c in ch)
            ax.barh(y, ef - es, left=es, height=0.3, color="black")
            for x0, sgn in ((es, 1), (ef, -1)):
                ax.add_patch(Polygon([(x0, y - 0.15), (x0 + sgn * 0.3, y - 0.15), (x0, y - 0.45)], color="black"))
            lab, bold = f"{r['wbs']}  {r['name']}", True
        elif k == "task":
            t = M.T[r["ref"]]
            ax.barh(y, t["EF"] - t["ES"], left=t["ES"], height=0.55, color=P.RED if t["critical"] else P.BLUE,
                    edgecolor="black", lw=0.5)
            ax.text(t["EF"] + 0.1, y, ", ".join(P.TASK[r["ref"]]["res"]), va="center", fontsize=7, color="#333")
            lab, bold = f"{r['wbs']}  {_cut(r['name'])}", t["critical"]
        else:
            ef = max(M.T[p]["EF"] for p in r["preds"])
            ax.scatter([ef], [y], marker="D", s=70, color="#f2c200", edgecolor="black", zorder=5)
            ax.text(ef + 0.35, y, f"{P.workday(ef):%d.%m}", va="center", fontsize=7)
            lab, bold = f"{r['wbs']}  {_cut(r['name'].replace('Віха MSF: ', '◆ '), 50)}", False
        ax.text(-0.15, y, lab, va="center", ha="right", fontsize=7.5, fontweight="bold" if bold else "normal")
    # ітерації розробки
    for it in M.ITERATIONS:
        es = min(M.T[t]["ES"] for t in it["tasks"])
        ef = max(M.T[t]["EF"] for t in it["tasks"])
        ax.axvspan(es, ef, color="#f28e2b" if it["n"] == 1 else "#59a14f", alpha=0.10)
        ax.text((es + ef) / 2, ymax - 0.35, f"Ітерація {it['n']}", ha="center", fontsize=8, color="#444")
    ax.set_ylim(-0.7, ymax)
    ax.set_yticks([])
    _axes_weeks(ax, n)
    ax.set_xlabel(f"Робочі дні від старту (02.02.2026 – {P.fmt_date(P.workday(n))})", fontsize=9)
    ax.legend(handles=[Rectangle((0, 0), 1, 1, color=P.RED), Rectangle((0, 0), 1, 1, color=P.BLUE),
                       Rectangle((0, 0), 1, 1, color="black"), plt.Line2D([], [], marker="D", ls="", color="#f2c200", mec="black")],
              labels=["Критична робота", "Некритична робота", "Підсумкова задача фази", "Віха MSF"],
              loc="upper center", fontsize=7.5, bbox_to_anchor=(0.5, -0.05), ncol=4, frameon=False)
    ax.set_title("Детальний план-графік «Бібліотека» за фазами MSF (за даними Library_project.xml)", fontsize=10, pad=32)
    fig.savefig(OUT / "gantt_msf.png", dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def gantt_baseline_fact():
    tasks = P.TASKS
    n = 22
    fig, ax = plt.subplots(figsize=(10.5, 0.52 * len(tasks) + 1.9))
    ymax = len(tasks)
    for i, t in enumerate(tasks):
        tid = t["id"]
        y = ymax - 1 - i
        b = M.T[tid]
        ax.barh(y + 0.19, b["EF"] - b["ES"], left=b["ES"], height=0.3, color="#b8bcc2", edgecolor="#555", lw=0.5)
        f = M.FC[tid]
        done = M.pct_done(tid)
        if done > 0:  # фактично виконане до дати статусу
            fin = min(f["end"], STATUS) if done < 1 else f["end"]
            ax.barh(y - 0.19, fin - f["start"], left=f["start"], height=0.3, color="#59a14f", edgecolor="black", lw=0.5)
            if done < 1 and f["end"] > STATUS:
                ax.barh(y - 0.19, f["end"] - STATUS, left=STATUS, height=0.3, color="white", edgecolor="#f28e2b",
                        hatch="///", lw=0.8)
        else:
            ax.barh(y - 0.19, f["end"] - f["start"], left=f["start"], height=0.3, color="white", edgecolor="#f28e2b",
                    hatch="///", lw=0.8)
        pc = f"{done * 100:.0f}%"
        ax.text(max(f["end"], b["EF"]) + 0.15, y, pc, va="center", fontsize=7.5)
        ax.text(-0.15, y, f"{tid}  {_cut(t['name'], 40)}", va="center", ha="right", fontsize=8)
    ax.axvline(STATUS, color=P.RED, ls="--", lw=1.4)
    ax.text(STATUS + 0.1, ymax - 0.3, f"Статус: {P.fmt_date(P.workday(STATUS))}", color=P.RED, fontsize=8, va="bottom")
    ax.axvline(20, color="#444", ls=":", lw=1.2)
    ax.text(19.9, ymax - 0.3, "20 дн. (база)", fontsize=7, va="bottom", ha="right")
    ax.axvline(M.FC_DUR, color="#f28e2b", ls=":", lw=1.2)
    ax.text(M.FC_DUR + 0.1, ymax - 0.3, f"{M.FC_DUR:g} дн. (прогноз)", fontsize=7, va="bottom", color="#f28e2b")
    ax.set_ylim(-0.7, ymax)
    ax.set_yticks([])
    _axes_weeks(ax, 20)
    ax.set_xlim(0, n + 3)
    ax.set_xlabel("Робочі дні від старту (межі днів)", fontsize=9)
    ax.legend(handles=[Rectangle((0, 0), 1, 1, color="#b8bcc2"), Rectangle((0, 0), 1, 1, color="#59a14f"),
                       Rectangle((0, 0), 1, 1, fill=False, hatch="///", edgecolor="#f28e2b")],
              labels=["Базовий план (baseline)", "Фактично виконано", "Прогноз решти"],
              loc="lower left", bbox_to_anchor=(0, -0.07), ncol=3, fontsize=8, frameon=False)
    ax.set_title("Базовий і фактичний план на дату статусу (день 10, 13.02.2026)", fontsize=10, pad=32)
    fig.savefig(OUT / "gantt_baseline_fact.png", dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)


CAUSES = {
    "Люди": ["Відсутність/хвороба R3 (K3)", "Перевантаження ключових виконавців", "Недостатній досвід з УДК/ББК"],
    "Методи": ["Немає code review", "Пізнє тестування", "Немає процедури змін (K1)"],
    "Вимоги": ["Нечіткі та змінні вимоги (K1)", "Неузгоджені критерії приймання", "Недооцінка пошуку (K2)"],
    "Інструменти": ["Немає CI та автотестів", "Немає трекера дефектів", "Слабкі індекси пошуку в СУБД"],
    "Середовище": ["Затримка сервера/доступів (K6)", "Різні dev- і prod-середовища", "Проблеми імпорту каталогу (K5)"],
    "Вимірювання": ["Немає метрики покриття вимог", "Не рахується щільність дефектів", "SPI/CPI не відстежуються"],
}


def ishikawa():
    fig, ax = plt.subplots(figsize=(13, 6.8))
    ax.set_xlim(-1.8, 17)
    ax.set_ylim(-4, 4)
    ax.axis("off")
    ax.annotate("", xy=(13.4, 0), xytext=(-1.0, 0), arrowprops=dict(arrowstyle="-|>", lw=2.5, color="#222"))
    ax.add_patch(Rectangle((13.4, -0.8), 3.3, 1.6, fc="#fdecea", ec=P.RED, lw=1.8))
    ax.text(15.05, 0, "Низька якість\nІС «Бібліотека»", ha="center", va="center", fontsize=11, fontweight="bold")
    names = list(CAUSES)
    xs = [4.8, 9.0, 13.2]
    for idx, nm in enumerate(names):
        up = idx < 3
        xb = xs[idx % 3]           # точка на хребті
        xt = xb - 1.5              # зовнішній кінець кістки
        yt = 3.3 if up else -3.3
        ax.plot([xt, xb], [yt, 0], color="#333", lw=2)
        ax.add_patch(Rectangle((xt - 1.25, yt + (0.05 if up else -0.65)), 2.5, 0.6, fc="#dbe7f3", ec="black"))
        ax.text(xt, yt + (0.35 if up else -0.35), nm, ha="center", va="center", fontsize=10, fontweight="bold")
        for j, c in enumerate(CAUSES[nm]):
            f = (j + 1) / 4.0          # частка від зовнішнього кінця до хребта
            yy = yt * (1 - f) * 0.92 + (0 if False else 0)
            yy = yt * (1 - f)
            xx = xt + (xb - xt) * f
            ax.plot([xx - 0.35, xx], [yy, yy], color="#555", lw=1)
            ax.text(xx - 0.4, yy, c, ha="right", va="center", fontsize=7.2)
    fig.savefig(OUT / "ishikawa.png", dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    gantt_msf()
    gantt_baseline_fact()
    ishikawa()
    print("ok", sorted(p.name for p in OUT.glob("*.png")))
