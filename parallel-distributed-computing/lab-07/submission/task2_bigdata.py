"""ЛР7, завдання 2: середнє великого масиву через multiprocessing + shared_memory."""
import csv
import os
import statistics
import time
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import shared_memory

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

N = 50_000_000
_shm = None
_arr = None


def init_worker(name, n):
    """Кожен процес один раз підключається до спільної пам'яті (без копіювання даних)."""
    global _shm, _arr
    _shm = shared_memory.SharedMemory(name=name)
    _arr = np.ndarray((n,), dtype=np.float64, buffer=_shm.buf)


def partial_sum(bounds):
    lo, hi = bounds
    return float(_arr[lo:hi].sum()), hi - lo


def median_time(f, reps=5):
    ts = []
    res = None
    for _ in range(reps):
        t0 = time.perf_counter()
        res = f()
        ts.append(time.perf_counter() - t0)
    return statistics.median(ts), res


def main():
    cpu = os.cpu_count()
    print(f"os.cpu_count() = {cpu}, N = {N}")
    shm = shared_memory.SharedMemory(create=True, size=N * 8)
    arr = np.ndarray((N,), dtype=np.float64, buffer=shm.buf)
    arr[:] = np.random.default_rng(42).random(N)
    print(f"розмір масиву: {arr.nbytes / 1e6:.0f} МБ (float64)")

    t_seq, ref = median_time(lambda: arr.mean())
    print(f"послідовно arr.mean(): {t_seq:.4f} с  середнє = {ref:.12f}")
    rows = [(0, t_seq, 1.0)]
    ks = [1, 2, 4, 8, cpu]
    ks = sorted(set(ks))
    for k in ks:
        with ProcessPoolExecutor(max_workers=k, initializer=init_worker, initargs=(shm.name, N)) as ex:
            list(ex.map(partial_sum, [(0, 1)] * k))  # прогрів пулу

            def run():
                step = N // k
                bounds = [(i * step, N if i == k - 1 else (i + 1) * step) for i in range(k)]
                parts = list(ex.map(partial_sum, bounds))
                return sum(s for s, _ in parts) / sum(c for _, c in parts)  # зважене об'єднання

            t, avg = median_time(run)
        ok = np.isclose(avg, ref, rtol=1e-12, atol=0)
        print(f"k = {k:2d} частин: {t:.4f} с  середнє = {avg:.12f}  прискорення {t_seq / t:.2f}x  "
              f"збігається з arr.mean(): {ok}  (|різниця| = {abs(avg - ref):.2e})")
        assert ok
        rows.append((k, t, t_seq / t))

    with open("bigdata_chunks.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["k_chunks", "time_s", "speedup_vs_arr_mean"])
        for k, t, s in rows:
            w.writerow([k, f"{t:.5f}", f"{s:.3f}"])

    kk = [r[0] for r in rows[1:]]
    tt = [r[1] for r in rows[1:]]
    plt.figure(figsize=(7, 4.2))
    plt.plot(kk, tt, "o-", label="multiprocessing + shared_memory")
    plt.axhline(t_seq, color="r", ls="--", label="послідовно arr.mean()")
    plt.xlabel("Кількість частин / процесів k")
    plt.ylabel("Час, с")
    plt.title(f"Середнє масиву з {N:,} елементів".replace(",", " "))
    plt.xticks(kk)
    plt.grid(alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig("bigdata_chunks.png", dpi=150)
    del arr
    shm.close()
    shm.unlink()


if __name__ == "__main__":
    main()
