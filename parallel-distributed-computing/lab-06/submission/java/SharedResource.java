import java.util.concurrent.locks.Lock;
import java.util.concurrent.locks.ReentrantLock;

/** Приклад з методички: лічильник під ReentrantLock (10 потоків x 1000 інкрементів). */
public class SharedResource {
    private int counter = 0;
    private final Lock lock = new ReentrantLock();

    public void increment() {
        lock.lock();
        try {
            counter++;
        } finally {
            lock.unlock();
        }
    }

    public int getCounter() {
        return counter;
    }

    public static void main(String[] args) throws InterruptedException {
        SharedResource resource = new SharedResource();
        Thread[] threads = new Thread[10];
        for (int i = 0; i < 10; i++) {
            threads[i] = new Thread(() -> {
                for (int j = 0; j < 1000; j++) {
                    resource.increment();
                }
            });
            threads[i].start();
        }
        for (Thread thread : threads) {
            thread.join();
        }
        System.out.println("Final counter value: " + resource.getCounter());
    }
}
