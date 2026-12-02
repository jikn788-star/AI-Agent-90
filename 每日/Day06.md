# Day 6 · 把 Agent 变成 HTTP 接口（你的主场）

⏱ 45 分钟 ｜ 难度 ★★☆ ｜ 前置：Day 5 已完成

> 这一天你会有明显优势：**会话管理、并发、限流、超时，这些在 Java 里你天天干**。Python 侧只是换个语法。

---

## ① 今天结束时，你手上会有的东西

1. `code/day6_api.py` —— 一个能跑的 HTTP 服务，`/docs` 页面可以点着测
2. 一次 curl 调用成功的截图
3. 一次 commit

---

## ② 你今天获得的能力

- "我把 Agent 包成了标准 HTTP 服务，有会话、超时、限流"
- "我知道 LLM 服务的并发模型和传统后端有什么不同"（不同点：单次请求要 2–30 秒，连接是长等待型）

**对应面试题：**

- LLM 接口的 QPS 上不去，瓶颈在哪？（答案：不在你的服务，在模型侧的并发额度和长耗时）
- 会话状态放哪？进程内会怎样？
- 怎么防止用户把 Agent 刷爆？

---

## ③ 做这 6 步

### 步骤 1（3 分钟）· 装依赖

```powershell
python -m pip install fastapi uvicorn
```

**应该看到** `Successfully installed fastapi-... uvicorn-...`

---

### 步骤 2（15 分钟）· 填 TODO：实现 `/chat`

打开 `code\day6_api.py`，补三个地方：

1. **请求/响应模型**（用 pydantic）：

```python
class ChatRequest(BaseModel):
    session_id: str
    message: str

class ChatResponse(BaseModel):
    answer: str
    steps: int
    elapsed_ms: int
```

2. **`/chat` 接口**：取该 session 的历史（没有就新建）→ 调 Day 5 的 `run_agent` → 存回历史 → 返回

3. **`/health` 接口**：返回 `{"status": "ok"}`

---

### 步骤 3（15 分钟）· 加三道保护（这是高级和初级的差别）

```python
# ① 单次请求超时（模型慢的时候别让请求挂死）
# ② 简单限流：同一 session_id 每秒最多 1 次
# ③ 历史长度上限：超过 20 条就丢最早的
```

**为什么这三道必须有**：LLM 接口平均响应 2–10 秒，一个用户连点三次就是三个并发长请求。没有限流，你的余额和线程池一起死。

---

### 步骤 4（5 分钟）· 启动

```powershell
cd D:\测试\AI-Agent-90天\code
python -m uvicorn day6_api:app --reload --port 8000
```

浏览器打开：**http://127.0.0.1:8000/docs**

**应该看到**：FastAPI 自动生成的接口文档，可以点 "Try it out" 直接测。

---

### 步骤 5（5 分钟）· 用 curl 测（在另一个 PowerShell 窗口）

```powershell
curl.exe -X POST http://127.0.0.1:8000/chat `
  -H "Content-Type: application/json" `
  -d "{\"session_id\":\"u1\",\"message\":\"北京现在几点？\"}"
```

**应该看到**：`{"answer":"...","steps":1,"elapsed_ms":1832}`

然后测**会话保持**——同一个 `session_id` 发两次：

```powershell
curl.exe -X POST http://127.0.0.1:8000/chat -H "Content-Type: application/json" -d "{\"session_id\":\"u1\",\"message\":\"我叫张三\"}"
curl.exe -X POST http://127.0.0.1:8000/chat -H "Content-Type: application/json" -d "{\"session_id\":\"u1\",\"message\":\"我叫什么？\"}"
```

第二次它应该答得出"张三"。

---

### 步骤 6（5 分钟）· 提交

```powershell
cd D:\测试\AI-Agent-90天
git add -A
git commit -m "day6: Agent 包成 FastAPI 服务，含会话、超时、限流"
git push
```

---

## ④ 怎么算做对了

- [ ] `http://127.0.0.1:8000/docs` 能打开
- [ ] `/chat` 返回带 `steps` 和 `elapsed_ms`
- [ ] 同一 session 第二次能记住"张三"
- [ ] 快速连点两次会被限流挡住（返回 429 或提示）
- [ ] 一次 commit

---

## ⑤ 卡住了看这里

| 症状 | 原因 | 解决 |
|---|---|---|
| `ModuleNotFoundError: fastapi` | 装到别的解释器了 | `python -m pip install fastapi uvicorn`（一定带 `python -m`） |
| 端口被占用 | 8000 被占 | 换 `--port 8001` |
| `curl` 不是命令 | Windows 里 `curl` 是别名 | 用 `curl.exe` |
| 中文乱码 | 编码 | `chcp 65001`；或改用 `/docs` 页面测 |
| 第二次不记得 | session 没存/没读 | 检查 dict 是否在模块级定义（不是函数内） |

---

## ⑥ 明天

Day 7：复盘这一周 + **写一篇公开技术文章**。这是你 90 天里第一个能让别人看见你的东西。
