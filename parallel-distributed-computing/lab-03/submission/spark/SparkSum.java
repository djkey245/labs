import org.apache.spark.SparkConf;
import org.apache.spark.api.java.JavaRDD;
import org.apache.spark.api.java.JavaSparkContext;

import java.util.ArrayList;
import java.util.List;

public class SparkSum {
    public static void main(String[] args) {
        SparkConf conf = new SparkConf().setAppName("SumExample").setMaster("local[*]");
        JavaSparkContext sc = new JavaSparkContext(conf);
        sc.setLogLevel("ERROR");

        List<Long> data = new ArrayList<>();
        for (long i = 1; i <= 1_000_000; i++) data.add(i);

        JavaRDD<Long> numbers = sc.parallelize(data, 8);
        System.out.println("Кількість partitions: " + numbers.getNumPartitions());
        System.out.println("defaultParallelism (local[*]): " + sc.defaultParallelism());

        long t0 = System.nanoTime();
        long sum = numbers.reduce((a, b) -> a + b);
        double t1 = (System.nanoTime() - t0) / 1e6;
        System.out.println("Sum of numbers: " + sum + "  (очікується 500000500000)");
        System.out.printf("Час reduce: %.1f мс%n", t1);

        t0 = System.nanoTime();
        numbers.reduce((a, b) -> a + b);
        System.out.printf("Час повторного reduce (після прогріву JVM): %.1f мс%n", (System.nanoTime() - t0) / 1e6);

        t0 = System.nanoTime();
        long sumSq = numbers.map(x -> x * x).reduce((a, b) -> a + b);
        double t2 = (System.nanoTime() - t0) / 1e6;
        System.out.println("Sum of squares: " + sumSq + "  (очікується 333333833333500000)");
        System.out.printf("Час map+reduce: %.1f мс%n", t2);

        long t3s = System.nanoTime();
        long evens = numbers.filter(x -> x % 2 == 0).count();
        System.out.printf("Кількість парних: %d, час: %.1f мс%n", evens, (System.nanoTime() - t3s) / 1e6);

        sc.close();
    }
}
