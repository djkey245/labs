public class Task1Runnable implements Runnable {
    private final int iterations;

    public Task1Runnable(int iterations) {
        this.iterations = iterations;
    }

    @Override
    public void run() {
        for (int i = 0; i < iterations; i++) {
            System.out.println(Thread.currentThread().getName() + " : " + i);
            try {
                Thread.sleep(300); // імітація роботи
            } catch (InterruptedException e) {
                Thread.currentThread().interrupt();
                return;
            }
        }
        System.out.println(Thread.currentThread().getName() + " завершив роботу");
    }

    public static void main(String[] args) throws InterruptedException {
        int n = 4;
        Thread[] threads = new Thread[n];
        for (int k = 0; k < n; k++) {
            threads[k] = new Thread(new Task1Runnable(5), "Thread " + (k + 1));
        }
        for (Thread t : threads) {
            t.start();
            Thread.sleep(50); // невеликий зсув, щоб було видно чергування
        }
        for (Thread t : threads) {
            t.join();
        }
        System.out.println("Усі потоки завершено");
    }
}
