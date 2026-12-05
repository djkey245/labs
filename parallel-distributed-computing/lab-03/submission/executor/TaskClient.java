import java.io.*;
import java.net.Socket;
import java.util.*;
import java.util.concurrent.*;

/** Клієнт: 10 паралельних запитів (власний пул з 10 потоків), вимірює загальний час. */
public class TaskClient {
    public static void main(String[] args) throws Exception {
        String host = args.length > 0 ? args[0] : "localhost";
        int requests = 10;
        ExecutorService pool = Executors.newFixedThreadPool(requests);
        long t0 = System.nanoTime();
        List<Future<String>> futures = new ArrayList<>();
        for (int i = 1; i <= requests; i++) {
            final int n = i * 100;
            futures.add(pool.submit(() -> {
                try (Socket s = new Socket(host, 5000);
                     PrintWriter out = new PrintWriter(s.getOutputStream(), true);
                     BufferedReader in = new BufferedReader(new InputStreamReader(s.getInputStream()))) {
                    out.println(n);
                    return in.readLine();
                }
            }));
        }
        for (Future<String> f : futures) System.out.println("[client] " + f.get());
        double sec = (System.nanoTime() - t0) / 1e9;
        pool.shutdown();
        System.out.printf("[client] %d запитів оброблено за %.2f с (послідовно було б ~%.1f с)%n",
                requests, sec, requests * 0.5);
    }
}
