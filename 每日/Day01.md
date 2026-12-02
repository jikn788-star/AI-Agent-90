# Day 1 · 让大模型回答你的第一个问题

⏱ 35 分钟 ｜ 难度 ★☆☆ ｜ 需要：一台能上网的电脑（环境已配好）

---

## ① 今天结束时，你手上会有的东西

1. 终端里**一次真实的模型回答**，附带耗时和 token 数
2. 文件 `code/day1_output.txt`，里面有你**两个问题的问答记录**
3. 一次 `git commit`（GitHub 上会多一个小绿点）

---

## ② 你今天获得的能力

**做完之后，这几句话你可以直接说：**

- "我能不依赖任何框架，用 Python 直接调用大模型 API"
- "我知道 token 是什么，一次问答花多少钱，10 块钱能跑多少次"

**对应的面试题（现在答不上来没关系，做完就懂了）：**

- token 是什么？跟字数有什么关系？
- 为什么大模型调用是"无状态"的？那多轮对话怎么实现的？
- `messages` 数组里的 `system` / `user` / `assistant` 分别是什么角色？

---

## ③ 做这 6 步

### 步骤 1（2 分钟）· 确认环境

打开 PowerShell（开始菜单搜 `PowerShell`），粘贴：

```powershell
echo $env:LLM_API_KEY
```

**应该看到**：一长串 `sk-1d1c9cb1...` 开头的字符。

**如果看到空白** → 说明开的是老窗口，关掉重开一个。还是空白就直接跳到最后第 ⑤ 节。

---

### 步骤 2（3 分钟）· 跑第一次调用

```powershell
chcp 65001
cd D:\测试\AI-Agent-90天\code
python day1_hello_llm.py
```

**应该看到**（顺序是这个）：

```
模型   : deepseek-chat
接口   : https://api.deepseek.com/v1
问题   : 用一句话解释 Spring 的 @Transactional 在什么情况下会失效。
------------------------------------------------------------
当方法不是通过 Spring 代理调用（如类内部自调用、private/final 方法...）时，@Transactional 会失效。
------------------------------------------------------------
耗时     : 1.60s
输入token: 37
输出token: 55
合计     : 92

已追加写入: D:\测试\AI-Agent-90天\code\day1_output.txt
```

> `chcp 65001` 是为了让中文不乱码。看到乱码就是漏了这行，重开窗口再跑一次。

---

### 步骤 3（10 分钟）· 换成你自己的问题 ⭐ 最重要

这一步不能省。**它把"学 AI"和"你的工作"焊在一起**，明天你才会主动打开它。

用记事本或 VSCode 打开：

```
D:\测试\AI-Agent-90天\code\day1_hello_llm.py
```

找到**第 33 行左右**，这一行：

```python
QUESTION = "用一句话解释 Spring 的 @Transactional 在什么情况下会失效。"
```

**把引号里的内容换成你上班时真被卡住过的问题。** 想不到就用这个：

```python
QUESTION = "线上接口 P99 从 80ms 突然涨到 2s，我该按什么顺序排查？给我具体命令。"
```

保存文件，回到 PowerShell 再跑一次：

```powershell
python day1_hello_llm.py
```

**应该看到**：终端打出新回答，并且这次耗时会比上次长（问题更复杂，token 更多）。

---

### 步骤 4（5 分钟）· 看懂那三个数字

打开 `code\day1_output.txt`，里面现在有**两段**问答记录（第一次 + 你刚才那次）。

看最后那次记录末尾的数字，然后算一笔账：

| 数字 | 含义 |
|---|---|
| 耗时 1.60s | 从发请求到收完回答的真实延迟 |
| 输入 token 37 | 你发出去的内容（系统提示 + 问题）被切成 37 个 token |
| 输出 token 55 | 模型生成的内容有 55 个 token |

**成本算给你看**：DeepSeek 按输入 2 元/百万 token、输出 8 元/百万 token 计费。

- 这一次：37 ÷ 100 万 × 2 + 55 ÷ 100 万 × 8 ≈ **0.0005 元**
- 换算：**充 10 元，够你跑大约 2 万次这种问答**

> 记住这个换算。以后你做的 AI 应用要回答"上线后一个月多少钱"，就是从这一步开始的。

---

### 步骤 5（10 分钟）· 用 ask.py 问三个真实问题

`code\ask.py` 是给你准备的顺手工具：一条命令问模型，回答是流式打出来的（一个字一个字蹦）。

依次粘贴这三条：

```powershell
python ask.py "我做的项目里用到了 Redis 分布式锁，面试官会从哪些角度深挖？列 5 个"
```

```powershell
python ask.py "用 3 行 Python 演示 dict 和 Java 的 HashMap 在并发下行为差异"
```

```powershell
python ask.py "我大专学历、自考本科在读，投 AI 应用开发岗，简历第一屏该放什么？"
```

**应该看到**：回答逐字打出来，最后一行是 `[首字 0.69s | 总耗时 1.18s | 输出 64 字]`。

> 第三条是故意让你问的：**从现在开始练"判断答案质量"**——它说的和我给你的建议，你自己比一比。

---

### 步骤 6（5 分钟）· 提交你的第一天

```powershell
cd D:\测试\AI-Agent-90天
git add -A
git commit -m "day1: 跑通首次调用，换成我工作中的真实问题"
git push
```

**应该看到**：`main -> main` 一行。

然后打开 https://github.com/jikn788-star/AI-Agent-90/commits/main ，能看到你今天的提交。

---

## ④ 怎么算做对了

全部打勾才算完成 Day 1：

- [ ] 步骤 1 看到了 `sk-` 开头的 key
- [ ] 步骤 2 终端出现了"耗时""输入token""输出token"三行
- [ ] 步骤 3 **改过** `QUESTION`，并且跑出了第二段回答
- [ ] `day1_output.txt` 里有**两段**问答记录
- [ ] 步骤 5 三条 `ask.py` 命令都跑出了结果
- [ ] `git log` 能看到你今天新加的 commit

---

## ⑤ 卡住了看这里

| 你看到的 | 原因 | 怎么办 |
|---|---|---|
| `echo $env:LLM_API_KEY` 是空白 | 终端是设置变量之前开的 | 关掉 PowerShell 重开；还不行就重设一次：`[Environment]::SetEnvironmentVariable("LLM_API_KEY","你的key","User")` |
| 中文显示成一堆 `锟斤拷` | 控制台编码 | 先执行 `chcp 65001` 再跑 |
| `'python' 不是内部或外部命令` | Python 不在 PATH | 执行 `where.exe python` 看路径；不行就贴给我 |
| `HTTP 401` | key 不对或没读到 | 回步骤 1 检查 |
| `HTTP 402` 或余额提示 | DeepSeek 余额不足 | 去 platform.deepseek.com 充 10 元 |
| `ConnectionError` / `11001` | 网络或代理 | 关掉代理软件再试；公司网络可能墙了，用手机热点 |
| `ModuleNotFoundError: requests` | 换了 Python 解释器 | `python -m pip install requests` |
| 跑完没生成 `day1_output.txt` | 脚本用的是相对自身路径，应该会生成在同目录 | 检查 `code\` 目录下有没有 |

**任何报错卡超过 10 分钟：把那几行红字原样贴给我。** 不要自己硬扛。

---

## ⑥ 做完之后（可选，2 分钟）

在 [`打卡表.md`](../打卡表.md) 的 Day 1 行打个勾，写一句你今天学到的。

然后打开 [`每日/Day02.md`](Day02.md) 看一眼明天要做什么，就可以收工了。
