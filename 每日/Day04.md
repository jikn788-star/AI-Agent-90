# Day 4 · 让模型调用你写的函数（Function Calling）

⏱ 60 分钟 ｜ 难度 ★★★ ｜ 前置：Day 3 已完成

> **今天是一周里最重要的一天。** 做完这天，"聊天机器人"和"Agent"在你眼里就成了两个东西。

---

## ① 今天结束时，你手上会有的东西

1. `code/day4_tools.py` 跑通：你问一句话，模型自己决定调哪两个函数
2. `code/day4_raw.json`：完整的两轮 request/response 原始报文（**这是你理解 Agent 的唯一真相**）
3. 一次 commit

---

## ② 你今天获得的能力

- "我能给模型定义工具，模型自己决定调不调、传什么参数"
- "我知道模型根本没有真的执行函数，它只是输出了一段'我想调 xxx'的文本"

**对应面试题（高频）：**

- Function Calling 的原理是什么？模型真的能执行代码吗？
- 工具调用的参数是模型生成的，万一不合法怎么办？
- 你怎么控制模型不乱调工具？

---

## ③ 做这 6 步

### 步骤 1（10 分钟）· 先看清真相

打开 `code\day4_tools.py`，找到 `TOOLS_SCHEMA`，把它读完。

它就是一段 JSON：你告诉模型"我有两个工具，名字叫 A 和 B，参数长这样"。

**关键认知**（今天唯一必须记住的一句）：

> 模型看到这份 JSON Schema 后，它的输出会变成 `tool_calls: [{name:"get_time", arguments:"{\"city\":\"北京\"}"}]`。
> **它没有调用任何东西。它只是说了一句话。**（说"它输出了一段结构化文本、并没有真的执行"）
> 真正执行的是**你的 Python 代码**，执行完再把结果塞回去给它。

---

### 步骤 2（15 分钟）· 填 TODO 1：实现两个工具函数

打开 `code\day4_tools.py`：

**`calc(expression)`** —— 算四则运算。**绝对不要用 `eval()`**，用 `ast` 安全解析：

```python
import ast, operator
OPS = {ast.Add: operator.add, ast.Sub: operator.sub,
       ast.Mult: operator.mul, ast.Div: operator.truediv}

def calc(expression: str) -> float:
    def ev(node):
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.BinOp):
            return OPS[type(node.op)](ev(node.left), ev(node.right))
        raise ValueError(f"不支持的表达式: {expression}")
    return ev(ast.parse(expression, mode="eval").body)
```

**`get_time(city)`** —— 先返回假数据就行，重点是让链路通：

```python
def get_time(city: str) -> str:
    return f"{city} 当前时间：2026-12-02 14:30（模拟数据）"
```

> 为什么强调 `eval` 危险：工具的参数是**模型生成的文本**，等于把外部输入丢进 `eval`。这是真实漏洞，不是理论风险。

---

### 步骤 3（20 分钟）· 填 TODO 2：实现两轮调用

```
第 1 轮：发【system + user + tools】→ 模型返回 tool_calls
         ↓ 你的代码在这里执行真正的函数
第 2 轮：发【system + user + assistant(tool_calls) + tool(结果)】→ 模型给出最终答案
```

实现要点：

- 第 1 轮的完整 assistant 消息（含 `tool_calls`）**必须原样塞进第 2 轮的历史**，否则模型会不知道你在回应什么
- 每个工具结果要作为 `{"role": "tool", "tool_call_id": ..., "content": ...}` 追加
- `tool_call_id` 必须对上，不能自己编

---

### 步骤 4（5 分钟）· 保存原始报文

在脚本里加一句：

```python
Path("day4_raw.json").write_text(
    json.dumps({"request": request_messages, "response": resp_json},
               ensure_ascii=False, indent=2), encoding="utf-8")
```

跑完打开它，**从头到尾读两遍**。这是你唯一能看到"模型内部是怎么回事"的地方。

---

### 步骤 5（5 分钟）· 验证

```powershell
chcp 65001
cd D:\测试\AI-Agent-90天\code
python day4_tools.py
```

**输入这句话**：

```
北京时间现在几点？顺便算一下 (37*89+12)/4
```

**应该看到**：两次 `tool_calls`（先 `get_time` 再 `calc`），然后模型整合出最终答案。

---

### 步骤 6（5 分钟）· 提交

```powershell
cd D:\测试\AI-Agent-90天
git add -A
git commit -m "day4: Function Calling 双工具调用跑通，保存原始报文"
git push
```

---

## ④ 怎么算做对了

- [ ] 模型**自己**选择了调 `get_time` 和 `calc`（不是你写死顺序）
- [ ] `day4_raw.json` 里有完整的 `tool_calls` 字段，你能指出 `arguments` 在哪
- [ ] 最终答案里的时间来自你的函数（"模拟数据"那句话出现了）
- [ ] 你能回答：如果把 `calc` 的参数换成 `'; import os; os.system(...)'` 会发生什么（→ 这就是为什么不能用 eval）
- [ ] 一次 commit

---

## ⑤ 卡住了看这里

| 症状 | 原因 | 解决 |
|---|---|---|
| 模型直接给答案，不调工具 | 你的描述里没写清楚"什么时候用" | 在工具 `description` 里写触发条件，比如"当用户问时间、日期时调用" |
| 报错缺少 `tool` 消息 | 第 2 轮没把结果塞回去 | 检查 history 里是否有 `role="tool"` 的那条 |
| `invalid tool_call_id` | id 对不上 | 直接复用模型返回的 `id`，不要自己造 |
| 模型反复调同一个工具 | 没有停止条件 | 这是 Day 5 要解决的问题 |
| `TypeError: calc() got unexpected keyword` | 参数名不一致 | Schema 里的参数名必须和函数签名一致 |

---

## ⑥ 明天

Day 5：**自己写 30 行代码，让模型自主决定调几次工具** —— 这就是 Agent 的内核，不装任何框架。
