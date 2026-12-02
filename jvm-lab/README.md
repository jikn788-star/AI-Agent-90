# JVM 实验台

**用途**：这本书看不进去的时候，先跑一个实验，再回去读那几页。
**原理**：带着问题读书（3 分钟），比从第一页顺序读（3 小时）有效得多。

对应 [学习笔记/01-深入理解Java虚拟机.md](../学习笔记/01-深入理解Java虚拟机.md) 的 6 周计划。

---

## 怎么用（每天 15 分钟）

```
1. 跑一个 Lab（3 分钟）
2. 看它抛出来的 3 个问题，自己先猜答案（2 分钟）
3. 翻书对应页，验证你的猜测（8 分钟）
4. 把答案写进笔记（2 分钟）
```

**关键：先跑、先猜，再看书。** 顺序反过来就又看不下去了。

---

## 四个实验

| Lab | 造什么 | 对应书页 | 花多久 |
|---|---|---|---|
| Lab01 | Java 堆溢出（`OutOfMemoryError: Java heap space`） | P88–P92 | 15 分钟 |
| Lab02 | 虚拟机栈溢出（`StackOverflowError`） | P92–P97 | 10 分钟 |
| Lab03 | 观察对象在 Eden / Survivor / 老年代之间流动 + GC 日志 | P175–P191 | 25 分钟 |
| Lab04 | 本机直接内存溢出（堆还很空就 OOM） | P79、P101–102 | 15 分钟 |

---

## 一键运行

```powershell
cd D:\测试\AI-Agent-90天\jvm-lab
```

**首次先编译：**

```powershell
# 三个简单实验
javac Lab01HeapOOM.java Lab02StackOverflow.java Lab04DirectOOM.java
```

**Lab01 · 堆溢出**

```powershell
java -Xmx20m -XX:+HeapDumpOnOutOfMemoryError -XX:HeapDumpPath=. Lab01HeapOOM
```

**Lab02 · 栈溢出**

```powershell
java -Xss256k Lab02StackOverflow
```

**Lab03 · GC 日志（先编译这一个需要单独来）**

```powershell
javac Lab03AllocationGC.java
java -Xmx64m -Xmn32m -Xlog:gc* Lab03AllocationGC
```

**Lab04 · 直接内存溢出**

```powershell
java -Xmx20m -XX:MaxDirectMemorySize=10m Lab04DirectOOM
```

---

## 真实输出样本（我已经在你这台机器上跑过了）

### Lab01 堆溢出
```
已创建 16000 个对象，已用内存 19 MB / 上限 20 MB
Exception in thread "main" java.lang.OutOfMemoryError: Java heap space
	at Lab01HeapOOM.main(Lab01HeapOOM.java:37)
```
同时生成 `java_pid37784.hprof`（26 MB）—— 这就是线上排查时你要求运维拿的那个文件。

### Lab02 栈溢出
```
===== 抓住 StackOverflowError =====
递归深度: 2837
```
**`-Xss256k` 下只能压 2837 层。** 这个数字记住：递归爆栈时，深度就是这个量级。

### Lab03 真实 GC 日志（G1，JDK 21）
```
[0.025s][info][gc] Using G1
[0.931s][info][gc] GC(0) Pause Young (Normal) (G1 Evacuation Pause) 32M->2M(64M) 1.404ms
[7.081s][info][gc] GC(1) Pause Young (Normal) (G1 Evacuation Pause) 31M->19M(64M) 5.535ms
```

逐段拆开读：

| 片段 | 含义 |
|---|---|
| `[0.931s]` | JVM 启动后第 0.931 秒 |
| `GC(0)` | 第 0 次 GC（编号从 0 开始） |
| `Pause Young (Normal)` | 新生代回收，这是 **STW**（整个世界停住） |
| `(G1 Evacuation Pause)` | G1 的"复制存活对象"动作 |
| `32M->2M(64M)` | **回收前 32M → 回收后 2M**，堆总容量 64M |
| `1.404ms` | 停顿时间 |

**第 0 次：32M→2M，说明 30M 是一次性垃圾，回收得很干净。**
**第 1 次：31M→19M，只回收了 12M** —— 因为阶段二的对象"活着"，G1 开始把它们往老年代搬。

**这两个数字就是书上 P175–182 讲的全部内容。** 你自己跑出来一遍，再看那 8 页，5 分钟就通。

### Lab04 直接内存溢出
```
已分配 4 MB 堆外内存；此时堆内只用了 2 MB / 上限 20 MB
...
Exception in thread "main" java.lang.OutOfMemoryError:
  Cannot reserve 1048576 bytes of direct buffer memory (allocated: 10485760, limit: 10485760)
	at java.base/java.nio.Bits.reserveMemory(Bits.java:178)
	at java.base/java.nio.ByteBuffer.allocateDirect(ByteBuffer.java:360)
```
**注意那行"堆内只用了 2 MB"** —— 堆还很空，却报了 OOM。这就是堆外内存不归 `-Xmx` 管的证明。

---

## 看不进去时的三遍读法

| 遍 | 做什么 | 时长 | 允许的状态 |
|---|---|---|---|
| 第一遍 | **只跑实验，不看书**。看输出，猜答案 | 5 分钟 | 完全不懂也正常 |
| 第二遍 | **只翻对应那 5–10 页**，验证你的猜测 | 10 分钟 | 看不懂就跳过 |
| 第三遍 | 用 `python ..\code\ask.py "..."` 问模型，让它用人话讲一遍，再回书上确认 | 5 分钟 | 这时候才需要看懂 |

**千万不要第一遍就从第 1 页顺序读。** 那是把"参考手册"当"小说"读，看不进去是必然的。

---

## 跑完之后该干什么

| 你观察到 | 该去读 | 该写进笔记 |
|---|---|---|
| `java.lang.OutOfMemoryError: Java heap space` | P88–92 | 一句话：堆满了说明什么，该调参还是改代码 |
| `java.lang.StackOverflowError` | P92–97 | 一句话：为什么这个不是 OOM |
| 大量 Young GC 日志、Old 区慢慢涨 | P175–191 | 抄 3 行真实日志，逐行标注含义 |
| `Direct buffer memory` 而堆还空着 | P79、P101 | 一句话：堆外内存不归 -Xmx 管 |

---

## 注意

- 这些实验**故意会崩**，崩出来才是成功。看到 `Exception in thread "main"` 不要慌。
- Lab01 会生成 `.hprof` 文件（约 20 MB），验证完可以删掉。
- 编译需要 JDK 21（你这台机器已经有了：Temurin 21.0.12）。

```powershell
# 清理产物
Remove-Item *.class, *.hprof -ErrorAction SilentlyContinue
```
