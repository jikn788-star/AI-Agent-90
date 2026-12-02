"""
Day 2 —— 强制结构化输出（让模型吐出程序能消费的数据）

这是从"用 ChatGPT 的人"变成"做 AI 应用的人"的分水岭。
Agent 的每一个动作（决定调哪个工具、传什么参数）本质都是结构化输出。

任务：
  1. 补完 3 处 TODO
  2. 跑通 3 段不同 JD 的解析
  3. 跑 day2_break.py，看模型被恶意输入搞坏时的真实行为

运行：
    chcp 65001
    cd D:\\测试\\AI-Agent-90天\\code
    python day2_json.py
"""

import json
import os
import time

import requests

API_KEY = os.environ.get("LLM_API_KEY", "").strip()
BASE_URL = os.environ.get("LLM_BASE_URL", "https://api.deepseek.com/v1").strip().rstrip("/")
MODEL = os.environ.get("LLM_MODEL", "deepseek-chat").strip()

# ============================================================
# TODO 1：写系统提示词，把模型压成一台"只输出 JSON 的机器"
#
# 必须包含这四件事，缺一个它就会多说话：
#   ① 角色：你是一个简历/JD 解析器
#   ② 输出格式：只输出 JSON 对象，不要任何解释、不要 markdown 代码块
#   ③ 字段定义：title(string) / skills(string数组) / years_experience(number) / city(string)
#   ④ 缺失处理：字段不存在时填 null，禁止编造
# ============================================================
SYSTEM_PROMPT = """
在这里写你的系统提示词（写完把这三行注释删掉）
"""

# 测试样本：3 段不同写法的 JD，第三段故意信息残缺
SAMPLES = [
    """【急聘】Java 后端开发工程师
要求：3年以上经验，精通 Spring Boot、MyBatis，熟悉 MySQL 与 Redis；
工作地点：杭州；有微服务与高并发经验优先。""",

    """AI 应用开发（LLM 方向）
- 负责 RAG 系统与 Agent 编排
- 要求熟悉 Python、FastAPI、LangChain、向量数据库
- 5 年以内经验均可，Base 深圳""",

    """招个后端的，能干活就行。""",   # 故意残缺：看它会不会编造
]


def extract_json(text: str) -> dict:
    """从模型返回里抠出 JSON。

    TODO 2：模型经常不听话，返回这种形式：
        ```json
        {"title": "..."}
        ```
    或者前面加一句"好的，解析结果如下："。
    请在这里做三件事：
        ① 去掉 markdown 代码块围栏（```json 和 ```）
        ② 找到第一个 { 和最后一个 }，截取中间部分
        ③ json.loads 解析，失败时抛 ValueError
    """
    raise NotImplementedError("TODO 2 未完成")


def parse_jd(jd_text: str, retries: int = 2) -> dict:
    """调模型 + 解析 + 失败重试。

    TODO 3：实现重试
      - 最多尝试 retries+1 次
      - 每次失败时打印第几次失败、失败原因
      - 全部失败就抛出最后一次的异常

    提示：这里是你要理解的核心 —— 结构化输出不是 100% 可靠的，
    "重试 + 校验"是所有生产级 LLM 应用的标配，跟 HTTP 重试一个道理。
    """
    raise NotImplementedError("TODO 3 未完成")


def main() -> None:
    if not API_KEY:
        print("环境变量 LLM_API_KEY 未设置")
        raise SystemExit(1)

    for i, jd in enumerate(SAMPLES, 1):
        print("=" * 60)
        print(f"样本 {i}: {jd[:40].replace(chr(10), ' ')}...")
        t0 = time.time()
        try:
            data = parse_jd(jd)
        except NotImplementedError as e:
            print(f"[未完成] {e}")
            raise SystemExit(1)
        except Exception as e:
            print(f"[失败] {type(e).__name__}: {e}")
            continue
        print(f"[成功] {time.time() - t0:.2f}s")
        print(json.dumps(data, ensure_ascii=False, indent=2))

        # 类型校验 —— 生产级代码必须做这一步，不能信任模型输出
        assert isinstance(data.get("skills"), list), "skills 必须是数组"
        print("[校验] 类型检查通过")

    print("=" * 60)
    print("三个样本跑完。注意样本 3：它有没有编造字段？这就是幻觉的起点。")


if __name__ == "__main__":
    main()
