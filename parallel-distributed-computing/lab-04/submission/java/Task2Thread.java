public class Task2Thread extends Thread {
    private final int iterations;

    public Task2Thread(int iterations) {
        this.iterations = iterations;
    }

    @Override
    public void run() {
        for (int i = 0; i < iterations; i++) {
            System.out.println(getName() + " (prio=" + getPriority() + ") : " + i);
            try {
                Thread.sleep(300);
            } catch (InterruptedException e) {
                System.out.println(getName() + " перервано під час sleep, коректне завершення");
                return;
            }
        }
        System.out.println(getName() + " завершив роботу");
    }

    public static void main(String[] args) throws InterruptedException {
        Task2Thread t1 = new Task2Thread(5);
        Task2Thread t2 = new Task2Thread(5);
        Task2Thread t3 = new Task2Thread(20); // буде перервано

        t1.setName("Worker-A");
        t2.setName("Worker-B");
        t3.setName("Worker-C");
        t1.setPriority(Thread.MAX_PRIORITY);
        t2.setPriority(Thread.MIN_PRIORITY);

        System.out.println("До start():  " + t1.getName() + " state=" + t1.getState() + ", isAlive=" + t1.isAlive());
        t1.start();
        t2.start();
        t3.start();
        System.out.println("Після start(): " + t1.getName() + " state=" + t1.getState() + ", isAlive=" + t1.isAlive());

        Thread.sleep(700);
        System.out.println("Під час sleep: " + t3.getName() + " state=" + t3.getState());
        System.out.println("Викликаємо interrupt() для " + t3.getName());
        t3.interrupt();

        t1.join();
        t2.join();
        t3.join();
        System.out.println("Після join(): " + t1.getName() + " state=" + t1.getState() + ", isAlive=" + t1.isAlive());
        System.out.println("Після join(): " + t3.getName() + " state=" + t3.getState() + ", isAlive=" + t3.isAlive());
    }
}
