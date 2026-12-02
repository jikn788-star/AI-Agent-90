"""
ask —— 一条命令问模型任何问题，带流式输出。

用法：
    python ask.py 你的问题
    python ask.py "帮我解释一下 ThreadLocal 内存泄漏"
    python ask.py -s "你是一个严格的代码评审员" "看看这段代码有什么问题：..."

这一步的意义：让"向模型提问"变成像 `dir` 一样顺手的命令。
从今天起，你遇到 Java/AI 的任何疑问，先用它问一遍，再看我的回答——你会更快建立独立判断。
"""

import json
import os
import sys
import time

import requests

API_KEY = os.environ.get("LLM_API_KEY", "").strip()
BASE_URL = os.environ.get("LLM_BASE_URL", "https://api.deepseek.com/v1").strip().rstrip("/")
MODEL = os.environ.get("LLM_MODEL", "deepseek-chat").strip()

DEFAULT_SYSTEM = "你是一个严谨的资深工程师，回答直接、具体、可执行，给代码而不给空话。"


def main() -> None:
    args = sys.argv[1:]
    if not args or args[0] in ("-h", "--help"):
        print(__doc__)
        return

    system = DEFAULT_SYSTEM
    if args[0] in ("-s", "--system"):
        if len(args) < 3:
            print("用法: python ask.py -s \"系统提示\" \"问题\"")
            return
        system = args[1]
        question = " ".join(args[2:])
    else:
        question = " ".join(args)

    if not API_KEY:
        print("环境变量 LLM_API_KEY 未设置。先运行 Day1 的准备步骤。")
        raise SystemExit(1)

    payload = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": question},
        ],
        "temperature": 0.3,
        "stream": True,          # 关键：流式，边生成边返回
    }

    t0 = time.time()
    first_token_at = None
    chunks = []

    with requests.post(
        f"{BASE_URL}/chat/completions",
        headers={"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"},
        json=payload,
        stream=True,
        timeout=120,
    ) as resp:
        if resp.status_code != 200:
            print(f"HTTP {resp.status_code}\n{resp.text[:500]}")
            raise SystemExit(1)

        # SSE 协议：每行以 "data: " 开头，最后是 data: [DONE]
        for raw in resp.iter_lines(decode_unicode=True):
            if not raw or not raw.startswith("data: "):
                continue
            data = raw[6:]
            if data == "[DONE]":
                break
            try:
                delta = json.loads(data)["choices"][0]["delta"]
            except (KeyError, json.JSONDecodeError):
                continue
            piece = delta.get("content")
            if piece:
                if first_token_at is None:
                    first_token_at = time.time() - t0
                chunks.append(piece)
                sys.stdout.write(piece)
                sys.stdout.flush()

    total = time.time() - t0
    print()
    ttft = f"{first_token_at:.2f}s" if first_token_at else "n/a"
    print(f"\n[首字 {ttft} | 总耗时 {total:.2f}s | 输出 {len(''.join(chunks))} 字]")


if __name__ == "__main__":
    main()
