import java.util.Arrays;
import java.util.Random;
import java.util.concurrent.ForkJoinPool;
import java.util.concurrent.RecursiveAction;

/** Алгоритми сортування: послідовний, наївний паралельний, оптимізований паралельний QuickSort. */
public class QuickSorts {
    static final int INSERTION_LIMIT = 16;

    // ---------- розбиття Ломуто (як у методичці)
    static int partitionLomuto(int[] a, int left, int right) {
        int pivot = a[right], i = left - 1;
        for (int j = left; j < right; j++) if (a[j] <= pivot) { i++; swap(a, i, j); }
        swap(a, i + 1, right);
        return i + 1;
    }

    static void swap(int[] a, int i, int j) { int t = a[i]; a[i] = a[j]; a[j] = t; }

    // ---------- послідовний QuickSort (Ломуто, опорний = останній) - еталон для (а)
    static void seqNaive(int[] a, int l, int r) {
        if (l < r) { int p = partitionLomuto(a, l, r); seqNaive(a, l, p - 1); seqNaive(a, p + 1, r); }
    }

    // ---------- (а) наївний паралельний: fork на кожному рівні, без порога
    static class NaiveSort extends RecursiveAction {
        final int[] a; final int l, r;
        NaiveSort(int[] a, int l, int r) { this.a = a; this.l = l; this.r = r; }
        @Override protected void compute() {
            if (l >= r) return;
            int p = partitionLomuto(a, l, r);
            invokeAll(new NaiveSort(a, l, p - 1), new NaiveSort(a, p + 1, r));
        }
    }

    // ---------- (б) оптимізований: медіана трьох + поріг + вставки + fork лише меншої частини
    static int medianOfThree(int[] a, int l, int r) {
        int m = (l + r) >>> 1;
        if (a[m] < a[l]) swap(a, m, l);
        if (a[r] < a[l]) swap(a, r, l);
        if (a[r] < a[m]) swap(a, r, m);
        return a[m];
    }

    /** Розбиття Хоара (стійке до дублікатів). Повертає j: [l..j] <= pivot <= [j+1..r]. */
    static int partitionHoare(int[] a, int l, int r) {
        int pivot = medianOfThree(a, l, r);
        int i = l - 1, j = r + 1;
        while (true) {
            do { i++; } while (a[i] < pivot);
            do { j--; } while (a[j] > pivot);
            if (i >= j) return j;
            swap(a, i, j);
        }
    }

    static void insertion(int[] a, int l, int r) {
        for (int i = l + 1; i <= r; i++) {
            int v = a[i], j = i - 1;
            while (j >= l && a[j] > v) { a[j + 1] = a[j]; j--; }
            a[j + 1] = v;
        }
    }

    /** Послідовний оптимізований (той самий алгоритм без fork) - еталон для (б). */
    static void seqOpt(int[] a, int l, int r) {
        while (r - l + 1 > INSERTION_LIMIT) {
            int p = partitionHoare(a, l, r);
            if (p - l < r - p) { seqOpt(a, l, p); l = p + 1; } else { seqOpt(a, p + 1, r); r = p; }
        }
        insertion(a, l, r);
    }

    static class OptSort extends RecursiveAction {
        final int[] a; final int l, r, threshold;
        OptSort(int[] a, int l, int r, int threshold) { this.a = a; this.l = l; this.r = r; this.threshold = threshold; }
        @Override protected void compute() {
            if (r - l + 1 <= threshold) { seqOpt(a, l, r); return; }   // нижче порогу - без паралелізму
            int p = partitionHoare(a, l, r);
            OptSort left = new OptSort(a, l, p, threshold);
            OptSort right = new OptSort(a, p + 1, r, threshold);
            invokeAll(left, right);
        }
    }

    /** Поріг: n / (8*p), але не менше 8192. */
    static int thresholdFor(int n, int p) { return Math.max(8192, n / (8 * p)); }

    static boolean isSorted(int[] a) {
        for (int i = 1; i < a.length; i++) if (a[i - 1] > a[i]) return false;
        return true;
    }

    static int[] randomArray(int n, long seed) {
        Random r = new Random(seed);
        int[] a = new int[n];
        for (int i = 0; i < n; i++) a[i] = r.nextInt();
        return a;
    }

    // ---------- демо Завдання 2
    public static void main(String[] args) {
        int procs = Runtime.getRuntime().availableProcessors();
        System.out.println("availableProcessors = " + procs);
        int[] small = {7, 2, 1, 6, 8, 5, 3, 4};
        new ForkJoinPool(procs).invoke(new OptSort(small, 0, small.length - 1, 4));
        System.out.println("Приклад методички після OptSort: " + Arrays.toString(small));

        ForkJoinPool pool = new ForkJoinPool(procs);
        // прогрів
        for (int i = 0; i < 3; i++) {
            pool.invoke(new OptSort(randomArray(1_000_000, i), 0, 999_999, thresholdFor(1_000_000, procs)));
            pool.invoke(new NaiveSort(randomArray(100_000, i), 0, 99_999));
        }
        System.out.printf("%n%-10s %-22s %-12s %-12s%n", "n", "алгоритм", "час, мс", "відсортовано");
        for (int n : new int[]{100_000, 1_000_000, 10_000_000}) {
            int[] base = randomArray(n, 12345);
            int th = thresholdFor(n, procs);
            report(n, "Arrays.sort", base, a -> Arrays.sort(a));
            report(n, "seq Lomuto", base, a -> seqNaive(a, 0, a.length - 1));
            report(n, "seq optimized", base, a -> seqOpt(a, 0, a.length - 1));
            report(n, "FJ naive", base, a -> pool.invoke(new NaiveSort(a, 0, a.length - 1)));
            report(n, "FJ optimized(th=" + th + ")", base, a -> pool.invoke(new OptSort(a, 0, a.length - 1, th)));
            report(n, "Arrays.parallelSort", base, a -> pool.submit(() -> Arrays.parallelSort(a)).join());
        }
        pool.shutdown();
    }

    static void report(int n, String name, int[] base, java.util.function.Consumer<int[]> sorter) {
        int[] a = base.clone();
        long t = System.nanoTime();
        sorter.accept(a);
        double ms = (System.nanoTime() - t) / 1e6;
        System.out.printf("%-10d %-22s %-12.1f %-12s%n", n, name, ms, isSorted(a) ? "так" : "НІ");
    }
}
