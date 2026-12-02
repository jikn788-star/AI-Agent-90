"""
Day 4 —— Function Calling：让模型自己决定调你写的函数。

运行：
    chcp 65001
    cd D:\\测试\\AI-Agent-90天\\code
    python day4_tools.py

要填三处 TODO。跑完会生成 day4_raw.json（原始报文，必须读两遍）。
"""

import ast
import json
import operator
import os
import time
from pathlib import Path

import requests

API_KEY = os.environ.get("LLM_API_KEY", "").strip()
BASE_URL = os.environ.get("LLM_BASE_URL", "https://api.deepseek.com/v1").strip().rstrip("/")
MODEL = os.environ.get("LLM_MODEL", "deepseek-chat").strip()

QUESTION = "北京时间现在几点？顺便算一下 (37*89+12)/4"

# ============================================================
# 给模型看的工具说明书（JSON Schema）
# 注意 description：模型靠它判断"什么时候该调这个工具"
# ============================================================
TOOLS_SCHEMA = [
    {
        "type": "function",
        "function": {
            "name": "get_time",
            "description": "查询指定城市的当前时间。当用户问现在几点、日期、时间时调用。",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {"type": "string", "description": "城市名，例如 北京"},
                },
                "required": ["city"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "calc",
            "description": "计算四则运算表达式。当用户需要做数学计算时调用。",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {"type": "string", "description": "只含数字和 + - * / ( ) 的表达式"},
                },
                "required": ["expression"],
            },
        },
    },
]


# ============================================================
# TODO 1：实现两个工具函数
# ============================================================
def get_time(city: str) -> str:
    """返回模拟时间即可，重点是让链路通。"""
    raise NotImplementedError("TODO 1a：实现 get_time")


_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
}


def calc(expression: str) -> str:
    """安全计算四则运算。禁止用 eval —— 参数是模型生成的，等于把外部输入丢进 eval。"""
    raise NotImplementedError("TODO 1b：实现 calc（用 ast，参考任务卡 Day4 步骤 2）")


TOOL_IMPL = {"get_time": get_time, "calc": calc}


def execute_tool(name: str, args: dict) -> str:
    """执行工具，任何异常都转成字符串还给模型 —— 让模型看见错误，它才会换方法。"""
    try:
        return str(TOOL_IMPL[name](**args))
    except Exception as e:
        return f"[工具执行失败] {type(e).__name__}: {e}"


# ============================================================
# TODO 2：实现两轮调用
# ============================================================
def chat_with_tools(question: str) -> str:
    """第 1 轮让模型决定调工具，第 2 轮把结果塞回去拿最终答案。

    TODO 2 实现要点（少一个就报错）：
      ① 第 1 轮请求带 tools=TOOLS_SCHEMA
      ② 如果 choices[0].message 里有 tool_calls：
         - 把这条 assistant 消息【原样】追加进 messages（含 tool_calls 字段）
         - 逐个执行，把结果以 {"role":"tool","tool_call_id":id,"content":结果} 追加
      ③ 再发一次请求（这次可以不带 tools），得到最终答案
      ④ 把两次的 request/response 都存进 day4_raw.json
    """
    raise NotImplementedError("TODO 2：实现两轮工具调用")


def main() -> None:
    if not API_KEY:
        print("环境变量 LLM_API_KEY 未设置")
        raise SystemExit(1)

    print(f"模型: {MODEL}")
    print(f"问题: {QUESTION}")
    print("-" * 50)

    t0 = time.time()
    try:
        answer = chat_with_tools(QUESTION)
    except NotImplementedError as e:
        print(f"[未完成] {e}")
        raise SystemExit(1)
    except Exception as e:
        print(f"[出错] {type(e).__name__}: {e}")
        raise SystemExit(1)

    print(f"\n最终回答:\n{answer}")
    print("-" * 50)
    print(f"耗时 {time.time() - t0:.2f}s")
    raw = Path(__file__).parent / "day4_raw.json"
    if raw.exists():
        print(f"原始报文: {raw}  ← 打开它，从头读两遍")


if __name__ == "__main__":
    main()
