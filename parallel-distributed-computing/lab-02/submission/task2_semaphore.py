"""Завдання 2: Semaphore(3), 10 потоків, лічильник активних і таймлайн."""
import random
import threading
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

LIMIT = 3
N_THREADS = 10

semaphore = threading.Semaphore(LIMIT)
stat_lock = threading.Lock()
active = 0
max_active = 0
events = {}  # thread_id -> (start, end)
t_start = 0.0


def access_resource(thread_id, duration):
    global active, max_active
    with semaphore:
        with stat_lock:
            active += 1
            max_active = max(max_active, active)
            now = time.perf_counter() - t_start
            cur = active
        entered = now
        print(f"[{entered:5.2f} с] Thread {thread_id} has accessed the resource (активних: {cur})")
        time.sleep(duration)
        with stat_lock:
            left = time.perf_counter() - t_start
            active -= 1
            cur = active
        print(f"[{left:5.2f} с] Thread {thread_id} releases the resource (активних: {cur})")
        events[thread_id] = (entered, left)


if __name__ == "__main__":
    random.seed(42)
    durations = [random.uniform(1, 3) for _ in range(N_THREADS)]
    t_start = time.perf_counter()
    threads = [threading.Thread(target=access_resource, args=(i, durations[i]))
               for i in range(N_THREADS)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    total = time.perf_counter() - t_start
    print(f"\nМаксимум одночасно активних потоків: {max_active} (ліміт семафора {LIMIT})")
    print(f"Загальний час: {total:.2f} с")
    assert max_active == LIMIT, "Порушено обмеження семафора!"
    print("Перевірка max_active == 3: OK")

    fig, ax = plt.subplots(figsize=(9, 4.5))
    for tid in range(N_THREADS):
        s, e = events[tid]
        ax.barh(tid, e - s, left=s, color="tab:blue", edgecolor="black")
    ax.set_yticks(range(N_THREADS))
    ax.set_yticklabels([f"Потік {i}" for i in range(N_THREADS)])
    ax.invert_yaxis()
    ax.set_xlabel("Час від старту, с")
    ax.set_title("Таймлайн доступу до ресурсу (Semaphore(3))")
    ax.grid(axis="x", alpha=0.3)
    fig.tight_layout()
    fig.savefig("semaphore_timeline.png", dpi=150)
    print("Графік збережено: semaphore_timeline.png")
