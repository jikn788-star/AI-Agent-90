"""
Day 6 —— 把 Day5 的 Agent 包成 HTTP 服务。

启动：
    chcp 65001
    cd D:\\测试\\AI-Agent-90天\\code
    python -m uvicorn day6_api:app --reload --port 8000
然后浏览器打开 http://127.0.0.1:8000/docs 点着测。

要填的只有一处核心 TODO：/chat 里的三道保护 + 会话读写。
"""

import time
from typing import Dict, List

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from day5_agent import run_agent   # 复用 Day5 的 Agent

app = FastAPI(title="My First Agent API", version="0.1.0")

# 进程内会话存储。面试要能说出它的缺点：多实例不共享、重启即丢、内存会涨。
SESSIONS: Dict[str, List[dict]] = {}
LAST_CALL: Dict[str, float] = {}      # 限流用：session_id -> 上次调用时间戳

MAX_HISTORY = 20        # 每个会话最多保留的消息条数
MIN_INTERVAL = 1.0      # 同一 session 最小调用间隔（秒）


class ChatRequest(BaseModel):
    session_id: str = Field(..., description="会话ID，同一个ID共享上下文")
    message: str = Field(..., description="用户输入")


class ChatResponse(BaseModel):
    answer: str
    steps: int
    elapsed_ms: int


@app.get("/health")
def health():
    return {"status": "ok", "sessions": len(SESSIONS)}


# ============================================================
# TODO：实现 /chat 的三道保护 + 会话读写
# ============================================================
@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    """实现要点（按顺序做，每一道都能单独验证）：

    ① 限流
       now = time.time()
       距上次 = now - LAST_CALL.get(req.session_id, 0)
       如果 距上次 < MIN_INTERVAL: raise HTTPException(429, "请求太快，请稍后再试")
       LAST_CALL[req.session_id] = now

    ② 输入校验
       如果 len(req.message.strip()) == 0 或 > 2000:
           raise HTTPException(400, "消息为空或过长")

    ③ 取会话并调用
       history = SESSIONS.setdefault(req.session_id, [])
       t0 = time.time()
       try:
           answer, steps = run_agent(req.message)
       except Exception as e:
           raise HTTPException(500, f"Agent 执行失败: {e}")
       elapsed_ms = int((time.time() - t0) * 1000)

    ④ 写回历史 + 截断
       history.append({"role": "user", "content": req.message})
       history.append({"role": "assistant", "content": answer})
       if len(history) > MAX_HISTORY: del history[:len(history) - MAX_HISTORY]

    ⑤ return ChatResponse(answer=answer, steps=steps, elapsed_ms=elapsed_ms)

    注意：现在 run_agent 每轮都是独立问答，历史没有真正传给模型。
    想加分就把 history 传给 Agent —— 但那需要改 Day5 的签名，
    先跑通，再优化。
    """
    raise HTTPException(501, "TODO 未完成：请按上面的 5 步实现 /chat")


@app.get("/sessions/{session_id}")
def get_session(session_id: str):
    """调试用：看看会话有没有真的保存住。"""
    history = SESSIONS.get(session_id, [])
    return {
        "session_id": session_id,
        "count": len(history),
        "last": history[-1] if history else None,
    }
