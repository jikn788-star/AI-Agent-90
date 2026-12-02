"""
Day 3 —— 流式输出 + 会记住上下文的命令行聊天工具。

运行：
    chcp 65001
    cd D:\\测试\\AI-Agent-90天\\code
    python day3_chat.py

命令：/clear 清空历史   /exit 退出
要填两处：TODO 1（流式解析）、TODO 2（上下文裁剪）
"""

import json
import os
import sys

import requests

API_KEY = os.environ.get("LLM_API_KEY", "").strip()
BASE_URL = os.environ.get("LLM_BASE_URL", "https://api.deepseek.com/v1").strip().rstrip("/")
MODEL = os.environ.get("LLM_MODEL", "deepseek-chat").strip()

MAX_CHARS = 3000   # 超过这个长度就裁剪

history = [{"role": "system", "content": "你是一个严谨的资深工程师，回答直接具体，中文。"}]


def stream_once(messages: list) -> str:
    """发流式请求，边收边打印，返回完整回答。

    TODO 1：实现 SSE 解析
    ------------------------------------------------------------
    请求体里加 "stream": True，requests 用 stream=True，
    然后逐行读 resp.iter_lines(decode_unicode=True)，每行长这样：

        data: {"choices":[{"delta":{"content":"当"}}]}
        data: [DONE]

    要做四件事：
      ① 跳过空行和不是以 "data: " 开头的行
      ② 切掉前缀 "data: "（前 6 个字符）
      ③ 内容等于 "[DONE]" 就 break（不 break 会读到空数据）
      ④ json.loads 后取 choices[0].delta.get("content")，
         取到就用 sys.stdout.write 打印并 flush，同时拼进完整回答

    报错排查：如果不逐字显示 -> 漏了 flush；KeyError -> 用了 ["content"] 而不是 get("content")
    """
    raise NotImplementedError("TODO 1 未完成：实现流式 SSE 解析")


def trim_history() -> None:
    """上下文裁剪：总字符数超过 MAX_CHARS 时，从最早的一轮开始删。

    TODO 2：实现裁剪
    ------------------------------------------------------------
    规则：
      ① 永远保留 history[0]（system 消息）
      ② 从 history[1] 开始，删掉最早的一条，直到总长度 <= MAX_CHARS
      ③ 至少要保留最近 3 轮（6 条）作为保底，别删到只剩 system

    伪代码：
        while 总长度 > MAX_CHARS and len(history) > 7:
            del history[1]
        打印一行提示：[裁剪] 当前上下文 X 条 / Y 字
    """
    raise NotImplementedError("TODO 2 未完成：实现上下文裁剪")


def main() -> None:
    if not API_KEY:
        print("环境变量 LLM_API_KEY 未设置")
        raise SystemExit(1)

    print(f"模型 {MODEL} ｜ /clear 清空 ｜ /exit 退出")
    print("-" * 50)

    while True:
        try:
            user_input = input("\n你 > ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n再见")
            break

        if not user_input:
            continue
        if user_input == "/exit":
            print("再见")
            break
        if user_input == "/clear":
            global history
            history = history[:1]
            print("[已清空历史]")
            continue

        history.append({"role": "user", "content": user_input})
        trim_history()

        print("AI > ", end="", flush=True)
        try:
            answer = stream_once(history)
        except NotImplementedError as e:
            print(f"\n[未完成] {e}")
            break
        except Exception as e:
            print(f"\n[出错] {type(e).__name__}: {e}")
            history.pop()      # 失败就把这轮输入撤掉，保持历史干净
            continue

        history.append({"role": "assistant", "content": answer})
        print(f"\n[历史 {len(history)} 条]")


if __name__ == "__main__":
    main()
