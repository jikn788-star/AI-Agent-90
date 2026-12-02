"""
Day 1 —— 跑通第一次大模型调用。

设计原则：不用任何 SDK，只用 requests，让你看见原始的 HTTP 报文长什么样。
（装了 openai 包会遮住这些细节，第 1 天就该看到真相）

运行：
    cd D:\\测试\\AI-Agent-90天\\code
    python day1_hello_llm.py

需要三个环境变量（PowerShell 设置一次即可）：
    LLM_API_KEY   : 你的 API Key
    LLM_BASE_URL  : 例如 https://api.deepseek.com/v1
    LLM_MODEL     : 例如 deepseek-chat

本机已确认：Python 3.12.13 + requests 2.34.2，无需安装任何东西。
"""

import json
import os
import time
from datetime import datetime
from pathlib import Path

import requests

API_KEY = os.environ.get("LLM_API_KEY", "").strip()
BASE_URL = os.environ.get("LLM_BASE_URL", "https://api.deepseek.com/v1").strip().rstrip("/")
MODEL = os.environ.get("LLM_MODEL", "deepseek-chat").strip()

# ↓↓↓ 今天练手：把这里改成你工作中的真实问题，重跑一次 ↓↓↓
QUESTION = "用一句话解释 Spring 的 @Transactional 在什么情况下会失效。"

OUT_FILE = Path(__file__).parent / "day1_output.txt"


def call_llm(question: str, system: str = "你是一个严谨的 Java 技术专家，回答直接、具体、不废话。") -> dict:
    """发一次 chat/completions 请求，返回原始 JSON。

    注意 messages 是个数组、有 role —— 这就是"模型无状态"的证明：
    它不认识你，每一次对话你都得把要它看到的一切重新喂进去。
    """
    payload = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": system},   # 人格与规则注入点
            {"role": "user", "content": question},   # 真正的用户输入
        ],
        "temperature": 0.3,   # 0 最保守，1 最发散。技术问答要低
        "max_tokens": 800,    # 防止它写小说，也是钱
    }
    resp = requests.post(
        f"{BASE_URL}/chat/completions",
        headers={
            "Authorization": f"Bearer {API_KEY}",
            "Content-Type": "application/json",
        },
        json=payload,
        timeout=90,
    )
    if resp.status_code != 200:
        raise RuntimeError(f"HTTP {resp.status_code}\n{resp.text[:800]}")
    return resp.json()


def main() -> None:
    if not API_KEY:
        print("=" * 60)
        print("还没设置 LLM_API_KEY。先做这一步，5 分钟：")
        print("=" * 60)
        print(r'''
在 PowerShell 里执行（把 sk-xxx 换成你的 key）：

[Environment]::SetEnvironmentVariable("LLM_API_KEY","sk-xxx","User")
[Environment]::SetEnvironmentVariable("LLM_BASE_URL","https://api.deepseek.com/v1","User")
[Environment]::SetEnvironmentVariable("LLM_MODEL","deepseek-chat","User")

然后【关掉 PowerShell 重开】，再跑本脚本。
''')
        raise SystemExit(1)

    print(f"模型   : {MODEL}")
    print(f"接口   : {BASE_URL}")
    print(f"问题   : {QUESTION}")
    print("-" * 60)

    t0 = time.time()
    try:
        data = call_llm(QUESTION)
    except requests.exceptions.ConnectionError:
        print("[网络错误] 连不上接口。检查：代理是否开着？base_url 是否写错？")
        raise SystemExit(1)
    except RuntimeError as e:
        print(f"[接口错误] {e}")
        raise SystemExit(1)

    elapsed = time.time() - t0
    answer = data["choices"][0]["message"]["content"]
    usage = data.get("usage", {})

    print(answer)
    print("-" * 60)
    print(f"耗时     : {elapsed:.2f}s")
    print(f"输入token: {usage.get('prompt_tokens')}")
    print(f"输出token: {usage.get('completion_tokens')}")
    print(f"合计     : {usage.get('total_tokens')}")

    # 产物落盘 —— 铁律二：每天必须留下产物
    record = (
        f"\n{'=' * 60}\n"
        f"时间: {datetime.now():%Y-%m-%d %H:%M:%S}\n"
        f"模型: {MODEL}\n"
        f"问题: {QUESTION}\n"
        f"{'-' * 60}\n"
        f"回答:\n{answer}\n"
        f"{'-' * 60}\n"
        f"耗时 {elapsed:.2f}s | tokens {usage.get('total_tokens')}\n"
    )
    with OUT_FILE.open("a", encoding="utf-8") as f:
        f.write(record)

    print(f"\n已追加写入: {OUT_FILE}")


if __name__ == "__main__":
    main()
