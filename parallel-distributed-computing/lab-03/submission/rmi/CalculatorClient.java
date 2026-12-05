import java.rmi.registry.LocateRegistry;
import java.rmi.registry.Registry;

public class CalculatorClient {
    public static void main(String[] args) {
        String host = args.length > 0 ? args[0] : "localhost";
        try {
            Registry registry = LocateRegistry.getRegistry(host, 1099);
            Calculator calc = (Calculator) registry.lookup("Calculator");
            System.out.println("[client] Підключено до " + host + ":1099, stub = " + calc.getClass().getName());
            System.out.println("[client] add(17, 25)        = " + calc.add(17, 25));
            System.out.println("[client] multiply(123456, 789012) = " + calc.multiply(123456L, 789012L));
            System.out.println("[client] factorial(25)      = " + calc.factorial(25));
            System.out.println("[client] serverTime()       = " + calc.serverTime());
            try {
                calc.factorial(-1);
            } catch (java.rmi.RemoteException e) {
                System.out.println("[client] factorial(-1) -> віддалений виняток: " + e.getMessage());
            }
        } catch (Exception e) {
            System.out.println("[client] Client failed: " + e);
        }
    }
}
