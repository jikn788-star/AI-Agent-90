/**
 * Lab 03 · 看对象怎么在 Eden / Survivor / 老年代之间流动
 *
 * 对应《深入理解 Java 虚拟机》P183–P191（3.8 实战：内存分配与回收策略）
 * 以及 P175–P182（3.7.3 GC 日志 / 3.7.4 收集器参数）
 *
 * 运行（JDK 9+ 统一日志）：
 *   javac Lab03AllocationGC.java
 *   java -Xmx64m -Xmn32m -Xlog:gc* Lab03AllocationGC
 *
 * 你会看到大量 GC 日志。观察三件事：
 *   1. 短命对象只在 Young 区被回收（日志里叫 Young / Eden）
 *   2. 熬过几轮 GC 的对象会被挪到 Old 区（这叫"晋升"）
 *   3. 大对象可能直接进 Old 区
 */
import java.util.ArrayList;
import java.util.List;

public class Lab03AllocationGC {

    public static void main(String[] args) throws Exception {
        System.out.println("===== 阶段一：造大量短命对象（应该只在新生代回收）=====");
        for (int round = 1; round <= 20; round++) {
            List<byte[]> shortLived = new ArrayList<>();
            for (int i = 0; i < 200; i++) {
                shortLived.add(new byte[10 * 1024]);   // 每个 10KB，用完就丢
            }
            shortLived.clear();
            Thread.sleep(50);
        }

        System.out.println("\n===== 阶段二：造长期存活对象（应该被晋升到老年代）=====");
        List<byte[]> longLived = new ArrayList<>();
        for (int i = 0; i < 200; i++) {
            longLived.add(new byte[100 * 1024]);       // 每个 100KB，一直持有
            Thread.sleep(20);
        }

        System.out.println("\n===== 阶段三：造一个大对象（可能直接进老年代）=====");
        byte[] big = new byte[8 * 1024 * 1024];        // 8MB

        System.out.println("\n存活对象数: " + longLived.size() + "，大对象长度: " + big.length);
        System.out.println("""
            请对着上面的 GC 日志回答（书 P175-182）：
              1. 阶段一触发了多少次 Young GC？Old 区有变化吗？
              2. 阶段二为什么 Old 区开始增长了？
              3. 阶段三那个 8MB 对象去了哪里？为什么？
              4. 你看到 Full GC 了吗？什么条件会触发它？
            """);
    }
}
