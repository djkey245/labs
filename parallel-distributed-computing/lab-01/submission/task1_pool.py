"""ЛР1, завдання 1: квадрати чисел від 1 до N через multiprocessing.Pool.

Використання: python task1_pool.py [N]   (за замовчуванням N = 10)
"""
import multiprocessing
import os
import sys


def square(n):
    # Повертаємо і результат, і PID процесу-виконавця, щоб бачити розподіл роботи
    return n * n, os.getpid()


if __name__ == "__main__":
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    print("Логічних ядер (os.cpu_count()):", os.cpu_count())
    print("PID головного процесу:", os.getpid())
    with multiprocessing.Pool() as pool:
        pairs = pool.map(square, range(1, N + 1))
    results = [r for r, _ in pairs]
    print("Squares of numbers :", results)

    print("\nРозподіл між процесами (перші 10 елементів):")
    for n, (r, pid) in zip(range(1, min(N, 10) + 1), pairs):
        print(f"  {n:>2}^2 = {r:<4} обчислено процесом PID {pid}")
    pids = sorted({pid for _, pid in pairs})
    print(f"Задіяно різних процесів-виконавців: {len(pids)} -> {pids}")
    print("(для малого N Pool.map віддає всі елементи одному чанку; нижче — спроба з chunksize=1)")

    with multiprocessing.Pool() as pool:
        pairs = pool.map(square, range(1, N + 1), chunksize=1)
    from collections import Counter
    cnt = Counter(pid for _, pid in pairs)
    print(f"\nPool.map(chunksize=1): задіяно процесів {len(cnt)}, елементів на процес:")
    for pid, c in sorted(cnt.items()):
        print(f"  PID {pid}: {c}")
