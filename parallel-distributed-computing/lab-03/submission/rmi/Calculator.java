import java.math.BigInteger;
import java.rmi.Remote;
import java.rmi.RemoteException;

public interface Calculator extends Remote {
    int add(int a, int b) throws RemoteException;
    long multiply(long a, long b) throws RemoteException;
    BigInteger factorial(int n) throws RemoteException;
    String serverTime() throws RemoteException;
}
