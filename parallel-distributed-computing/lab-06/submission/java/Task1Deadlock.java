import java.lang.management.ManagementFactory;
import java.lang.management.ThreadInfo;
import java.lang.management.ThreadMXBean;

/**
 * Завдання 1. Взаємне блокування (deadlock).
 * Аргумент "deadlock" - два потоки беруть ресурси у зворотному порядку; головний потік через 2 с
 * виявляє deadlock через ThreadMXBean і завершує JVM.
 * Аргумент "ordered" - обидва потоки беруть ресурси в однаковому порядку (resource1 -> resource2).
 */
public class Task1Deadlock {
    private static final Object resource1 = new Object();
    private static final Object resource2 = new Object();

    static void work(String name, Object first, Object second, String firstName, String secondName) {
        synchronized (first) {
            System.out.println(name + ": locked " + firstName);
            try { Thread.sleep(100); } catch (InterruptedException e) { }
            System.out.println(name + ": waiting for " + secondName);
            synchronized (second) {
                System.out.println(name + ": locked " + secondName);
            }
        }
        System.out.println(name + ": finished");
    }

    public static void main(String[] args) throws InterruptedException {
        boolean ordered = args.length > 0 && args[0].equals("ordered");
        System.out.println("Режим: " + (ordered ? "ordered (однаковий порядок)" : "deadlock (зворотний порядок)"));

        Thread thread1 = new Thread(() -> work("Thread 1", resource1, resource2, "resource 1", "resource 2"), "Thread-1");
        Thread thread2 = ordered
                ? new Thread(() -> work("Thread 2", resource1, resource2, "resource 1", "resource 2"), "Thread-2")
                : new Thread(() -> work("Thread 2", resource2, resource1, "resource 2", "resource 1"), "Thread-2");
        thread1.start();
        thread2.start();

        Thread.sleep(2000);
        ThreadMXBean mx = ManagementFactory.getThreadMXBean();
        long[] ids = mx.findDeadlockedThreads();
        if (ids == null) {
            thread1.join();
            thread2.join();
            System.out.println("Deadlock не виявлено, обидва потоки завершилися.");
            return;
        }
        System.out.println("ВИЯВЛЕНО DEADLOCK, потоків: " + ids.length);
        for (ThreadInfo ti : mx.getThreadInfo(ids, true, true)) {
            System.out.println("  " + ti.getThreadName() + " стан=" + ti.getThreadState()
                    + ", чекає монітор: " + ti.getLockName()
                    + ", утримує його: " + ti.getLockOwnerName());
            for (var mi : ti.getLockedMonitors()) {
                System.out.println("    тримає монітор: " + mi);
            }
        }
        System.out.println("Примусове завершення JVM (System.exit).");
        System.exit(1);
    }
}
