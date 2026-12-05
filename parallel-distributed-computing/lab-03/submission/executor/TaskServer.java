import java.io.*;
import java.net.ServerSocket;
import java.net.Socket;
import java.time.LocalTime;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

/** TCP-сервер: кожне з'єднання обробляється задачею у фіксованому пулі з 4 потоків. */
public class TaskServer {
    public static void main(String[] args) throws Exception {
        int poolSize = 4;
        ExecutorService pool = Executors.newFixedThreadPool(poolSize);
        try (ServerSocket server = new ServerSocket(5000)) {
            System.out.println("[server] TaskServer слухає порт 5000, пул = " + poolSize + " потоки");
            while (true) {
                Socket s = server.accept();
                pool.submit(() -> handle(s));
            }
        }
    }

    static void handle(Socket s) {
        try (s;
             BufferedReader in = new BufferedReader(new InputStreamReader(s.getInputStream()));
             PrintWriter out = new PrintWriter(s.getOutputStream(), true)) {
            int n = Integer.parseInt(in.readLine().trim());
            String t = Thread.currentThread().getName();
            System.out.println("[server] " + LocalTime.now() + " " + t + " почав запит n=" + n);
            Thread.sleep(500);                       // імітація роботи
            long sum = 0;
            for (int i = 1; i <= n; i++) sum += (long) i * i;
            System.out.println("[server] " + LocalTime.now() + " " + t + " завершив запит n=" + n);
            out.println("sum_squares(" + n + ")=" + sum + " [" + t + "]");
        } catch (Exception e) {
            System.out.println("[server] помилка: " + e);
        }
    }
}
