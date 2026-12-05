import java.util.Locale;
import java.util.SplittableRandom;
import java.util.concurrent.locks.ReentrantLock;

/**
 * Завдання 2. Спільний ресурс - банк із кількох рахунків (deposit / withdraw / transfer).
 * Чотири реалізації: без синхронізації, synchronized, ReentrantLock, ReentrantLock(fair).
 * Інваріант: сума всіх рахунків = початкова + внесено - знято.
 */
public class Task2Lock {
    static final int ACCOUNTS = 4;
    static final long INITIAL = 1_000_000L;
    static final int THREADS = 8;
    static final int OPS_PER_THREAD = 200_000;

    interface Bank {
        void deposit(int acc, long amount);
        boolean withdraw(int acc, long amount);
        void transfer(int from, int to, long amount);
        long total();
        String name();
    }

    /** Без синхронізації - гонка даних. */
    static class UnsafeBank implements Bank {
        final long[] bal = new long[ACCOUNTS];
        UnsafeBank() { java.util.Arrays.fill(bal, INITIAL); }
        public void deposit(int a, long x) { bal[a] += x; }
        public boolean withdraw(int a, long x) {
            if (bal[a] >= x) { bal[a] -= x; return true; }
            return false;
        }
        public void transfer(int f, int t, long x) {
            if (bal[f] >= x) { bal[f] -= x; bal[t] += x; }
        }
        public long total() { long s = 0; for (long b : bal) s += b; return s; }
        public String name() { return "без синхронізації"; }
    }

    /** synchronized на об'єктах-рахунках; transfer бере монітори у порядку зростання індексу. */
    static class SyncBank implements Bank {
        final long[] bal = new long[ACCOUNTS];
        final Object[] mon = new Object[ACCOUNTS];
        SyncBank() {
            java.util.Arrays.fill(bal, INITIAL);
            for (int i = 0; i < ACCOUNTS; i++) mon[i] = new Object();
        }
        public void deposit(int a, long x) { synchronized (mon[a]) { bal[a] += x; } }
        public boolean withdraw(int a, long x) {
            synchronized (mon[a]) {
                if (bal[a] >= x) { bal[a] -= x; return true; }
                return false;
            }
        }
        public void transfer(int f, int t, long x) {
            if (f == t) return;
            int lo = Math.min(f, t), hi = Math.max(f, t);
            synchronized (mon[lo]) {
                synchronized (mon[hi]) {
                    if (bal[f] >= x) { bal[f] -= x; bal[t] += x; }
                }
            }
        }
        public long total() {
            long s = 0;
            for (int i = 0; i < ACCOUNTS; i++) synchronized (mon[i]) { s += bal[i]; }
            return s;
        }
        public String name() { return "synchronized"; }
    }

    /** ReentrantLock на кожен рахунок (lock/unlock у finally), упорядковане захоплення в transfer. */
    static class LockBank implements Bank {
        final long[] bal = new long[ACCOUNTS];
        final ReentrantLock[] locks = new ReentrantLock[ACCOUNTS];
        final String label;
        LockBank(boolean fair) {
            label = fair ? "ReentrantLock(fair=true)" : "ReentrantLock";
            java.util.Arrays.fill(bal, INITIAL);
            for (int i = 0; i < ACCOUNTS; i++) locks[i] = new ReentrantLock(fair);
        }
        public void deposit(int a, long x) {
            locks[a].lock();
            try { bal[a] += x; } finally { locks[a].unlock(); }
        }
        public boolean withdraw(int a, long x) {
            locks[a].lock();
            try {
                if (bal[a] >= x) { bal[a] -= x; return true; }
                return false;
            } finally { locks[a].unlock(); }
        }
        public void transfer(int f, int t, long x) {
            if (f == t) return;
            int lo = Math.min(f, t), hi = Math.max(f, t);
            locks[lo].lock();
            try {
                locks[hi].lock();
                try {
                    if (bal[f] >= x) { bal[f] -= x; bal[t] += x; }
                } finally { locks[hi].unlock(); }
            } finally { locks[lo].unlock(); }
        }
        public long total() {
            long s = 0;
            for (int i = 0; i < ACCOUNTS; i++) {
                locks[i].lock();
                try { s += bal[i]; } finally { locks[i].unlock(); }
            }
            return s;
        }
        public String name() { return label; }
    }

    static final class Result {
        double ms; long expected; long actual;
    }

    static Result run(Bank bank) throws InterruptedException {
        long[] deposited = new long[THREADS];
        long[] withdrawn = new long[THREADS];
        Thread[] ts = new Thread[THREADS];
        for (int i = 0; i < THREADS; i++) {
            final int id = i;
            ts[i] = new Thread(() -> {
                SplittableRandom rnd = new SplittableRandom(1000 + id);
                long dep = 0, wd = 0;
                for (int k = 0; k < OPS_PER_THREAD; k++) {
                    int op = rnd.nextInt(3);
                    int a = rnd.nextInt(ACCOUNTS);
                    long amt = 1 + rnd.nextInt(100);
                    if (op == 0) { bank.deposit(a, amt); dep += amt; }
                    else if (op == 1) { if (bank.withdraw(a, amt)) wd += amt; }
                    else { bank.transfer(a, rnd.nextInt(ACCOUNTS), amt); }
                }
                deposited[id] = dep;
                withdrawn[id] = wd;
            });
        }
        long t0 = System.nanoTime();
        for (Thread t : ts) t.start();
        for (Thread t : ts) t.join();
        Result r = new Result();
        r.ms = (System.nanoTime() - t0) / 1e6;
        long exp = INITIAL * ACCOUNTS;
        for (int i = 0; i < THREADS; i++) exp += deposited[i] - withdrawn[i];
        r.expected = exp;
        r.actual = bank.total();
        return r;
    }

    public static void main(String[] args) throws InterruptedException {
        Locale.setDefault(Locale.US);
        System.out.println("Рахунків: " + ACCOUNTS + ", потоків: " + THREADS + ", операцій на потік: " + OPS_PER_THREAD
                + ", ядер: " + Runtime.getRuntime().availableProcessors());
        // прогрів JIT
        for (int w = 0; w < 2; w++) {
            run(new SyncBank()); run(new LockBank(false)); run(new LockBank(true)); run(new UnsafeBank());
        }
        final int REPEATS = 5;
        System.out.println();
        System.out.printf("%-26s %12s %16s %16s %s%n", "Варіант", "час, мс", "очікувана сума", "фактична сума", "інваріант (найгірший запуск з 5)");
        StringBuilder csv = new StringBuilder("variant,avg_ms,min_ms,max_ms,invariant_ok_runs,runs\n");
        for (int v = 0; v < 4; v++) {
            double sum = 0, min = Double.MAX_VALUE, max = 0;
            int ok = 0;
            Result last = null, worst = null;
            String name = null;
            for (int r = 0; r < REPEATS; r++) {
                Bank b = switch (v) {
                    case 0 -> new UnsafeBank();
                    case 1 -> new SyncBank();
                    case 2 -> new LockBank(false);
                    default -> new LockBank(true);
                };
                name = b.name();
                last = run(b);
                sum += last.ms; min = Math.min(min, last.ms); max = Math.max(max, last.ms);
                if (last.expected == last.actual) ok++;
                if (worst == null || Math.abs(last.expected - last.actual) > Math.abs(worst.expected - worst.actual)) worst = last;
            }
            System.out.printf("%-26s %12.1f %16d %16d %s (%d/%d запусків коректні)%n", name, sum / REPEATS,
                    worst.expected, worst.actual, worst.expected == worst.actual ? "OK" : "ПОРУШЕНО", ok, REPEATS);
            csv.append(String.format("%s,%.1f,%.1f,%.1f,%d,%d%n", name, sum / REPEATS, min, max, ok, REPEATS));
        }
        try {
            java.nio.file.Files.writeString(java.nio.file.Path.of("output/task2_timing.csv"), csv.toString());
        } catch (java.io.IOException e) {
            System.out.println("CSV не записано: " + e);
        }
    }
}
