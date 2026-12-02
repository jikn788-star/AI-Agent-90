/**
 * Lab 04 · 亲手造一次"本机直接内存"溢出
 *
 * 对应《深入理解 Java 虚拟机》P79（2.2.7 直接内存）、P101–P102（2.4.4 本机直接内存溢出）
 *
 * 运行：
 *   javac Lab04DirectOOM.java
 *   java -Xmx20m -XX:MaxDirectMemorySize=10m Lab04DirectOOM
 *
 * 你会看到 java.lang.OutOfMemoryError: Direct buffer memory
 * 关键认知：这个 OOM 的堆内存可能还很空！因为 NIO 的 DirectByteBuffer 走的是堆外。
 */
import java.nio.ByteBuffer;
import java.util.ArrayList;
import java.util.List;

public class Lab04DirectOOM {

    public static void main(String[] args) {
        List<ByteBuffer> refs = new ArrayList<>();
        int i = 0;
        try {
            while (true) {
                refs.add(ByteBuffer.allocateDirect(1024 * 1024));   // 每次 1MB 堆外内存
                i++;
                if (i % 4 == 0) {
                    Runtime rt = Runtime.getRuntime();
                    System.out.printf("已分配 %d MB 堆外内存；此时堆内只用了 %d MB / 上限 %d MB%n",
                            i, (rt.totalMemory() - rt.freeMemory()) / 1024 / 1024,
                            rt.maxMemory() / 1024 / 1024);
                }
            }
        } catch (OutOfMemoryError e) {
            System.out.println("\n===== 抓住 OOM =====");
            System.out.println("已分配堆外内存: " + i + " MB");
            System.out.println("异常信息: " + e.getMessage());
            System.out.println("""
                请回答（书 P79、P101-102）：
                  1. 为什么堆内存还很空，却报 OOM？
                  2. -Xmx 和 -XX:MaxDirectMemorySize 分别管什么？
                  3. 什么业务代码最容易踩这个坑？（提示：Netty、NIO、Kafka 客户端）
                  4. 这个异常用 jmap 能看到吗？为什么？
                """);
            throw e;
        }
    }
}
