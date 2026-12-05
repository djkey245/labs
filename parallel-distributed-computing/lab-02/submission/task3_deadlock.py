"""Завдання 3: взаємне блокування (deadlock) з виявленням і завершенням програми."""
import threading
import time

lock1 = threading.Lock()
lock2 = threading.Lock()


def thread1():
    with lock1:
        print("Thread 1 has acquired lock1")
        time.sleep(1)  # імітація роботи
        print("Thread 1 чекає на lock2...")
        with lock2:
            print("Thread 1 has acquired lock2")


def thread2():
    with lock2:
        print("Thread 2 has acquired lock2")
        time.sleep(1)
        print("Thread 2 чекає на lock1...")
        with lock1:
            print("Thread 2 has acquired lock1")


if __name__ == "__main__":
    t1 = threading.Thread(target=thread1, daemon=True)
    t2 = threading.Thread(target=thread2, daemon=True)
    t1.start()
    t2.start()
    t1.join(timeout=3)
    t2.join(timeout=3)
    if t1.is_alive() and t2.is_alive():
        print("DEADLOCK виявлено: обидва потоки чекають один на одного понад 3 с")
        print(f"Стан: lock1.locked() = {lock1.locked()}, lock2.locked() = {lock2.locked()}")
        print(f"Thread 1 alive = {t1.is_alive()}, Thread 2 alive = {t2.is_alive()}")
        print("Програма примусово завершується (потоки daemon).")
    else:
        print("Взаємного блокування не сталося.")
