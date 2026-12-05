import java.util.Random;
import java.util.concurrent.ForkJoinPool;
import java.util.concurrent.RecursiveTask;

/** Завдання 1: розбиття задачі на підзадачі (Fork/Join). Сума елементів великого масиву + Фібоначчі з порогом. */
public class Task1Decomposition {

    /** Сума діапазону [lo, hi) розбиттям навпіл, доки довжина > threshold. */
    static class SumTask extends RecursiveTask<Long> {
        private final int[] a;
        private final int lo, hi, threshold;

        SumTask(int[] a, int lo, int hi, int threshold) {
            this.a = a; this.lo = lo; this.hi = hi; this.threshold = threshold;
        }

        @Override
        protected Long compute() {
            if (hi - lo <= threshold) {
                long s = 0;
                for (int i = lo; i < hi; i++) s += a[i];
                return s;
            }
            int mid = (lo + hi) >>> 1;
            SumTask left = new SumTask(a, lo, mid, threshold);
            SumTask right = new SumTask(a, mid, hi, threshold);
            left.fork();                       // ліва половина - в чергу пулу
            long r = right.compute();          // права - у поточному потоці
            return left.join() + r;
        }
    }

    /** Числа Фібоначчі за методичкою, але на Fork/Join і з порогом (нижче - послідовна рекурсія). */
    static class FibTask extends RecursiveTask<Long> {
        private final int n, threshold;

        FibTask(int n, int threshold) { this.n = n; this.threshold = threshold; }

        @Override
        protected Long compute() {
            if (n <= threshold) return fibSeq(n);
            FibTask f1 = new FibTask(n - 1, threshold);
            f1.fork();
            long r2 = new FibTask(n - 2, threshold).compute();
            return f1.join() + r2;
        }
    }

    static long fibSeq(int n) { return n <= 1 ? n : fibSeq(n - 1) + fibSeq(n - 2); }

    static long seqSum(int[] a) {
        long s = 0;
        for (int v : a) s += v;
        return s;
    }

    public static void main(String[] args) {
        int n = 50_000_000;
        int procs = Runtime.getRuntime().availableProcessors();
        System.out.println("availableProcessors = " + procs);
        int[] a = new int[n];
        Random rnd = new Random(42);
        for (int i = 0; i < n; i++) a[i] = rnd.nextInt(1000);

        // прогрів
        ForkJoinPool pool = new ForkJoinPool(procs);
        for (int i = 0; i < 3; i++) { seqSum(a); pool.invoke(new SumTask(a, 0, n, 1_000_000)); }

        long t0 = System.nanoTime();
        long seq = seqSum(a);
        double tSeq = (System.nanoTime() - t0) / 1e6;
        System.out.printf("Послідовна сума: %d, %.1f мс%n", seq, tSeq);

        System.out.println("\nСума 5*10^7 елементів, Fork/Join (потоків = " + procs + "), різні THRESHOLD:");
        System.out.printf("%-12s %-12s %-14s %-10s%n", "THRESHOLD", "час, мс", "сума", "збіг");
        for (int th : new int[]{10, 1_000, 100_000, 1_000_000, 10_000_000, n}) {
            // для найменшого порогу підзадач ~5*10^6 - це демонстрація накладних витрат
            long best = Long.MAX_VALUE; long res = 0;
            for (int rep = 0; rep < 3; rep++) {
                long s = System.nanoTime();
                res = pool.invoke(new SumTask(a, 0, n, th));
                best = Math.min(best, System.nanoTime() - s);
            }
            System.out.printf("%-12d %-12.1f %-14d %-10s%n", th, best / 1e6, res, res == seq ? "так" : "НІ");
        }
        pool.shutdown();

        System.out.println("\nФібоначчі(40) на Fork/Join, різні пороги (нижче порогу - послідовна рекурсія):");
        ForkJoinPool p2 = new ForkJoinPool(procs);
        long fseq0 = System.nanoTime();
        long fs = fibSeq(40);
        System.out.printf("Послідовно: fib(40) = %d, %.1f мс%n", fs, (System.nanoTime() - fseq0) / 1e6);
        for (int th : new int[]{2, 10, 20, 30}) {
            long s = System.nanoTime();
            long r = p2.invoke(new FibTask(40, th));
            System.out.printf("threshold=%-3d fib(40) = %d, %.1f мс, збіг: %s%n", th, r, (System.nanoTime() - s) / 1e6, r == fs ? "так" : "НІ");
        }
        p2.shutdown();
    }
}
