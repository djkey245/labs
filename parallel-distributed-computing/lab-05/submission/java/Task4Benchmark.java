import java.io.PrintWriter;
import java.util.Arrays;
import java.util.Random;
import java.util.concurrent.ForkJoinPool;

/** Завдання 4: вимірювання продуктивності. Прогрів JVM, медіана замірів, запис у results.csv.
 *  Малі задачі (n <= 10^6, час < 1 мс) дуже чутливі до шуму планувальника, тому для них
 *  робимо більше прогрівів і замірів (20 / 31), для великих — 5 / 7. */
public class Task4Benchmark {
    static int WARMUP = 5, REPS = 7;

    /** Кількість прогрівів і замірів залежно від розміру задачі. */
    static void repsFor(int n) { if (n <= 1_000_000) { WARMUP = 20; REPS = 31; } else { WARMUP = 5; REPS = 7; } }

    interface Job { void run(); }

    static double median(double[] x) { double[] c = x.clone(); Arrays.sort(c); return c[c.length / 2]; }

    /** Прогрів + медіана (мс). Підготовка (setup) в час не входить. */
    static double measure(Runnable setup, Job job) {
        for (int i = 0; i < WARMUP; i++) { setup.run(); job.run(); }
        double[] t = new double[REPS];
        for (int i = 0; i < REPS; i++) {
            setup.run();
            long s = System.nanoTime();
            job.run();
            t[i] = (System.nanoTime() - s) / 1e6;
        }
        return median(t);
    }

    public static void main(String[] args) throws Exception {
        int cpus = Runtime.getRuntime().availableProcessors();
        int[] threads = {1, 2, 4, 5, 8};
        System.out.println("availableProcessors = " + cpus + "; рівні потоків: " + Arrays.toString(threads));
        ForkJoinPool[] pools = new ForkJoinPool[threads.length];
        for (int i = 0; i < threads.length; i++) pools[i] = new ForkJoinPool(threads[i]);

        try (PrintWriter csv = new PrintWriter("results.csv", "UTF-8")) {
            csv.println("task,size,mode,threads,median_ms,speedup");

            // ---------------- Сума
            for (int n : new int[]{1_000_000, 10_000_000, 50_000_000}) {
                repsFor(n);
                int[] a = new int[n];
                Random rnd = new Random(42);
                for (int i = 0; i < n; i++) a[i] = rnd.nextInt(1000);
                long[] sink = new long[1];
                long expected = Task1Decomposition.seqSum(a);
                double seq = measure(() -> {}, () -> sink[0] = Task1Decomposition.seqSum(a));
                if (sink[0] != expected) throw new IllegalStateException("seq sum");
                csv.printf("sum,%d,seq,1,%.3f,1.000%n", n, seq);
                System.out.printf("sum n=%d seq %.2f мс%n", n, seq);
                for (int k = 0; k < threads.length; k++) {
                    int p = threads[k]; ForkJoinPool pool = pools[k];
                    int th = Math.max(10_000, n / (8 * p));
                    double par = measure(() -> {}, () -> sink[0] = pool.invoke(new Task1Decomposition.SumTask(a, 0, n, th)));
                    if (sink[0] != expected) throw new IllegalStateException("par sum");
                    csv.printf("sum,%d,forkjoin,%d,%.3f,%.3f%n", n, p, par, seq / par);
                    System.out.printf("sum n=%d FJ p=%d %.2f мс  S=%.2f%n", n, p, par, seq / par);
                }
            }

            // ---------------- QuickSort
            for (int n : new int[]{100_000, 1_000_000, 10_000_000}) {
                repsFor(n);
                int[] base = QuickSorts.randomArray(n, 12345);
                int[] ref = base.clone(); Arrays.sort(ref);
                int[][] cur = new int[1][];
                Runnable setup = () -> cur[0] = base.clone();
                Runnable check = () -> { if (!Arrays.equals(cur[0], ref)) throw new IllegalStateException("not sorted"); };

                double seq = measure(setup, () -> QuickSorts.seqOpt(cur[0], 0, n - 1));
                check.run();
                csv.printf("quicksort,%d,seq_opt,1,%.3f,1.000%n", n, seq);
                double js = measure(setup, () -> Arrays.sort(cur[0]));
                csv.printf("quicksort,%d,arrays_sort,1,%.3f,%.3f%n", n, js, seq / js);
                System.out.printf("sort n=%d seq_opt %.2f мс, Arrays.sort %.2f мс%n", n, seq, js);
                for (int k = 0; k < threads.length; k++) {
                    int p = threads[k]; ForkJoinPool pool = pools[k];
                    int th = QuickSorts.thresholdFor(n, p);
                    double par = measure(setup, () -> pool.invoke(new QuickSorts.OptSort(cur[0], 0, n - 1, th)));
                    check.run();
                    csv.printf("quicksort,%d,forkjoin_opt,%d,%.3f,%.3f%n", n, p, par, seq / par);
                    double ps = measure(setup, () -> pool.submit(() -> Arrays.parallelSort(cur[0])).join());
                    check.run();
                    csv.printf("quicksort,%d,parallelSort,%d,%.3f,%.3f%n", n, p, ps, seq / ps);
                    System.out.printf("sort n=%d p=%d FJ-opt %.2f мс (S=%.2f), parallelSort %.2f мс (S=%.2f)%n", n, p, par, seq / par, ps, seq / ps);
                }
            }
        }
        for (ForkJoinPool p : pools) p.shutdown();
        System.out.println("results.csv записано");
    }
}
