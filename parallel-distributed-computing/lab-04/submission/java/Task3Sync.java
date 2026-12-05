import java.util.concurrent.atomic.AtomicInteger;

public class Task3Sync {
    static final int THREADS = 4;
    static final int N = 100_000;

    static class UnsafeCounter {
        int count = 0;
        void increment() { count++; }
    }

    static class SyncCounter {
        private int count = 0;
        synchronized void increment() { count++; }
        synchronized int get() { return count; }
    }

    interface Inc { void inc(); }

    static long run(Inc inc) throws InterruptedException {
        Thread[] ts = new Thread[THREADS];
        long start = System.nanoTime();
        for (int i = 0; i < THREADS; i++) {
            ts[i] = new Thread(() -> {
                for (int j = 0; j < N; j++) inc.inc();
            });
            ts[i].start();
        }
        for (Thread t : ts) t.join();
        return System.nanoTime() - start;
    }

    public static void main(String[] args) throws InterruptedException {
        int expected = THREADS * N;
        System.out.println("Потоків: " + THREADS + ", інкрементів на потік: " + N + ", очікується: " + expected);
        System.out.println("Варіант                 Результат   Втрачено   Час, мс");

        UnsafeCounter u = new UnsafeCounter();
        long t1 = run(u::increment);
        System.out.printf("Без synchronized   %12d %10d %9.2f%n", u.count, expected - u.count, t1 / 1e6);

        SyncCounter s = new SyncCounter();
        long t2 = run(s::increment);
        System.out.printf("synchronized       %12d %10d %9.2f%n", s.get(), expected - s.get(), t2 / 1e6);

        AtomicInteger a = new AtomicInteger();
        long t3 = run(a::incrementAndGet);
        System.out.printf("AtomicInteger      %12d %10d %9.2f%n", a.get(), expected - a.get(), t3 / 1e6);

        // повторні запуски небезпечного лічильника — показує недетермінованість
        System.out.print("Ще 5 запусків без synchronized:");
        for (int k = 0; k < 5; k++) {
            UnsafeCounter x = new UnsafeCounter();
            run(x::increment);
            System.out.print(" " + x.count);
        }
        System.out.println();
    }
}
