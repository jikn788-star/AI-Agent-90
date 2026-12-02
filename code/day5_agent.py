"""
Day 5 —— 不依赖任何框架，手写一个 Agent（ReAct 循环）。

运行：
    chcp 65001
    cd D:\\测试\\AI-Agent-90天\\code
    python day5_agent.py

核心认知：Agent = while 循环 + 工具 + 停止条件。
要填两处 TODO。
"""

import ast
import json
import operator
import os
import time

import requests

API_KEY = os.environ.get("LLM_API_KEY", "").strip()
BASE_URL = os.environ.get("LLM_BASE_URL", "https://api.deepseek.com/v1").strip().rstrip("/")
MODEL = os.environ.get("LLM_MODEL", "deepseek-chat").strip()

SYSTEM = (
    "你是一个会用工具解决问题的助手。"
    "能查工具就查工具，不要凭记忆回答时间和天气。"
    "工具返回失败时，如实告诉用户无法获取，不要编造。"
)

# ---------------- 工具 ----------------
_OPS = {ast.Add: operator.add, ast.Sub: operator.sub,
        ast.Mult: operator.mul, ast.Div: operator.truediv}


def get_time(city: str) -> str:
    return f"{city} 当前时间：2026-12-02 14:30（模拟数据）"


def calc(expression: str) -> str:
    def ev(node):
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.BinOp):
            return _OPS[type(node.op)](ev(node.left), ev(node.right))
        raise ValueError(f"不支持的表达式: {expression}")
    return str(ev(ast.parse(expression, mode="eval").body))


def get_weather(city: str) -> str:
    """故意会失败的工具：用来练 Agent 的容错。"""
    if city in ("火星", "月球"):
        raise RuntimeError(f"无法查询 {city} 的天气：该地点不在气象服务覆盖范围内")
    return f"{city} 天气：晴，12℃，东南风 2 级（模拟数据）"


TOOLS_SCHEMA = [
    {"type": "function", "function": {
        "name": "get_time", "description": "查询城市当前时间。用户问几点、日期时调用。",
        "parameters": {"type": "object", "properties": {
            "city": {"type": "string", "description": "城市名"}}, "required": ["city"]}}},
    {"type": "function", "function": {
        "name": "calc", "description": "计算四则运算。需要数学计算时调用。",
        "parameters": {"type": "object", "properties": {
            "expression": {"type": "string", "description": "只含数字和 + - * / ( ) 的表达式"}},
            "required": ["expression"]}}},
    {"type": "function", "function": {
        "name": "get_weather", "description": "查询城市天气。用户问天气、温度时调用。",
        "parameters": {"type": "object", "properties": {
            "city": {"type": "string", "description": "城市名"}}, "required": ["city"]}}},
]

TOOL_IMPL = {"get_time": get_time, "calc": calc, "get_weather": get_weather}


def execute_tool(name: str, args: dict) -> str:
    """工具执行一律包住异常，把错误文本当结果还给模型。"""
    if name not in TOOL_IMPL:
        return f"[工具执行失败] 没有名为 {name} 的工具"
    try:
        return str(TOOL_IMPL[name](**args))
    except Exception as e:
        return f"[工具执行失败] {type(e).__name__}: {e}"


# ============================================================
# TODO 1：实现 Agent 主循环
# ============================================================
def run_agent(question: str, max_steps: int = 5) -> tuple:
    """返回 (最终答案, 实际步数)。

    TODO 1 实现要点
    ------------------------------------------------------------
    messages = [system, user(question)]

    for step in range(1, max_steps + 1):
        ① POST 请求，带 tools=TOOLS_SCHEMA
        ② 取 message = choices[0].message
        ③ 如果 message 里【没有】 tool_calls:
               print(f"[第{step}步] 模型给出最终答案，结束")
               return message["content"], step
        ④ 有 tool_calls：把 message 原样 append 进 messages
           对每个 call：
               name = call["function"]["name"]
               args = json.loads(call["function"]["arguments"])
               结果 = execute_tool(name, args)
               print(f"[第{step}步] 调用 {name}({args}) → {结果}")
               append {"role":"tool","tool_call_id":call["id"],"content":结果}
        ⑤ 继续下一轮

    return "达到最大步数仍未得出结论，已停止（防止无限调用）", max_steps
    """
    raise NotImplementedError("TODO 1：实现 run_agent 主循环")


QUESTIONS = [
    "北京现在几点？",
    "北京现在几点，杭州天气怎么样，然后算一下 37*89+12 等于多少",
    "帮我查一下火星的天气，然后告诉我适不适合穿短袖",   # 陷阱题：工具会失败
]


def main() -> None:
    if not API_KEY:
        print("环境变量 LLM_API_KEY 未设置")
        raise SystemExit(1)

    for i, q in enumerate(QUESTIONS, 1):
        print("=" * 62)
        print(f"【第 {i} 题】{q}")
        print("-" * 62)
        t0 = time.time()
        try:
            answer, steps = run_agent(q)
        except NotImplementedError as e:
            print(f"[未完成] {e}")
            raise SystemExit(1)
        except Exception as e:
            print(f"[出错] {type(e).__name__}: {e}")
            continue
        print(f"\n答案: {answer}")
        print(f"步数: {steps} | 耗时 {time.time() - t0:.2f}s")

    print("=" * 62)
    print("第 3 题重点看：火星天气工具报错后，Agent 有没有崩？有没有编造？")


if __name__ == "__main__":
    main()
