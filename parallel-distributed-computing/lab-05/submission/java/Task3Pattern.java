import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.*;

/** Завдання 3: патерн Master-Worker (+ Producer-Consumer) на BlockingQueue з poison pill. */
public class Task3Pattern {
    record Task(int id, int n) {}
    record Result(int taskId, long value, String worker) {}

    static final Task POISON = new Task(-1, 0);

    static long sumOfSquares(int n) {
        long s = 0;
        for (int i = 1; i <= n; i++) s += (long) i * i;
        return s;
    }

    public static void main(String[] args) throws Exception {
        final int workersCount = 4, tasksCount = 12;
        BlockingQueue<Task> tasks = new LinkedBlockingQueue<>();
        BlockingQueue<Result> results = new LinkedBlockingQueue<>();

        // ---- Workers
        List<Thread> workers = new ArrayList<>();
        for (int w = 0; w < workersCount; w++) {
            Thread t = new Thread(() -> {
                String name = Thread.currentThread().getName();
                try {
                    while (true) {
                        Task task = tasks.take();
                        if (task == POISON) {                     // отруйна пілюля - завершення
                            System.out.println(name + ": отримав poison pill, завершення");
                            break;
                        }
                        long v = sumOfSquares(task.n());
                        Thread.sleep(50);                         // імітація роботи
                        results.put(new Result(task.id(), v, name));
                    }
                } catch (InterruptedException e) {
                    Thread.currentThread().interrupt();
                }
            }, "worker-" + w);
            workers.add(t);
            t.start();
        }

        // ---- Master: роздає задачі, потім по одній пілюлі на кожного worker
        for (int i = 0; i < tasksCount; i++) {
            tasks.put(new Task(i, 1_000 * (i + 1)));
            System.out.println("master: поставив задачу " + i + " (n=" + 1_000 * (i + 1) + ")");
        }
        for (int w = 0; w < workersCount; w++) tasks.put(POISON);

        // ---- Master збирає результати
        long[] byTask = new long[tasksCount];
        for (int i = 0; i < tasksCount; i++) {
            Result r = results.take();
            byTask[r.taskId()] = r.value();
            System.out.println("master: результат задачі " + r.taskId() + " = " + r.value() + " (" + r.worker() + ")");
        }
        for (Thread t : workers) t.join();

        boolean ok = true;
        for (int i = 0; i < tasksCount; i++) ok &= byTask[i] == sumOfSquares(1_000 * (i + 1));
        System.out.println("Перевірка проти послідовного обчислення: " + (ok ? "усі результати вірні" : "ПОМИЛКА"));

        // ---- Producer-Consumer (обмежена черга, ємність 3)
        System.out.println("\n--- Producer-Consumer (черга ємністю 3) ---");
        BlockingQueue<Integer> buf = new ArrayBlockingQueue<>(3);
        final int END = -1;
        Thread producer = new Thread(() -> {
            try {
                for (int i = 1; i <= 8; i++) { buf.put(i); System.out.println("producer: поклав " + i + " (в черзі " + buf.size() + ")"); }
                buf.put(END);
            } catch (InterruptedException e) { Thread.currentThread().interrupt(); }
        }, "producer");
        Thread consumer = new Thread(() -> {
            try {
                int sum = 0;
                while (true) {
                    int v = buf.take();
                    if (v == END) break;
                    Thread.sleep(30);                             // споживач повільніший - producer блокується на put
                    sum += v;
                    System.out.println("consumer: взяв " + v);
                }
                System.out.println("consumer: сума = " + sum + " (очікується 36)");
            } catch (InterruptedException e) { Thread.currentThread().interrupt(); }
        }, "consumer");
        producer.start(); consumer.start();
        producer.join(); consumer.join();
    }
}
