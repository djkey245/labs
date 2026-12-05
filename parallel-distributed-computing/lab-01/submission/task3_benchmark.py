"""ЛР1, завдання 3: порівняння продуктивності послідовного й паралельного виконання.

(а) легка функція square: seq vs Pool.map для N = 1e4..1e7 (chunksize за замовчуванням і N//(4*cpu));
(б) CPU-важка функція: час для p = 1, 2, 4, 8, cpu_count процесів, прискорення S = T1/Tp, ефективність E = S/p.
Кожен замір повторюється REPEATS разів, береться медіана. Створення Pool входить у час паралельного запуску.
Результати: perf.csv, perf_light.png, perf_speedup.png.
"""
import csv
import sys
import multiprocessing
import os
import statistics
import time

REPEATS = 3
CPU = os.cpu_count()
SIZES = [10**4, 10**5, 10**6, 10**7]
HEAVY_TASKS = 80          # кількість елементів для важкої задачі
HEAVY_K = 2_000_000       # довжина внутрішнього циклу
PROCS = sorted({1, 2, 4, 8, CPU})


def square(x):
    return x * x


def sequential_square(n):
    return [square(i) for i in range(1, n + 1)]


def heavy(k):
    """Сума квадратів 0..k-1 у чистому Python (CPU-bound)."""
    s = 0
    for i in range(k):
        s += i * i
    return s


def make_plots(light, speed):
    """Будує perf_light.png і perf_speedup.png."""
    # ---------------- графіки (matplotlib імпортується тут, щоб не сповільнювати старт дочірніх процесів)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(9, 5))
    xs = range(len(light))
    wd = 0.27
    ax.bar([x - wd for x in xs], [r[1] for r in light], wd, label="Послідовно")
    ax.bar(list(xs), [r[2] for r in light], wd, label="Pool.map (chunksize за замовч.)")
    ax.bar([x + wd for x in xs], [r[3] for r in light], wd, label="Pool.map (chunksize=N/(4·cpu))")
    ax.set_xticks(list(xs))
    ax.set_xticklabels([f"{r[0]:.0e}" for r in light])
    ax.set_yscale("log")
    ax.set_xlabel("N")
    ax.set_ylabel("Час, с (логарифмічна шкала)")
    ax.set_title("Легка функція square: послідовно vs паралельно")
    ax.legend()
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig("perf_light.png", dpi=150)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(8, 5))
    ps = [r[0] for r in speed]
    ax.plot(ps, [r[2] for r in speed], "o-", label="З урахуванням запуску Pool")
    ax.plot(ps, [r[5] for r in speed], "s-", label="Pool уже запущено")
    ax.plot(ps, ps, "--", color="gray", label="Ідеальне S = p")
    LBL = dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.9)
    for r in speed[1:]:
        ax.annotate(f"{r[2]:.2f}", (r[0], r[2]), textcoords="offset points", xytext=(10, -18), ha="left", color="tab:blue", bbox=LBL)
        ax.annotate(f"{r[5]:.2f}", (r[0], r[5]), textcoords="offset points", xytext=(-10, 10), ha="right", color="tab:orange", bbox=LBL)
    ax.set_xlabel("Кількість процесів p")
    ax.set_ylabel("Прискорення S = T1/Tp")
    ax.set_title("CPU-важка задача: прискорення")
    ax.set_xticks(ps)
    ax.legend()
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig("perf_speedup.png", dpi=150)
    plt.close(fig)


def load_csv(path="perf.csv"):
    """Відновлює light/speed із perf.csv (режим --plot-only, без повторних замірів)."""
    light, heavy = {}, {}
    with open(path, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            n, p, t = int(r["N_or_tasks"]), int(r["procs"]), float(r["time_s"])
            if r["experiment"] == "light":
                light.setdefault(n, {})[r["mode"]] = t
            else:
                heavy.setdefault(p, {})[r["mode"]] = (t, float(r["speedup"]), float(r["efficiency"]))
    light = [(n, d["sequential"], d["pool_default_chunksize"], d["pool_chunksize_N/(4*cpu)"]) for n, d in sorted(light.items())]
    t1 = heavy[1]["sequential"][0]
    speed = [(1, t1, 1.0, 1.0, t1, 1.0, 1.0)]
    for p in sorted(k for k in heavy if k != 1):
        speed.append((p, *heavy[p]["pool_incl_startup"], *heavy[p]["pool_warm"]))
    return light, speed


def timeit(fn):
    times = []
    for _ in range(REPEATS):
        t0 = time.perf_counter()
        fn()
        times.append(time.perf_counter() - t0)
    return statistics.median(times), times


def par_map(func, data, procs, chunksize):
    with multiprocessing.Pool(procs) as pool:
        return pool.map(func, data, chunksize)


if __name__ == "__main__" and "--plot-only" in sys.argv:
    make_plots(*load_csv())
    print("Графіки перебудовано з perf.csv")
elif __name__ == "__main__":
    print(f"os.cpu_count() = {CPU}, повторів = {REPEATS} (медіана)")
    rows = []

    # ---------------- (а) легка функція
    print("\n(а) Легка функція square")
    print(f"{'N':>10} {'seq, c':>9} {'par default, c':>15} {'par chunk, c':>13} {'chunk':>9}")
    light = []
    for n in SIZES:
        chunk = max(1, n // (4 * CPU))
        t_seq, _ = timeit(lambda: sequential_square(n))
        t_def, _ = timeit(lambda: par_map(square, range(1, n + 1), CPU, None))
        t_chk, _ = timeit(lambda: par_map(square, range(1, n + 1), CPU, chunk))
        light.append((n, t_seq, t_def, t_chk))
        print(f"{n:>10} {t_seq:>9.4f} {t_def:>15.4f} {t_chk:>13.4f} {chunk:>9}")
        rows += [["light", n, "sequential", 1, "", t_seq, "", ""],
                 ["light", n, "pool_default_chunksize", CPU, "default", t_def, "", ""],
                 ["light", n, "pool_chunksize_N/(4*cpu)", CPU, chunk, t_chk, "", ""]]

    # ---------------- (б) важка функція
    print(f"\n(б) CPU-важка функція: {HEAVY_TASKS} елементів, heavy({HEAVY_K})")
    data = [HEAVY_K] * HEAVY_TASKS
    t1, _ = timeit(lambda: [heavy(k) for k in data])
    print(f"{'p':>3} {'T(з запуском Pool), c':>22} {'S':>6} {'E':>6} {'T(Pool вже запущено), c':>24} {'S':>6} {'E':>6}")
    print(f"{1:>3} {t1:>22.4f} {1.0:>6.2f} {1.0:>6.2f} {t1:>24.4f} {1.0:>6.2f} {1.0:>6.2f}   (послідовно, без Pool)")
    rows.append(["heavy", HEAVY_TASKS, "sequential", 1, "", t1, 1.0, 1.0])
    speed = [(1, t1, 1.0, 1.0, t1, 1.0, 1.0)]
    for p in PROCS:
        if p == 1:
            continue
        tp, _ = timeit(lambda: par_map(heavy, data, p, 1))
        # те саме, але Pool створений заздалегідь і «прогрітий» — вимірюється лише сама робота
        with multiprocessing.Pool(p) as pool:
            pool.map(heavy, [10] * p, 1)
            tw, _ = timeit(lambda: pool.map(heavy, data, 1))
        s, e, sw, ew = t1 / tp, t1 / tp / p, t1 / tw, t1 / tw / p
        speed.append((p, tp, s, e, tw, sw, ew))
        print(f"{p:>3} {tp:>22.4f} {s:>6.2f} {e:>6.2f} {tw:>24.4f} {sw:>6.2f} {ew:>6.2f}")
        rows.append(["heavy", HEAVY_TASKS, "pool_incl_startup", p, 1, tp, s, e])
        rows.append(["heavy", HEAVY_TASKS, "pool_warm", p, 1, tw, sw, ew])

    with open("perf.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["experiment", "N_or_tasks", "mode", "procs", "chunksize", "time_s", "speedup", "efficiency"])
        for r in rows:
            w.writerow([f"{x:.6f}" if isinstance(x, float) else x for x in r])

    make_plots(light, speed)
    print("\nЗбережено: perf.csv, perf_light.png, perf_speedup.png")
