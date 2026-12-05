import java.io.*;
import java.net.*;
import java.util.*;
import java.util.concurrent.*;

/** Клієнт: послідовний сценарій команд, потім N паралельних клієнтів. */
public class Client {
    static final String HOST = System.getenv().getOrDefault("SERVER_HOST", "localhost");
    static final int PORT = Integer.parseInt(System.getenv().getOrDefault("SERVER_PORT", "5000"));
    static final int TIMEOUT_MS = 3000;
    static final int MAX_ATTEMPTS = 8;

    /** Підключення з повторними спробами та експоненційним back-off (200, 400, 800, ... мс). */
    static Socket connect() throws IOException, InterruptedException {
        long delay = 200;
        for (int attempt = 1; ; attempt++) {
            try {
                Socket s = new Socket();
                s.connect(new InetSocketAddress(HOST, PORT), TIMEOUT_MS);
                s.setSoTimeout(TIMEOUT_MS);
                System.out.println("[" + Thread.currentThread().getName() + "] connected to "
                        + HOST + ":" + PORT + " (attempt " + attempt + ")");
                return s;
            } catch (IOException e) {
                if (attempt >= MAX_ATTEMPTS) throw e;
                System.out.println("[" + Thread.currentThread().getName() + "] attempt " + attempt
                        + " failed (" + e.getMessage() + "), retry in " + delay + " ms");
                Thread.sleep(delay);
                delay *= 2;
            }
        }
    }

    static void session(List<String> commands) throws Exception {
        String me = "[" + Thread.currentThread().getName() + "] ";
        try (Socket s = connect();
             BufferedReader in = new BufferedReader(new InputStreamReader(s.getInputStream()));
             PrintWriter out = new PrintWriter(s.getOutputStream(), true)) {
            for (String c : commands) {
                out.println(c);
                String resp = in.readLine();
                System.out.println(me + c + " -> " + resp);
            }
        } catch (SocketTimeoutException e) {
            System.out.println(me + "timeout waiting for server response");
        }
    }

    public static void main(String[] args) throws Exception {
        int n = Integer.parseInt(System.getenv().getOrDefault("CLIENTS", "5"));
        Thread.currentThread().setName("client-main");
        System.out.println("=== Scenario: single client ===");
        session(List.of("PING", "TIME", "ECHO Hello, server!", "SUM 1 2 3 4.5", "SUM 10 20 30",
                "PUT city Rivne", "GET city", "GET missing", "FOO bar", "STATS", "QUIT"));

        System.out.println("=== " + n + " parallel clients ===");
        ExecutorService ex = Executors.newFixedThreadPool(n, new ThreadFactory() {
            int i = 0;
            public synchronized Thread newThread(Runnable r) { return new Thread(r, "client-" + (++i)); }
        });
        List<Future<?>> fs = new ArrayList<>();
        for (int i = 1; i <= n; i++) {
            final int id = i;
            fs.add(ex.submit(() -> {
                session(List.of("PING", "PUT key" + id + " value" + id, "GET key" + id,
                        "SUM " + id + " " + (id * 10), "QUIT"));
                return null;
            }));
        }
        for (Future<?> f : fs) f.get();
        ex.shutdown();

        System.out.println("=== Final check: shared state across clients ===");
        session(List.of("GET key1", "GET key" + n, "STATS", "QUIT"));
        System.out.println("Client finished");
    }
}
