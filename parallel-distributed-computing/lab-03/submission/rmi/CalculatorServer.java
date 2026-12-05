import java.math.BigInteger;
import java.rmi.RemoteException;
import java.rmi.registry.LocateRegistry;
import java.rmi.registry.Registry;
import java.rmi.server.UnicastRemoteObject;
import java.time.LocalTime;

public class CalculatorServer extends UnicastRemoteObject implements Calculator {
    protected CalculatorServer() throws RemoteException {
        super();
    }

    @Override
    public int add(int a, int b) throws RemoteException {
        System.out.println("[server] add(" + a + ", " + b + ") у потоці " + Thread.currentThread().getName());
        return a + b;
    }

    @Override
    public long multiply(long a, long b) throws RemoteException {
        System.out.println("[server] multiply(" + a + ", " + b + ") у потоці " + Thread.currentThread().getName());
        return a * b;
    }

    @Override
    public BigInteger factorial(int n) throws RemoteException {
        System.out.println("[server] factorial(" + n + ") у потоці " + Thread.currentThread().getName());
        if (n < 0) throw new RemoteException("n має бути невід'ємним");
        BigInteger r = BigInteger.ONE;
        for (int i = 2; i <= n; i++) r = r.multiply(BigInteger.valueOf(i));
        return r;
    }

    @Override
    public String serverTime() throws RemoteException {
        return LocalTime.now().withNano(0).toString();
    }

    public static void main(String[] args) {
        try {
            Registry registry = LocateRegistry.createRegistry(1099);
            registry.rebind("Calculator", new CalculatorServer());
            System.out.println("[server] Calculator server is ready (java.rmi.server.hostname="
                    + System.getProperty("java.rmi.server.hostname") + ")");
        } catch (Exception e) {
            System.out.println("[server] Server failed: " + e);
        }
    }
}
