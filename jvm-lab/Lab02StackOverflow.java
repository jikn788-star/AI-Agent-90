/**
 * Lab 02 · 亲手造一次虚拟机栈溢出
 *
 * 对应《深入理解 Java 虚拟机》P92–P97（2.4.2 虚拟机栈和本地方法栈溢出）
 *
 * 运行：
 *   javac Lab02StackOverflow.java
 *   java -Xss256k Lab02StackOverflow
 *
 * 你会看到：java.lang.StackOverflowError
 * 注意：这次不是 OutOfMemoryError，是另一个异常 —— 说明"栈"和"堆"是两套东西。
 */
public class Lab02StackOverflow {
    private int depth = 0;

    public void recurse() {
        depth++;
        recurse();                 // 没有出口的递归 = 一直压栈帧，直到栈满
    }

    public static void main(String[] args) {
        Lab02StackOverflow demo = new Lab02StackOverflow();
        try {
            demo.recurse();
        } catch (StackOverflowError e) {
            System.out.println("===== 抓住 StackOverflowError =====");
            System.out.println("递归深度: " + demo.depth);
            System.out.println("请回答（书 P92-97）：");
            System.out.println("  1. 为什么这里不是 OutOfMemoryError？");
            System.out.println("  2. -Xss 控制的是什么？调大能治本吗？");
            System.out.println("  3. 线上遇到它，先看哪个工具？（提示：jstack）");
        }
    }
}
