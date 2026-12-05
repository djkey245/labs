import java.io.*;
import java.net.*;
import java.time.LocalDateTime;
import java.util.concurrent.*;
import java.util.concurrent.atomic.AtomicInteger;

/** Багатопотоковий TCP-сервер з текстовим протоколом (один рядок = одна команда). */
public class Server {
    private static final ConcurrentHashMap<String, String> STORE = new ConcurrentHashMap<>();
    private static final AtomicInteger REQUESTS = new AtomicInteger();

    public static void main(String[] args) throws IOException {
        int port = Integer.parseInt(System.getenv().getOrDefault("PORT", "5000"));
        int poolSize = Integer.parseInt(System.getenv().getOrDefault("POOL_SIZE", "4"));
        ExecutorService pool = Executors.newFixedThreadPool(poolSize);
        try (ServerSocket server = new ServerSocket(port)) {
            log("Server started on port " + port + ", pool size " + poolSize);
            while (true) {
                Socket socket = server.accept();
                pool.submit(() -> handle(socket));
            }
        }
    }

    private static void handle(Socket socket) {
        String peer = socket.getRemoteSocketAddress().toString();
        log("Connected: " + peer);
        try (socket;
             BufferedReader in = new BufferedReader(new InputStreamReader(socket.getInputStream()));
             PrintWriter out = new PrintWriter(socket.getOutputStream(), true)) {
            String line;
            while ((line = in.readLine()) != null) {
                log("Received from " + peer + ": " + line);
                int n = REQUESTS.incrementAndGet();
                String[] p = line.trim().split("\\s+", 3);
                String cmd = p[0].toUpperCase();
                if (cmd.equals("QUIT")) {
                    out.println("BYE");
                    break;
                }
                out.println(execute(cmd, line.trim(), p, n));
            }
        } catch (IOException e) {
            log("I/O error with " + peer + ": " + e.getMessage());
        }
        log("Disconnected: " + peer);
    }

    private static String execute(String cmd, String line, String[] p, int n) {
        switch (cmd) {
            case "PING":
                return "PONG";
            case "TIME":
                return "TIME " + LocalDateTime.now();
            case "ECHO":
                return line.length() > 5 ? "ECHO " + line.substring(5) : "ERR usage: ECHO <text>";
            case "SUM":
                try {
                    double s = 0;
                    String[] nums = line.split("\\s+");
                    for (int i = 1; i < nums.length; i++) s += Double.parseDouble(nums[i]);
                    return "SUM " + (s == Math.rint(s) ? String.valueOf((long) s) : String.valueOf(s));
                } catch (NumberFormatException e) {
                    return "ERR bad number";
                }
            case "PUT":
                if (p.length < 3) return "ERR usage: PUT <key> <value>";
                STORE.put(p[1], p[2]);
                return "OK";
            case "GET":
                if (p.length < 2) return "ERR usage: GET <key>";
                String v = STORE.get(p[1]);
                return v == null ? "NOT_FOUND" : "VALUE " + v;
            case "STATS":
                return "STATS requests=" + n + " keys=" + STORE.size();
            default:
                return "ERR unknown command: " + cmd;
        }
    }

    private static void log(String msg) {
        System.out.println("[" + Thread.currentThread().getName() + "] " + msg);
    }
}
