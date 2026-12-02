/**
 * Lab 01 · 亲手造一次 Java 堆溢出
 *
 * 对应《深入理解 Java 虚拟机》P88–P92（2.4.1 Java堆溢出）
 *
 * 看书前先跑这个，你就知道"堆"是什么感觉了：
 *   javac Lab01HeapOOM.java
 *   java -Xmx20m -XX:+HeapDumpOnOutOfMemoryError -XX:HeapDumpPath=. Lab01HeapOOM
 *
 * 你会看到：java.lang.OutOfMemoryError: Java heap space
 * 并且目录里多出一个 java_pidXXXX.hprof 文件（这就是堆转储快照）
 */
import java.util.ArrayList;
import java.util.List;

public class Lab01HeapOOM {
    static class Order {                       // 模拟一个业务对象
        long id;
        byte[] payload = new byte[1024];       // 每个对象占 1KB
        Order(long id) { this.id = id; }
    }

    public static void main(String[] args) {
        List<Order> leak = new ArrayList<>();
        long i = 0;
        try {
            while (true) {
                leak.add(new Order(i++));      // 只加不删 —— 这就是"内存泄漏"的形状
                if (i % 2000 == 0) {
                    Runtime rt = Runtime.getRuntime();
                    System.out.printf("已创建 %d 个对象，已用内存 %d MB / 上限 %d MB%n",
                            i, (rt.totalMemory() - rt.freeMemory()) / 1024 / 1024,
                            rt.maxMemory() / 1024 / 1024);
                }
            }
        } catch (OutOfMemoryError e) {
            System.out.println("\n===== 抓住 OOM =====");
            System.out.println("对象数量: " + i);
            System.out.println("异常类型: " + e.getMessage());
            System.out.println("请回答这三个问题（这就是书 P88-92 的答案）：");
            System.out.println("  1. 为什么是 Java heap space 而不是别的？");
            System.out.println("  2. 这些对象为什么回收不掉？");
            System.out.println("  3. 该调大 -Xmx 还是改代码？依据是什么？");
            throw e;
        }
    }
}
