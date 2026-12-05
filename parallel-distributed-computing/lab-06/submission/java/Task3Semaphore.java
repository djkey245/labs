import java.util.concurrent.Semaphore;
import java.util.concurrent.atomic.AtomicInteger;

/** Завдання 3. Пул з'єднань на Semaphore(3): 10 клієнтів, лічильник одночасно активних. */
public class Task3Semaphore {
    static final int PERMITS = 3;
    static final long T0 = System.currentTimeMillis();

    static class ConnectionPool {
        private final Semaphore semaphore = new Semaphore(PERMITS);
        private final AtomicInteger active = new AtomicInteger();
        private final AtomicInteger max = new AtomicInteger();

        void use(int clientId) throws InterruptedException {
            System.out.printf("[%5d мс] Клієнт %d чекає з'єднання%n", System.currentTimeMillis() - T0, clientId);
            semaphore.acquire();
            try {
                int now = active.incrementAndGet();
                max.accumulateAndGet(now, Math::max);
                System.out.printf("[%5d мс] Клієнт %d ВХІД   (одночасно: %d)%n", System.currentTimeMillis() - T0, clientId, now);
                Thread.sleep(1000); // імітація роботи
            } finally {
                int now = active.decrementAndGet();
                System.out.printf("[%5d мс] Клієнт %d ВИХІД  (одночасно: %d)%n", System.currentTimeMillis() - T0, clientId, now);
                semaphore.release();
            }
        }

        int getMax() { return max.get(); }
    }

    public static void main(String[] args) throws InterruptedException {
        ConnectionPool pool = new ConnectionPool();
        Thread[] ts = new Thread[10];
        for (int i = 0; i < 10; i++) {
            final int id = i;
            ts[i] = new Thread(() -> {
                try { pool.use(id); } catch (InterruptedException e) { Thread.currentThread().interrupt(); }
            });
            ts[i].start();
        }
        for (Thread t : ts) t.join();
        System.out.println("Максимум одночасних з'єднань: " + pool.getMax() + " (ліміт " + PERMITS + ")");
        System.out.println(pool.getMax() == PERMITS ? "OK: max == 3" : "УВАГА: max != 3");
    }
}
