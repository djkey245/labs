"""ЛР7, завдання 1: паралельне обчислення чисел Фібоначчі (процеси проти потоків)."""
import csv
import os
import statistics
import time
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor


def fib(n):
    if n <= 1:
        return n
    return fib(n - 1) + fib(n - 2)


def split_args(n, depth):
    """Розкладає fib(n) на 2^depth доданків fib(k): fib(n) = fib(n-1) + fib(n-2) рекурсивно."""
    args = [n]
    for _ in range(depth):
        nxt = []
        for a in args:
            if a <= 1:
                nxt.append(a)
            else:
                nxt += [a - 1, a - 2]
        args = nxt
    return args


def timed(f, reps=3):
    ts = []
    res = None
    for _ in range(reps):
        t0 = time.perf_counter()
        res = f()
        ts.append(time.perf_counter() - t0)
    return statistics.median(ts), res


def main():
    cpu = os.cpu_count()
    rows = []
    print(f"os.cpu_count() = {cpu}")

    # (а) список n = 30..34
    ns = [30, 31, 32, 33, 34]
    t_seq, ref = timed(lambda: [fib(n) for n in ns])
    print("\n(а) fib для n =", ns)
    print(f"послідовно:            {t_seq:.3f} с  {ref}")
    rows.append(["a_list", "sequential", 1, t_seq, 1.0])
    with ProcessPoolExecutor(max_workers=cpu) as ex:
        list(ex.map(fib, [1] * cpu))  # прогрів пулу (spawn)
        t, res = timed(lambda: list(ex.map(fib, ns)))
    assert res == ref
    print(f"ProcessPoolExecutor({cpu}): {t:.3f} с  прискорення {t_seq / t:.2f}x")
    rows.append(["a_list", "process_pool", cpu, t, t_seq / t])
    with ThreadPoolExecutor(max_workers=cpu) as ex:
        t, res = timed(lambda: list(ex.map(fib, ns)))
    assert res == ref
    print(f"ThreadPoolExecutor({cpu}):  {t:.3f} с  прискорення {t_seq / t:.2f}x  (GIL)")
    rows.append(["a_list", "thread_pool", cpu, t, t_seq / t])

    # (б) одне fib(N) розбите на підзадачі
    N = 35
    t_seq1, ref1 = timed(lambda: fib(N))
    print(f"\n(б) одне fib({N}) = {ref1}")
    print(f"послідовно: {t_seq1:.3f} с")
    rows.append(["b_split", "sequential", 1, t_seq1, 1.0])
    with ProcessPoolExecutor(max_workers=cpu) as ex:
        list(ex.map(fib, [1] * cpu))
        for depth in (1, 2, 3, 4):
            parts = split_args(N, depth)
            t, res = timed(lambda: sum(ex.map(fib, parts)))
            assert res == ref1
            print(f"розбиття на {len(parts):2d} підзадач (глибина {depth}): {t:.3f} с  "
                  f"прискорення {t_seq1 / t:.2f}x  аргументи {sorted(set(parts), reverse=True)}")
            rows.append(["b_split", f"processes_{len(parts)}_tasks", len(parts), t, t_seq1 / t])
    with ThreadPoolExecutor(max_workers=cpu) as ex:
        parts = split_args(N, 2)
        t, res = timed(lambda: sum(ex.map(fib, parts)))
    assert res == ref1
    print(f"потоки, 4 підзадачі: {t:.3f} с  прискорення {t_seq1 / t:.2f}x  (GIL)")
    rows.append(["b_split", "threads_4_tasks", 4, t, t_seq1 / t])

    with open("task1_fib.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["experiment", "mode", "workers_or_tasks", "time_s", "speedup"])
        for r in rows:
            w.writerow([r[0], r[1], r[2], f"{r[3]:.4f}", f"{r[4]:.3f}"])


if __name__ == "__main__":
    main()
