"""ЛР7, завдання 3: MapReduce — підрахунок слів (Pool + Counter + functools.reduce)."""
import csv
import os
import random
import statistics
import time
from collections import Counter
from functools import reduce
from multiprocessing import Pool

N_WORDS = 2_000_000


def map_function(chunk):
    return Counter(chunk)


def merge(a, b):
    a.update(b)
    return a


def make_text(seed=42):
    rng = random.Random(seed)
    vocab = [f"word{i:03d}" for i in range(200)]
    weights = [1 / (i + 1) for i in range(200)]  # закон Ципфа: частоти різні
    return rng.choices(vocab, weights=weights, k=N_WORDS)


def split(words, k):
    step = -(-len(words) // k)
    return [words[i:i + step] for i in range(0, len(words), step)]


def median_time(f, reps=3):
    ts = []
    res = None
    for _ in range(reps):
        t0 = time.perf_counter()
        res = f()
        ts.append(time.perf_counter() - t0)
    return statistics.median(ts), res


def main():
    cpu = os.cpu_count()
    words = make_text()
    print(f"os.cpu_count() = {cpu}; слів: {len(words)}; унікальних: {len(set(words))}")
    t_seq, ref = median_time(lambda: Counter(words))
    print(f"послідовний Counter: {t_seq:.3f} с")
    rows = [("sequential", 1, t_seq, 1.0)]
    last = None
    with Pool(cpu) as pool:
        pool.map(map_function, [["a"]] * cpu)  # прогрів
        for k in sorted({2, 4, cpu, 2 * cpu}):
            def run():
                parts = pool.map(map_function, split(words, k))            # map
                return reduce(merge, parts, Counter())                      # reduce
            t, res = median_time(run)
            assert res == ref
            print(f"MapReduce, {k:2d} чанків ({cpu} процесів): {t:.3f} с  прискорення {t_seq / t:.2f}x  "
                  f"результат збігається: {res == ref}")
            rows.append(("mapreduce", k, t, t_seq / t))
            last = res
    print("\nТоп-10 слів:")
    for w, c in last.most_common(10):
        print(f"  {w}: {c}")
    with open("mapreduce.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["mode", "chunks", "time_s", "speedup"])
        for r in rows:
            w.writerow([r[0], r[1], f"{r[2]:.4f}", f"{r[3]:.3f}"])


if __name__ == "__main__":
    main()
