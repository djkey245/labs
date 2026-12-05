import java.util.concurrent.ThreadLocalRandom;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.concurrent.locks.ReentrantLock;

/**
 * Завдання 4. Блокування з тайм-аутом (tryLock(timeout, unit)).
 * Сценарій завдання 1 (зворотний порядок захоплення) без deadlock: при тайм-ауті - відкат
 * (звільнення вже взятого ресурсу), випадкова пауза і повтор.
 */
public class Task4TimeoutLock {
    static final AtomicInteger timeouts = new AtomicInteger();
    static final AtomicInteger retries = new AtomicInteger();
    static final AtomicInteger completed = new AtomicInteger();
    static final long T0 = System.currentTimeMillis();

    static void log(String msg) {
        System.out.printf("[%5d мс] %s: %s%n", System.currentTimeMillis() - T0, Thread.currentThread().getName(), msg);
    }

    static class TimedResource {
        final String name;
        private final ReentrantLock lock = new ReentrantLock();
        TimedResource(String name) { this.name = name; }

        boolean tryAcquire(long timeout, TimeUnit unit) throws InterruptedException {
            return lock.tryLock(timeout, unit);
        }

        void release() {
            if (lock.isHeldByCurrentThread()) lock.unlock();
        }
    }

    /** Захоплює first, потім second (з тайм-аутом); при невдачі відкат і повтор. */
    static void doTask(TimedResource first, TimedResource second) throws InterruptedException {
        int attempt = 0;
        while (true) {
            attempt++;
            if (attempt > 1) retries.incrementAndGet();
            boolean gotFirst = false, gotSecond = false;
            try {
                gotFirst = first.tryAcquire(300, TimeUnit.MILLISECONDS);
                if (!gotFirst) {
                    timeouts.incrementAndGet();
                    log("тайм-аут при захопленні " + first.name + " (спроба " + attempt + ")");
                } else {
                    log("взяв " + first.name);
                    Thread.sleep(100); // імітація роботи - тут у завданні 1 виникав deadlock
                    gotSecond = second.tryAcquire(300, TimeUnit.MILLISECONDS);
                    if (gotSecond) {
                        log("взяв " + second.name + " - виконує роботу (спроба " + attempt + ")");
                        Thread.sleep(50);
                        completed.incrementAndGet();
                        return;
                    }
                    timeouts.incrementAndGet();
                    log("тайм-аут при захопленні " + second.name + " (спроба " + attempt + "), відкат: звільняю " + first.name);
                }
            } finally {
                if (gotSecond) second.release();
                if (gotFirst) first.release();
            }
            long pause = ThreadLocalRandom.current().nextLong(50, 301);
            log("випадкова пауза " + pause + " мс перед повтором");
            Thread.sleep(pause);
        }
    }

    public static void main(String[] args) throws InterruptedException {
        TimedResource r1 = new TimedResource("resource 1");
        TimedResource r2 = new TimedResource("resource 2");
        final int TASKS = 3;
        Thread[] ts = new Thread[4];
        for (int i = 0; i < ts.length; i++) {
            boolean forward = i % 2 == 0;
            ts[i] = new Thread(() -> {
                try {
                    for (int k = 0; k < TASKS; k++) {
                        if (forward) doTask(r1, r2); else doTask(r2, r1);
                    }
                } catch (InterruptedException e) { Thread.currentThread().interrupt(); }
            }, "Worker-" + (i + 1) + (forward ? "(1->2)" : "(2->1)"));
        }
        for (Thread t : ts) t.start();
        for (Thread t : ts) t.join();
        System.out.println("Усі потоки завершилися без deadlock.");
        System.out.println("Виконано завдань: " + completed.get() + " з " + (ts.length * TASKS));
        System.out.println("Тайм-аутів: " + timeouts.get() + ", повторів: " + retries.get());
    }
}
