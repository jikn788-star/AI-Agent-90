# Day 2 · 让模型吐出程序能读的数据

⏱ 50 分钟 ｜ 难度 ★★☆ ｜ 前置：Day 1 已完成

---

## ① 今天结束时，你手上会有的东西

1. `code/day2_json.py` 跑通，能把 3 段招聘 JD 变成 3 个 Python 字典
2. `code/day2_break_report.md`，记录模型在 5 种恶意输入下的真实表现（已帮你跑好，你要能看懂）
3. 一次 commit

---

## ② 你今天获得的能力

- "我能让大模型输出严格 JSON，并且做了类型校验和失败重试"
- "我知道模型会守格式但会错类型，所以业务代码必须校验"

**对应面试题：**

- 怎么保证大模型输出能被程序解析？
- 模型返回的 JSON 不合法你怎么办？（答：清洗 → 校验 → 重试 → 兜底降级）
- 为什么不能直接 `json.loads(模型输出)`？

---

## ③ 做这 5 步

### 步骤 1（3 分钟）· 先看一个已经跑好的反面教材

```powershell
chcp 65001
cd D:\测试\AI-Agent-90天\code
```

打开 `code\day2_break_report.md` 看一遍。这是我用 5 种极端输入打模型的结果，重点看这一行：

```
原始返回：'{"title": null, "skills": null, "years_experience": null, "city": null}'
[类型校验失败] skills 不是数组  ← 模型在胡编字段类型
```

**看懂了什么**：模型把 `skills` 从数组降级成了 `null`。你的 Java 代码里写着 `List<String> skills`，反序列化时遇到 `null` 就要报空指针。

> 结论先记下：**格式对了不等于内容对了。校验必须你自己做。**

---

### 步骤 2（15 分钟）· 填 TODO 1：写系统提示词

打开 `code\day2_json.py`，找到 **TODO 1**（第 30 行附近），把 `SYSTEM_PROMPT` 那三行注释替换成你的提示词。

必须写进这四件事，缺一件模型就会多说话：

```python
SYSTEM_PROMPT = """你是一个招聘信息解析器。
只输出一个 JSON 对象，不要任何解释文字，不要 markdown 代码块。
字段定义：
- title: string，职位名称
- skills: string 数组，技能关键词列表
- years_experience: number，要求的工作年限，没有就填 null
- city: string，工作城市，没有就填 null
缺失的字段一律填 null，禁止编造任何信息。"""
```

（这是能直接用的版本，但**建议你先自己写一遍再对照**，写错了才知道差在哪。）

---

### 步骤 3（15 分钟）· 填 TODO 2 和 TODO 3

**TODO 2 —— `extract_json()`**：模型有时候会返回

````
好的，解析结果如下：
```json
{"title": "Java 工程师"}
```
````

你要做三件事：① 去掉 ` ```json ` 和 ` ``` ` ② 截取第一个 `{` 到最后一个 `}` ③ `json.loads`，失败抛 `ValueError`。

思路（不要直接抄，先自己写）：

```python
# ① 去围栏
text = text.replace("```json", "").replace("```", "")
# ② 截取
start, end = text.find("{"), text.rfind("}")
if start == -1 or end == -1:
    raise ValueError(...)
# ③ 解析
return json.loads(text[start:end+1])
```

**TODO 3 —— `parse_jd()`**：包一层重试。

```python
# 循环 retries+1 次
# 每次：调模型 → extract_json → 成功就 return
# 失败：打印"第 N 次失败：原因"，继续下一次
# 全部失败：raise 最后一次异常
```

---

### 步骤 4（5 分钟）· 跑起来

```powershell
cd D:\测试\AI-Agent-90天\code
python day2_json.py
```

**应该看到**（3 个样本，每个都是这个结构）：

```
============================================================
样本 1: 【急聘】Java 后端开发工程师 要求：3年以上经验，精通 Spring Boo...
[成功] 1.42s
{
  "title": "Java 后端开发工程师",
  "skills": ["Spring Boot", "MyBatis", "MySQL", "Redis", "微服务", "高并发"],
  "years_experience": 3,
  "city": "杭州"
}
[校验] 类型检查通过
```

**重点看样本 3**（`招个后端的，能干活就行。`）：它给出的字段应该几乎全是 `null`。**如果它编出了一个公司名或城市，说明你的提示词没压住它**，回去改第 2 步。

---

### 步骤 5（5 分钟）· 提交

```powershell
cd D:\测试\AI-Agent-90天
git add -A
git commit -m "day2: 完成 JSON 提取与重试，三样本全部通过"
git push
```

---

## ④ 怎么算做对了

- [ ] `day2_json.py` 里三处 TODO 都填了（没有 `NotImplementedError` 了）
- [ ] 三个样本都打印 `[成功]` 和 `[校验] 类型检查通过`
- [ ] 样本 3 没有编造出虚假的公司/城市
- [ ] 你能用自己的话说清"为什么要写 `assert isinstance(data["skills"], list)`"
- [ ] 有一次 commit

---

## ⑤ 卡住了看这里

| 症状 | 原因 | 解决 |
|---|---|---|
| `[失败] JSONDecodeError` | 模型加了说明文字 | 你的 TODO 2 没做干净，检查是否处理了 `{` 前面的内容 |
| 样本 3 编造了城市 | 提示词不够硬 | 加一句"缺失字段填 null，禁止编造"，并加 `temperature` 降低 |
| `NotImplementedError: TODO 3` | 还没写完 | 正常，按步骤 3 补 |
| `assert` 报错 skills 不是数组 | 模型返回 `null` | 这正是今天的教学点：把校验写在代码里就是干这个的 |
| 三个样本全失败 | key 或网络 | 回 Day 1 步骤 1 检查 |

---

## ⑥ 明天

Day 3：让回答"一个字一个字蹦出来"（流式），以及一个能记住上下文的命令行聊天工具。
