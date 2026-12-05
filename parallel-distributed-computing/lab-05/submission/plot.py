"""Графіки за results.csv: time_vs_size.png, speedup.png. Запуск: python plot.py (з папки submission)."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

D = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(D / "results.csv", encoding="utf-8")))
for r in rows:
    r["size"] = int(r["size"]); r["threads"] = int(r["threads"])
    r["t"] = float(r["median_ms"]); r["s"] = float(r["speedup"])
maxp = max(r["threads"] for r in rows)

fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
for a, task, title in ((ax[0], "sum", "Сума елементів"), (ax[1], "quicksort", "QuickSort")):
    series = {}
    for r in rows:
        if r["task"] != task:
            continue
        if r["mode"] in ("seq", "seq_opt", "arrays_sort"):
            key = {"seq": "послідовно", "seq_opt": "послідовний QuickSort", "arrays_sort": "Arrays.sort"}[r["mode"]]
        elif r["threads"] == maxp:
            key = {"forkjoin": f"Fork/Join, p={maxp}", "forkjoin_opt": f"Fork/Join QuickSort, p={maxp}",
                   "parallelSort": f"Arrays.parallelSort, p={maxp}"}[r["mode"]]
        else:
            continue
        series.setdefault(key, []).append((r["size"], r["t"]))
    for k, v in series.items():
        v.sort()
        a.plot(*zip(*v), marker="o", label=k)
    a.set_xscale("log"); a.set_yscale("log")
    a.set_xlabel("Розмір масиву n"); a.set_ylabel("Час (медіана), мс"); a.set_title(title)
    a.grid(True, which="both", alpha=.3); a.legend(fontsize=8)
fig.tight_layout(); fig.savefig(D / "time_vs_size.png", dpi=150); plt.close(fig)

fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
for a, task, modes, title in ((ax[0], "sum", ["forkjoin"], "Сума елементів"),
                              (ax[1], "quicksort", ["forkjoin_opt", "parallelSort"], "QuickSort")):
    sizes = sorted({r["size"] for r in rows if r["task"] == task})
    for mode in modes:
        for n in sizes:
            pts = sorted((r["threads"], r["s"]) for r in rows if r["task"] == task and r["mode"] == mode and r["size"] == n)
            a.plot(*zip(*pts), marker="o", label=f"{mode}, n={n:.0e}")
    ps = sorted({r["threads"] for r in rows})
    a.plot(ps, ps, "k--", label="ідеальне S = p")
    a.set_xticks(ps); a.set_xlabel("Потоків ForkJoinPool"); a.set_ylabel("Прискорення S = T_seq / T_p")
    a.set_title(title); a.grid(True, alpha=.3); a.legend(fontsize=7)
fig.tight_layout(); fig.savefig(D / "speedup.png", dpi=150); plt.close(fig)
print("plots saved")
