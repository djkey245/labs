"""Завдання 1: м'ютекс (Lock) проти відсутності синхронізації."""
import threading
import time

N_THREADS = 4
N_ITER = 100000

shared_locked = 0
shared_unsafe = 0
lock = threading.Lock()


def increment_locked():
    global shared_locked
    for _ in range(N_ITER):
        with lock:  # захоплення м'ютекса
            tmp = shared_locked
            time.sleep(0)  # явна точка передачі керування
            shared_locked = tmp + 1


def increment_unsafe():
    global shared_unsafe
    for _ in range(N_ITER):
        tmp = shared_unsafe        # read
        time.sleep(0)              # можливе перемикання потоку між read і write
        shared_unsafe = tmp + 1    # modify-write


def run(target):
    threads = [threading.Thread(target=target) for _ in range(N_THREADS)]
    t0 = time.perf_counter()
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    return time.perf_counter() - t0


if __name__ == "__main__":
    expected = N_THREADS * N_ITER
    print(f"Потоків: {N_THREADS}, ітерацій на потік: {N_ITER}")
    print(f"Очікуване значення: {expected}")
    el = run(increment_locked)
    print(f"З Lock:    {shared_locked}  (час {el:.3f} с)")
    eu = run(increment_unsafe)
    print(f"Без Lock:  {shared_unsafe}  (час {eu:.3f} с)")
    print(f"Втрачено оновлень без Lock: {expected - shared_unsafe} "
          f"({(expected - shared_unsafe) / expected * 100:.1f}%)")
