"""Завдання 4: уникнення deadlock: (а) єдиний порядок захоплення, (б) acquire(timeout) з відкатом."""
import random
import threading
import time

lock1 = threading.Lock()
lock2 = threading.Lock()


# ---------- (а) однаковий порядок ----------
def ordered1():
    with lock1:
        print("[а] Thread 1 has acquired lock1")
        time.sleep(1)
        with lock2:
            print("[а] Thread 1 has acquired lock2")


def ordered2():
    with lock1:
        print("[а] Thread 2 has acquired lock1")
        time.sleep(1)
        with lock2:
            print("[а] Thread 2 has acquired lock2")


def part_a():
    t0 = time.perf_counter()
    ts = [threading.Thread(target=f, daemon=True) for f in (ordered1, ordered2)]
    for t in ts:
        t.start()
    for t in ts:
        t.join(timeout=10)
    ok = not any(t.is_alive() for t in ts)
    print(f"[а] Завершено без блокування: {ok}, час {time.perf_counter() - t0:.2f} с\n")


# ---------- (б) зворотний порядок, але acquire(timeout) + back-off ----------
retries = {1: 0, 2: 0}


def backoff_worker(tid, first, second, names):
    while True:
        first.acquire()
        print(f"[б] Thread {tid} has acquired {names[0]}")
        time.sleep(1)
        if second.acquire(timeout=0.5):
            print(f"[б] Thread {tid} has acquired {names[1]}")
            second.release()
            first.release()
            print(f"[б] Thread {tid} завершив роботу, повторів: {retries[tid]}")
            return
        # не вдалося: відкат (віддаємо перший lock) і пауза з випадковою затримкою
        retries[tid] += 1
        print(f"[б] Thread {tid}: тайм-аут на {names[1]}, відкат, повтор №{retries[tid]}")
        first.release()
        time.sleep(random.uniform(0.1, 0.6))


def part_b():
    random.seed(1)
    t0 = time.perf_counter()
    ts = [
        threading.Thread(target=backoff_worker, args=(1, lock1, lock2, ("lock1", "lock2")), daemon=True),
        threading.Thread(target=backoff_worker, args=(2, lock2, lock1, ("lock2", "lock1")), daemon=True),
    ]
    for t in ts:
        t.start()
    for t in ts:
        t.join(timeout=15)
    ok = not any(t.is_alive() for t in ts)
    print(f"[б] Завершено без блокування: {ok}, час {time.perf_counter() - t0:.2f} с")
    print(f"[б] Повторів: потік 1 = {retries[1]}, потік 2 = {retries[2]}")


if __name__ == "__main__":
    part_a()
    part_b()
