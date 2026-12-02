# AI Agent 90 天

Java 后端工程师 → 高级 → LLM 应用 / Agent 开发，公开记录 90 天全过程。

**开始日期**：2026-12-02 ｜ **仓库内容**：每日代码、任务卡、踩坑记录、阶段项目

不跟着视频学，不走"看课"路线：**每天必须产出可运行的代码**，产物即进度。

---

## 进度

| 阶段 | 内容 | 状态 |
|---|---|---|
| 第 1 周 | 调用链路：裸 HTTP、结构化输出、流式、Function Calling、手写 ReAct、FastAPI 封装 | 🔄 进行中 |
| 第 2 周 | RAG 全链路：解析 → 切分 → embedding → 检索 → rerank → eval | ⬜ |
| 第 3 周 | Agent 工程化：LangGraph、MCP Server、可观测、成本优化、提示注入防御 | ⬜ |
| 第 4 周 | 垂直项目：Text2SQL Agent，端到端可演示 | ⬜ |
| 第 2–3 月 | 项目做深 + 部署 + 简历 + 投递 | ⬜ |

## 每日日志

| Day | 主题 | 代码 | 当日要点 |
|---|---|---|---|
| 1 | 首次调用大模型 | [`code/day1_hello_llm.py`](code/day1_hello_llm.py) · [`code/ask.py`](code/ask.py) | 不用 SDK，只看原始 HTTP 报文：`messages` 是数组、模型完全无状态、每次都要重发历史。实测 1.60s / 92 tokens；流式首字 0.69s |

## 目录

```
00-三条铁律.md       规则：每日最低 45 分钟不归零、每天留产物、断了不补
01-第1周任务卡.md    Day 1–7 逐日任务与验收标准
打卡表.md            90 天进度 + 周复盘
code/                全部代码
```

## 技术栈（逐步补齐）

- **语言**：Python 3.12 / Java 21
- **模型接口**：OpenAI 兼容协议（DeepSeek `deepseek-chat`），裸 `requests` 手写
- **服务**：FastAPI（第 6 天引入）
- **后续**：LangGraph、MCP、Qdrant/pgvector、Langfuse

## 原则

1. 先手写，再用框架 —— 知道框架替你做了什么，才配用框架
2. 没有 eval 的 RAG 不算做完
3. 每个结论都要有数字：延迟、token、召回率、成本
