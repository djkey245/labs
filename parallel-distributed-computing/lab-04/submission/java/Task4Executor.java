import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.*;

public class Task4Executor {
    static final int LIMIT = 4_000_000;
    static final int PARTS = 8;

    static boolean isPrime(int n) {
        if (n < 2) return false;
        for (int i = 2; (long) i * i <= n; i++) {
            if (n % i == 0) return false;
        }
        return true;
    }

    static long sumPrimes(int from, int to) { // [from, to)
        long s = 0;
        for (int i = from; i < to; i++) if (isPrime(i)) s += i;
        return s;
    }

    static List<Callable<Long>> makeTasks() {
        List<Callable<Long>> tasks = new ArrayList<>();
        int step = LIMIT / PARTS;
        for (int p = 0; p < PARTS; p++) {
            final int from = p * step;
            final int to = (p == PARTS - 1) ? LIMIT : from + step;
            tasks.add(() -> {
                long r = sumPrimes(from, to);
                System.out.println("  [" + Thread.currentThread().getName() + "] діапазон [" + from + ", " + to + ") -> " + r);
                return r;
            });
        }
        return tasks;
    }

    public static void main(String[] args) throws Exception {
        System.out.println("Сума простих чисел у [0, " + LIMIT + "), частин: " + PARTS
                + ", доступних ядер: " + Runtime.getRuntime().availableProcessors());

        // прогрів JIT
        sumPrimes(0, 200_000);

        long t0 = System.nanoTime();
        long seq = sumPrimes(0, LIMIT);
        double tSeq = (System.nanoTime() - t0) / 1e6;
        System.out.printf("Послідовно: сума = %d, час = %.1f мс%n", seq, tSeq);

        // submit + Future.get
        ExecutorService pool = Executors.newFixedThreadPool(4);
        t0 = System.nanoTime();
        List<Future<Long>> futures = new ArrayList<>();
        for (Callable<Long> c : makeTasks()) futures.add(pool.submit(c));
        long sum1 = 0;
        for (Future<Long> f : futures) sum1 += f.get();
        double tSubmit = (System.nanoTime() - t0) / 1e6;
        System.out.printf("submit + Future.get (пул 4): сума = %d, час = %.1f мс%n", sum1, tSubmit);

        // invokeAll
        t0 = System.nanoTime();
        List<Future<Long>> all = pool.invokeAll(makeTasks());
        long sum2 = 0;
        for (Future<Long> f : all) sum2 += f.get();
        double tAll = (System.nanoTime() - t0) / 1e6;
        System.out.printf("invokeAll (пул 4): сума = %d, час = %.1f мс%n", sum2, tAll);

        pool.shutdown();
        boolean ok = pool.awaitTermination(10, TimeUnit.SECONDS);
        System.out.println("awaitTermination: " + ok + ", isTerminated = " + pool.isTerminated());

        System.out.printf("Прискорення (submit): %.2f, (invokeAll): %.2f%n", tSeq / tSubmit, tSeq / tAll);
        System.out.println("Результати збігаються: " + (seq == sum1 && sum1 == sum2));

        // ExecutorService із прикладу методички: 5 задач, пул з 3 потоків
        System.out.println("Приклад методички: 5 задач, пул з 3 потоків");
        ExecutorService demo = Executors.newFixedThreadPool(3);
        for (int i = 0; i < 5; i++) {
            final int id = i;
            demo.submit(() -> {
                System.out.println("  Executing task " + id + " in thread " + Thread.currentThread().getName());
                try { Thread.sleep(500); } catch (InterruptedException e) { Thread.currentThread().interrupt(); }
            });
        }
        demo.shutdown();
        demo.awaitTermination(10, TimeUnit.SECONDS);
        System.out.println("Усі задачі виконано");
    }
}
