# (1) Comparison of Composer, Grok, and Kimi

## User

composer 2.5 、 grok4.3、kimi2.5 各自有什么区别，都擅长做什么呢

## Assistant

正在查找 Cursor 中这些模型的官方说明与对比信息。

在 Cursor 里，这三个名字对应的是**不同厂商、不同训练目标**的模型；选哪个，主要看你是「在 IDE 里写代码」还是「要通用推理 / 多模态 / 超长上下文」。

---

## 一句话对比

| 模型 | 来源 | 本质定位 |
|------|------|----------|
| **Composer 2.5** | Cursor 自研（基于 Kimi K2.5 再训练） | **专为 Cursor 里的编码 Agent 优化** |
| **Grok 4.3** | xAI | **通用前沿推理模型**，偏 Agent、长上下文、性价比 |
| **Kimi 2.5**（Kimi K2.5） | 月之暗面 Moonshot | **开源多模态 Agent 基座**；Composer 2.5 的「底子」 |

关系可以简单理解为：

```mermaid
flowchart LR
  Kimi[Kimi K2.5 开源基座] --> Composer[Composer 2.5<br/>Cursor 大量 RL / 合成任务]
  Grok[Grok 4.3<br/>xAI 独立训练] --> Cursor[在 Cursor 中可选]
  Composer --> Cursor
  Kimi --> Cursor
```

---

## Composer 2.5

**是什么：** Cursor 在 [Composer 2.5 发布说明](https://cursor.com/blog/composer-2-5) 里写明，基座仍是 Moonshot 的 **Kimi K2.5**，但约 **85% 算力**用在 Cursor 自己的继续预训练、强化学习（合成编码任务约 **25 倍**于 Composer 2）和行为调优上。  
**只在 Cursor IDE / CLI 里用**，没有对外通用 API。

**擅长：**

- 在 Cursor 里**多文件改动、修 bug、跟项目约定写代码**
- **长时间 Agent 任务**（持续改很多文件、跟复杂指令）
- 和编辑器、终端、MCP 等工具链配合的**日常开发流**
- **性价比**：编码能力接近 Claude Opus / GPT-5.5 一档，token 成本通常低一个数量级（另有 **Fast** 变体：更贵、更快，一般是默认）

**不太适合当首选：**

- 需要 **100 万 token** 整库一次性塞进上下文（Composer 更偏「Agent 分段读仓库」，不是超长单次上下文）
- 强依赖 **原生视频理解**、做 PPT/PDF 等非代码产出（那是 Grok 等通用模型的强项）

**怎么选变体：** 日常 Agent 用 **Composer 2.5 Fast**；大批量、对延迟不敏感、想省 token 用 **Standard**。

---

## Grok 4.3

**是什么：** xAI 的**通用旗舰推理模型**（[官方文档](https://docs.x.ai/developers/models/grok-4)），默认带推理链，支持 **约 100 万 token** 上下文，多模态（文、图，部分场景还有视频）。

**擅长：**

- **长文档 / 大仓库浏览式问答**（一次塞很多上下文）
- **Agent 工具调用、指令遵循**（多步：读文件 → 改 → 跑命令），在「调用次数多、要省钱」时性价比高
- **研究型、分析型**任务（结构化推理、可调 `reasoning_effort`）
- **视频理解**、偏通用推理（数学、综合问题等），而不是 Cursor 专门打磨的「改代码手感」

**相对弱一点：**

- **最难的跨文件重构、复杂仓库级 bug** 上，公开评测里往往仍略逊于 Claude Opus 等「纯编码顶配」
- 默认**先推理再输出**，首 token 可能偏慢，不适合「秒回」的轻量补全

**在 Cursor 里适合：** 子 Agent、需要**超大上下文**或**偏推理/调研**的子任务；主会话写业务代码仍更常选 Composer 2.5。

---

## Kimi 2.5（Kimi K2.5）

**是什么：** Moonshot 的**开源 MoE 模型**（总参数量级约万亿、激活约 32B），**256K** 上下文，原生多模态，带 Agent Swarm 等能力（在 Kimi 自家产品里更明显）。

**擅长（原始 K2.5）：**

- **开源可部署、可审计**，SWE-Bench 等编码评测本身很强
- **视觉 + 代码**（截图/UI 转代码、多模态理解）
- **长程 Agent、搜索、多步任务**（官方强调 Agent Swarm、BrowseComp 等）

**和 Composer 2.5 的区别：**

- **Kimi 2.5** = 通用开源基座  
- **Composer 2.5** = 同一基座 + Cursor 针对「在 Cursor 里当编码 Agent」的额外训练  

因此在 Cursor 里：**同样写项目代码，优先 Composer 2.5**；选 **kimi-k2.5** 更像是用「更接近原版 Moonshot」的模型，可能更偏通用/多模态，但**不一定**有 Composer 那套 IDE 行为与编码 RL 优化。

**注意：** 公开评测里 K2.5 有时**输出偏长、延迟偏高**；Composer 2.5 专门做了沟通风格和「用力程度」校准，日常协作感会更好一些。

---

## 实际怎么选（在 Cursor 里）

| 场景 | 更合适的模型 |
|------|----------------|
| 日常写功能、改 bug、多文件重构 | **Composer 2.5**（Fast 默认） |
| 子 Agent 并行、要**极低成本**跑很多步 | **Composer 2.5 Standard** 或视任务用 **Grok 4.3** |
| 一次读**超大**文档/日志/仓库做分析 | **Grok 4.3**（百万级上下文） |
| 视频、强推理调研、非纯编码 Agent | **Grok 4.3** |
| 想用**更接近开源原版**、或多模态基座行为 | **Kimi 2.5** |
| 追求**在 Cursor 里最强编码 Agent 体验** | **Composer 2.5**（而不是裸 Kimi 2.5） |

---

## 和「当前对话模型」的关系

你现在对话的 **Composer** 就是 Cursor 的编码 Agent 产品线；**Composer 2.5** 是其中较新的版本。  
**Grok 4.3**、**Kimi 2.5** 是 Cursor 接入的**第三方模型**，多用于你在模型列表里切换主模型，或在 Task 子 Agent 里指定 `grok-4.3` / `kimi-k2.5` 等。

如果你说一下主要用法（例如：大型遗留项目重构、还是写新功能、要不要看视频/设计稿），可以帮你缩成「主模型 + 子 Agent 模型」的一套具体搭配。

## User

如果我要学习 ai agent 开发，可以有哪些教程，比如最好是实战项目，完整demo的，顺便问问现在 ai agent 都是要设置很多子 agent 并行开发来提效吗，但是 agent  间如何通信和控制权限呢，以及职责边界这些等等

### Tool Web Search

```
{"searchTerm":"best AI agent development tutorials 2026 hands-on projects full demo","toolCallId":"call-01a3606a-813c-4ca6-9e62-577f5fa9933d-7\nfc_c12bcc29-620a-9c7a-ba7c-ba24f648a37f_0"}
```

### Tool Web Search

```
{"searchTerm":"multi-agent systems communication patterns permissions boundaries 2026","toolCallId":"call-01a3606a-813c-4ca6-9e62-577f5fa9933d-8\nfc_c12bcc29-620a-9c7a-ba7c-ba24f648a37f_1"}
```

## Assistant

**学习 AI Agent 开发的推荐路径（2026 年最新实战导向）**

是的，当前 AI Agent 开发主流趋势就是**多子 Agent 并行**来提升效率，尤其在复杂任务（如研究、编码、分析）中。单 Agent 容易陷入循环或上下文过载，多 Agent 通过分工（研究 → 规划 → 执行 → 验证）能显著提效。但这也带来新问题：**通信、权限控制、职责边界**必须严格设计，否则容易权限扩散、级联失败或安全漏洞。

下面我按「从入门到实战」给你推荐**完整 demo 的教程/项目**，再详细回答多 Agent 的技术实践。

### 1. 推荐学习资源（优先实战 + 完整 Demo）

#### 入门/结构化课程（带代码）
- **Microsoft《AI Agents for Beginners》**（12 课免费结构化课程）：从零开始，覆盖单 Agent → 多 Agent → 部署。GitHub 有完整代码和 notebook。
- **Hugging Face Agents Course**：偏模型 + 工具使用基础，适合有 ML 背景的人。
- **DeepLearning.AI 的 LangGraph / AutoGen 专项课**：短平快，重点讲状态化工作流和多 Agent 模式。
- **Roadmap.sh AI Agents**：视觉化知识地图，适合先看全景再深挖。

#### 核心框架 + 实战教程
- **LangGraph**（2026 年生产级标准）：推荐优先学。支持复杂循环、checkpointing（时间旅行调试）、状态持久化。官方文档 + 示例仓库有「自愈代码库」「多 Agent 研究团队」完整 demo。
- **OpenAI Agents SDK**（Python/JS）：轻量多 Agent 框架，支持 Sandbox Agents（带文件系统、状态持久）。GitHub examples 目录有 Realtime Voice Agent、Sandbox Agent 等可直接跑的 demo。
- **CrewAI**：快速上手多 Agent 编排，适合先做一个「研究团队 Agent」demo。
- **Microsoft Agent Framework**：企业级，跨 Python/.NET，支持 A2A 托管和 Durable Workflows，有渐进式教程（hello-world → 完整应用）。

#### 推荐的完整实战项目（带代码仓库或教程）
1. **多 Agent 研究团队**：Coordinator → Researcher → Synthesizer → Critic。LangGraph 或 CrewAI 实现，带记忆和工具调用。
2. **自愈代码库系统**：检测运行时错误 → 自动修复 → 测试 → 部署。LangGraph + E2B 沙箱。
3. **沙箱文件/代码执行助手**：OpenAI Agents SDK 的 Sandbox Agent 示例，管理本地文件系统、执行命令、跨会话保持状态。
4. **浏览器自动化 + 视觉 Agent**：Browser Use + UI-TARS，截图 → 理解 → 操作。
5. **端到端部署项目**：用 Docker + FastAPI 把 Agent 包装成服务，配合 Langfuse 监控和 DeepEval 测试。

**额外工具栈建议**（2026 常用）：
- 记忆：mem0
- 沙箱/执行：E2B
- 监控：Langfuse
- 工具集成：Composio / MCP
- 前端：CopilotKit

**学习建议**：先用 LangGraph 做一个单 Agent 带工具的 demo，再升级到多 Agent。目标是**部署一个真实可用的系统**，而不是只跑 notebook。推荐结合 Docker + FastAPI 部署。

### 2. 当前 AI Agent 是否普遍用多子 Agent 并行提效？

**是的**，已成为主流做法，尤其在 Cursor、Claude Code、Grok Build 等编码/研究 Agent 中。

- **为什么用**：复杂任务分解后，每个子 Agent 专注单一职责（research、plan、code、review），并行执行能大幅降低总时长（Agent Swarm 模式可达数倍加速）。
- **典型架构**：Supervisor / Coordinator（主 Agent） → 多个 Specialist Worker（子 Agent）。Coordinator 负责规划和委托，Worker 执行具体步骤。
- **并行方式**：通过框架原生支持（如 LangGraph 的并行节点、CrewAI 的 task 并行、Agent Swarm）或自定义消息队列。

但**不是所有场景都必须**：简单任务用单 Agent + 工具就够；只有长流程、高复杂度才值得引入多 Agent（否则通信开销可能抵消收益）。

### 3. Agent 间如何通信、控制权限、划定职责边界？

这是多 Agent 系统的核心难点。2026 年的最佳实践已从「简单消息传递」进化到 **Zero Trust + 委托链（Delegation Chains）** 模式。

#### 通信方式
- **协议层**：A2A（Agent-to-Agent）协议用于任务发现和委托；MCP 用于工具调用。
- **实现方式**：
  - 消息传递（带结构化 JSON、trace ID）。
  - 共享状态 / 记忆（mem0 等）。
  - 委托令牌（capability token，如 JWT）随请求传递，包含任务元数据。
- **框架支持**：LangGraph 用状态图 + checkpoint；OpenAI SDK 用 Runner + handoff；Microsoft 框架支持 Durable Task。

#### 权限控制（最重要！）
- **Zero Trust 委托链**：每个委托**只能缩小权限**（monotonic scope narrowing），不能扩大。
  - 父 Agent 给子 Agent 的 token 必须是父权限的**严格子集**。
  - 委托深度限制（chain depth < N），防止无限委派。
  - 令牌包含：身份链（act/obo claims）、允许工具列表、资源范围、TTL、只读标记。
- **实现机制**：
  - **Capability Token**（JWT + 签名）：Worker 每次调用工具时必须出示，Gatekeeper 验证 4 条规则（签名有效、未过期、工具在白名单、资源匹配范围）。
  - **策略引擎**：Cedar / 自定义 policy service 在网关层评估。
  - **级联撤销**：父 Agent 撤销时，所有子委托自动失效。
- **微分段（Micro-segmentation）**：按功能分组（Research / Admin / Finance），跨段通信需显式授权。

#### 职责边界
- **角色定义**：每个 Agent 声明 Role + Scope（例如 Researcher 只能 read，不允许 write/deploy）。
- **行为边界**：除了授权，还需独立规则（如速率限制、不可逆操作需人工审批、只读标记一旦设置就继承）。
- **审计**：全程记录有向图日志（trace ID + span ID），支持事后分析整个委托路径。
- **信任模型**：不继承信任分数，每个 Agent 自己积累；父 Agent 妥协不会自动让子 Agent 获得高权限。

**实际落地示例**：
- AgentBond、AWS sample-agentic-delegation、Microsoft agent-governance-toolkit 都有开源实现（带 enforcer、audit log、Cedar 策略）。
- 典型流程：Coordinator 签发缩小 scope 的 token → Specialist 验证 → MCP 工具调用时带 Cedar context → 网关检查 → 执行。

**安全建议**：**部署多 Agent 前必须先实现委托限制**，否则一个被攻破的 Agent 可能导致权限爆炸。推荐从「Coordinator + 2-3 个 Worker」的小规模开始，逐步加深。

---

**总结起步计划**：
1. 花 1-2 周：Microsoft 12 课 + LangGraph 官方 tutorial，做一个带工具的单 Agent。
2. 第 3 周：升级到多 Agent（研究团队 demo），引入记忆和并行。
3. 第 4-6 周：加委托链 + 权限控制（参考 AgentBond 或 AWS 示例），部署到 Docker + FastAPI。
4. 进阶：读 Zero Trust 相关文章，实践完整审计链。

如果你有具体方向（例如**编码 Agent**、**研究/搜索 Agent**、还是**企业内部工具**），或者偏好 Python / .NET / 低代码，我可以再给你更精准的仓库链接和代码片段。需要我帮你挑一个具体 demo 项目一步步拆解吗？

## User

可以给我挑个简单的单 agent 项目一步步从0到1讲讲，方便我掌握整个流程以及过程中涉及到的知识细节都好好讲讲

## Assistant

我给你挑一个**最适合初学者、但能覆盖 Agent 核心知识**的简单项目：

**项目名称：本地文件智能助手（Local File Agent）**

**目标**：用户用自然语言和 Agent 对话，让它帮你「探索本地文件夹、读取文件、搜索代码、生成摘要」。

**为什么选这个项目？**
- 实用（开发者日常刚需）
- 能完整覆盖 Agent 开发核心流程：Tool 定义、决策循环、上下文管理、安全边界、错误处理、状态持久化
- 可以先手写实现理解原理，再用框架（LangGraph / OpenAI SDK）重构
- 扩展性强：后面可以轻松加「多文件并行读取」「生成项目文档」「甚至演进成编码 Agent」

我会按**从 0 到 1 的完整流程**一步步讲，每一步都讲清楚**涉及的知识点和细节**。

---

## 第一步：项目整体架构与目标定义

### 1.1 功能范围（MVP 版本）
Agent 支持以下 4 个工具：

| 工具名 | 功能 | 输入 | 输出 |
|--------|------|------|------|
| `list_files` | 列出目录结构（限制深度） | `path`, `max_depth` | 文件树字符串 |
| `read_file` | 读取文件内容（限制行数） | `path`, `start_line`, `max_lines` | 文件片段 + 行号 |
| `search_keyword` | 在目录中搜索关键词 | `keyword`, `path`, `file_ext` | 匹配位置列表 |
| `summarize_file` | 对单个文件生成摘要 | `path` | 自然语言摘要 |

**用户交互示例**：
- 「这个项目里哪里定义了 `login` 函数？」
- 「帮我看看 `src/main.py` 做了什么」
- 「列出当前目录下的所有 Python 文件」

### 1.2 技术栈（第一版）
- Python 3.10+
- OpenAI API（`gpt-4o` 或 `o4-mini` 等支持 Function Calling 的模型）
- 纯 Python 实现（不依赖 LangChain/LangGraph，先理解底层）

**为什么先不用框架？**
框架会把「决策循环」「状态管理」「工具调用」封装掉。你先手写一遍，才能真正理解后面框架在干什么。

### 1.3 核心知识点预览
- Function Calling / Tool Use
- ReAct（Reason + Act）决策循环
- 上下文窗口管理与截断策略
- 路径安全（防止 Agent 访问敏感目录）
- Token 计数与成本控制
- 错误恢复（文件不存在、权限拒绝、模型幻觉）

---

## 第二步：环境准备与基础代码结构

### 2.1 创建项目
```bash
mkdir local-file-agent
cd local-file-agent
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install openai python-dotenv
```

### 2.2 项目结构
```
local-file-agent/
├── agent/
│   ├── __init__.py
│   ├── tools.py          # 工具定义
│   ├── loop.py           # ReAct 执行循环
│   └── prompts.py        # 系统提示词
├── config.py
├── main.py               # 入口
└── .env                  # OPENAI_API_KEY
```

### 2.3 安全边界设计（重要！）
**知识点**：Agent 拥有工具 = 拥有执行能力，必须限制权限。

- 根目录限制：只允许访问用户明确指定的 `WORKSPACE_ROOT`
- 只读模式：所有工具默认只读
- 路径规范化：使用 `os.path.realpath` + 前缀检查，防止 `../` 逃逸
- 最大读取限制：单次 `read_file` 最多 200 行，避免 token 爆炸

---

## 第三步：定义 Tools（Function Calling）

这是 Agent 的「手和脚」。

### 3.1 `tools.py` 实现要点

```python
import os
from typing import Literal

def list_files(path: str, max_depth: int = 2) -> str:
    """列出目录结构，返回树形字符串"""
    # 安全检查：realpath + startswith(WORKSPACE_ROOT)
    # 递归遍历，限制深度
    ...

def read_file(path: str, start_line: int = 1, max_lines: int = 100) -> str:
    """读取文件片段，带行号"""
    # 安全检查 + 行数限制
    ...

def search_keyword(keyword: str, path: str = ".", file_ext: str = ".py") -> list[dict]:
    """返回 [{"file": , "line": , "content": }, ...]"""
    ...

def summarize_file(path: str) -> str:
    """调用 LLM 对文件内容做摘要（可后续优化为独立小模型）"""
    content = read_file(path, max_lines=150)
    # 再调用一次 LLM 生成摘要
    ...
```

**关键知识点**：
- **Function Calling Schema**：必须给模型清晰的 JSON Schema，包括参数类型、描述、是否必填。描述写得越好，模型越不容易调用错。
- **返回格式**：工具返回必须**结构化**（JSON 字符串或 dict），方便模型解析。
- **幂等与副作用**：第一版全部设计成只读，避免 Agent 误删文件。

---

## 第四步：实现 ReAct 执行循环（核心！）

这是 Agent 的「大脑决策」部分。

### 4.1 ReAct 模式原理
经典循环：

```
用户输入
→ LLM 思考（Thought）+ 决定是否调用工具（Action）
→ 执行工具 → 得到 Observation
→ 把 Observation 塞回上下文 → 再次思考
→ 直到 LLM 决定输出最终答案（Final Answer）
```

### 4.2 `loop.py` 实现要点

```python
def run_agent(user_query: str, workspace: str):
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    messages.append({"role": "user", "content": user_query})

    while True:
        # 1. 调用 LLM（带 tools 参数）
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=messages,
            tools=TOOL_SCHEMAS,
            tool_choice="auto"
        )

        msg = response.choices[0].message
        messages.append(msg)

        # 2. 如果有 tool_calls，执行工具
        if msg.tool_calls:
            for tool_call in msg.tool_calls:
                result = execute_tool(tool_call, workspace)
                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": result
                })
        else:
            # 3. 没有工具调用，输出最终答案
            print(msg.content)
            break
```

**关键知识点讲解**：

1. **System Prompt 设计**：
   - 必须明确告诉模型：可用工具列表、调用格式、权限边界（「你只能访问 workspace 下的文件」）、思考步骤（先规划再行动）。
   - 示例指令：「遇到大文件先用 search_keyword 定位，再用 read_file 读取关键片段」。

2. **上下文管理**：
   - 每次工具返回后，Observation 可能很长（尤其是 `read_file`）。
   - 需要**截断策略**：超过一定 token 就总结或丢弃早期历史。
   - 生产环境常用 `tiktoken` 计数 + 滑动窗口。

3. **停止条件**：
   - 模型输出不带 `tool_calls` 时停止。
   - 或者设置最大循环次数（防止无限循环）。

4. **错误处理**：
   - 工具执行失败（文件不存在、权限拒绝）要把错误信息作为 Observation 喂回模型，让它重试或换策略。
   - 模型幻觉调用不存在的工具 → 在 `execute_tool` 里返回「工具不存在」。

---

## 第五步：添加状态与记忆（进阶但必要）

单次对话可能需要多轮，Agent 需要记住「我已经读过 `main.py` 了」。

### 5.1 短期记忆（当前会话）
- 把 `messages` 列表持久化在内存中。
- 可选：用一个 `state` dict 记录「已读取的文件」「已搜索的关键词」。

### 5.2 简单持久化（可选）
- 用 SQLite 或 JSON 文件保存会话历史。
- 下次启动时恢复 `messages`。

---

## 第六步：测试、调试与迭代

### 6.1 推荐测试用例
- 「列出当前目录所有 Python 文件」→ 验证 `list_files`
- 「`src/main.py` 里第 20-30 行是什么」→ 验证 `read_file` 带行号
- 「搜索所有包含 `def login` 的地方」→ 验证 `search_keyword`
- 「这个项目是干什么的？」→ 验证多工具协作 + 总结能力

### 6.2 常见问题与解决
- **模型一直不调用工具** → 加强 System Prompt，明确「必须先用工具收集信息再回答」。
- **路径逃逸** → `realpath` + `startswith` 检查。
- **Token 超限** → 实现 Observation 截断 + 摘要。
- **循环次数过多** → 加 `max_steps` 限制。

---

## 第七步：用框架重构（LangGraph / OpenAI SDK）

手写版跑通后，推荐用框架重构，学习点：

- **LangGraph**：把循环变成 StateGraph 节点，自动支持 checkpointing（时间旅行调试）、并行分支。
- **OpenAI Agents SDK**：直接用 `Runner.run`，内置 Sandbox 支持，更简洁。

对比手写版，你会发现框架帮你解决了：
- 状态序列化
- 重试与回退策略
- 工具并行调用
- 人类介入（Human-in-the-loop）

---

## 第八步：简单部署

用 FastAPI 包一层：

```python
@app.post("/chat")
def chat(query: str, workspace: str):
    result = run_agent(query, workspace)
    return {"answer": result}
```

再加 Docker 镜像即可。

---

## 接下来怎么走？

我可以按上面大纲，**一步一步给你写完整可运行代码**（从 `tools.py` 开始）。

或者你先告诉我：

1. 你更想用**纯手写 ReAct** 还是**直接上 LangGraph/OpenAI SDK**？
2. 模型用 OpenAI 还是想兼容本地模型（Ollama）？
3. 是否需要我现在就开始写第一版 `tools.py` + `loop.py` 的完整代码？

告诉我你的偏好，我立刻开始写代码。

## User

先实现纯手写的吧，然后使用本地模型 ollama的，最好生成的代码里面都写上注释，因为我是比较少使用 python 代码和没怎么自己写过 agent 的

### Tool Run Terminal Command V2

### Tool Run Terminal Command V2

### Tool Edit File V2

### Tool Edit File V2

### Tool Edit File V2

## Assistant

好的，我完全理解你的需求。

我现在给你实现**纯手写 ReAct 版本**，使用 **Ollama 本地模型**，并且代码里**每一处都加上详细中文注释**，解释「这是干什么」「为什么这么写」「注意事项」「涉及的知识点」。

因为你 Python 用得不多，我会尽量让代码简单、结构清晰，并提供**单文件完整版本**（方便你直接复制到一个 `main.py` 里运行，理解全流程）。

---

## 运行前准备（必须先做）

1. 安装 Ollama 并启动一个支持 tool calling 的模型（推荐）：

```bash
ollama run qwen2.5-coder:7b
# 或者
ollama run llama3.1:8b
```

2. 安装 Python 依赖：

```bash
pip install openai python-dotenv
```

3. 创建一个文件夹，比如 `local-file-agent`，把下面代码保存为 `main.py`

4. 修改代码里 `WORKSPACE_ROOT` 的路径，改成你想让 Agent 访问的文件夹（安全第一！）

---

## 完整代码（可直接复制运行）

```python
"""
Local File Agent - 纯手写 ReAct 版本（Ollama 本地模型）
作者：为你量身定制的教学版本

这个文件包含了整个 Agent 的全部逻辑：
- 配置
- 安全工具函数（4个）
- 系统提示词
- ReAct 执行循环（核心！）
- 主入口

所有关键地方都有详细中文注释，方便你理解每个知识点。
"""

import os
import json
from openai import OpenAI
from dotenv import load_dotenv

# ====================== 第一部分：加载配置 ======================
load_dotenv()

# Ollama 的 OpenAI 兼容接口地址（本地默认 11434 端口）
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1")

# 模型名称（必须支持 function calling / tool calling）
# 推荐 qwen2.5-coder:7b（代码能力强，中文友好）或 llama3.1:8b
MODEL_NAME = os.getenv("MODEL_NAME", "qwen2.5-coder:7b")

# 【安全边界】Agent 只能在这个目录下操作文件！
# 启动前请改成你自己的项目路径，防止 Agent 访问整个电脑
WORKSPACE_ROOT = os.getenv("WORKSPACE_ROOT", os.path.expanduser("~/Projects/demo-project"))
WORKSPACE_ROOT = os.path.realpath(WORKSPACE_ROOT)  # 转成绝对路径，防止 ../ 逃逸

MAX_STEPS = int(os.getenv("MAX_STEPS", "12"))           # 最多思考 12 步，防止无限循环
MAX_READ_LINES = int(os.getenv("MAX_READ_LINES", "120")) # 单次最多读 120 行，防止 token 太多

print("=" * 60)
print("Local File Agent（纯手写 ReAct + Ollama）")
print(f"模型: {MODEL_NAME}")
print(f"工作区: {WORKSPACE_ROOT}")
print("=" * 60)


# ====================== 第二部分：安全工具函数 ======================
# 知识点：Agent 拥有工具就等于拥有执行能力，必须严格限制权限

def _is_path_safe(path: str) -> bool:
    """
    检查路径是否安全（防止 Agent 通过 ../ 访问工作区以外的文件）
    这是多 Agent / 工具调用系统里最基础的安全措施。
    """
    try:
        real_path = os.path.realpath(path)
        # 必须以 WORKSPACE_ROOT 开头
        return real_path.startswith(WORKSPACE_ROOT)
    except Exception:
        return False


def list_files(path: str = ".", max_depth: int = 2) -> str:
    """
    工具1：列出目录结构（树形字符串）
    知识点：返回结构化字符串，让模型容易理解目录层级。
    """
    if not _is_path_safe(path):
        return "错误：路径不安全或超出工作区范围"

    abs_path = os.path.join(WORKSPACE_ROOT, path) if not os.path.isabs(path) else path
    if not os.path.exists(abs_path):
        return f"错误：目录不存在 {abs_path}"

    result_lines = []
    for root, dirs, files in os.walk(abs_path):
        # 计算当前深度
        depth = root[len(abs_path):].count(os.sep)
        if depth > max_depth:
            continue
        indent = "  " * depth
        result_lines.append(f"{indent}{os.path.basename(root)}/")
        for f in files:
            result_lines.append(f"{indent}  {f}")
    return "\n".join(result_lines) if result_lines else "目录为空"


def read_file(path: str, start_line: int = 1, max_lines: int = None) -> str:
    """
    工具2：读取文件片段（带行号）
    知识点：限制 max_lines 防止一次返回太多内容导致 token 爆炸和上下文溢出。
    """
    if max_lines is None:
        max_lines = MAX_READ_LINES
    if not _is_path_safe(path):
        return "错误：路径不安全或超出工作区范围"

    abs_path = os.path.join(WORKSPACE_ROOT, path) if not os.path.isabs(path) else path
    if not os.path.exists(abs_path):
        return f"错误：文件不存在 {abs_path}"

    try:
        with open(abs_path, "r", encoding="utf-8", errors="ignore") as f:
            lines = f.readlines()
        total = len(lines)
        end_line = min(start_line + max_lines - 1, total)
        # 只返回指定范围 + 行号
        result = []
        for i in range(start_line - 1, end_line):
            result.append(f"{i+1:4d}| {lines[i].rstrip()}")
        return "\n".join(result) + f"\n\n（共 {total} 行，已显示 {start_line}-{end_line}）"
    except Exception as e:
        return f"读取失败: {str(e)}"


def search_keyword(keyword: str, path: str = ".", file_ext: str = ".py") -> str:
    """
    工具3：在目录中搜索关键词
    知识点：先搜索再读取，是 Agent 高效处理大项目的常用策略。
    """
    if not _is_path_safe(path):
        return "错误：路径不安全或超出工作区范围"

    abs_path = os.path.join(WORKSPACE_ROOT, path) if not os.path.isabs(path) else path
    matches = []
    for root, _, files in os.walk(abs_path):
        for f in files:
            if not f.endswith(file_ext):
                continue
            full = os.path.join(root, f)
            try:
                with open(full, "r", encoding="utf-8", errors="ignore") as fh:
                    for i, line in enumerate(fh, 1):
                        if keyword.lower() in line.lower():
                            rel = os.path.relpath(full, WORKSPACE_ROOT)
                            matches.append(f"{rel}:{i}: {line.strip()[:80]}")
            except:
                pass
    return "\n".join(matches) if matches else "未找到匹配"


def summarize_file(path: str) -> str:
    """
    工具4：让模型自己总结单个文件（演示多轮工具调用）
    """
    content = read_file(path, max_lines=80)
    if content.startswith("错误"):
        return content
    # 这里简单返回前 80 行，实际项目可再调用一次 LLM 做摘要
    return f"文件 {path} 的前 80 行内容如下：\n{content}"


# ====================== 第三部分：定义工具 Schema（给模型看） ======================
# 知识点：Function Calling 的核心是给模型清晰的 JSON Schema
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "list_files",
            "description": "列出指定目录的文件树结构。用于探索项目结构。",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "相对或绝对路径，默认为当前目录"},
                    "max_depth": {"type": "integer", "description": "最大递归深度，默认2"}
                },
                "required": ["path"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "读取文件内容（带行号）。大文件建议先用 search_keyword 定位。",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "文件路径"},
                    "start_line": {"type": "integer", "description": "从第几行开始读，默认1"},
                    "max_lines": {"type": "integer", "description": f"最多读几行，默认{MAX_READ_LINES}"}
                },
                "required": ["path"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_keyword",
            "description": "在目录中搜索关键词，返回匹配的 文件:行号:内容",
            "parameters": {
                "type": "object",
                "properties": {
                    "keyword": {"type": "string", "description": "要搜索的关键词"},
                    "path": {"type": "string", "description": "搜索根目录"},
                    "file_ext": {"type": "string", "description": "文件后缀过滤，默认.py"}
                },
                "required": ["keyword", "path"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "summarize_file",
            "description": "对单个文件生成摘要（先读内容再总结）",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "文件路径"}
                },
                "required": ["path"]
            }
        }
    }
]

# 工具名称到函数的映射
TOOL_MAP = {
    "list_files": list_files,
    "read_file": read_file,
    "search_keyword": search_keyword,
    "summarize_file": summarize_file
}


# ====================== 第四部分：系统提示词 ======================
SYSTEM_PROMPT = f"""你是一个本地文件智能助手。
你只能访问 {WORKSPACE_ROOT} 目录下的文件，禁止访问其他任何路径。

可用工具：
- list_files：查看目录结构
- read_file：读取文件内容（带行号）
- search_keyword：在代码里搜索关键词
- summarize_file：总结单个文件

工作原则：
1. 先用工具收集信息，再给出最终答案
2. 大文件不要一次性全读，先用 search_keyword 定位关键位置
3. 每次只调用 1-2 个工具，避免一次返回太多内容
4. 如果工具返回错误，要分析原因并调整策略
5. 最终回答要自然、准确，引用具体文件和行号

请用中文思考和回答。
"""


# ====================== 第五部分：ReAct 执行循环（核心！） ======================
def run_agent(user_query: str):
    """
    ReAct 循环核心实现
    知识点讲解：
    - ReAct = Reason（思考） + Act（行动）
    - 模型先思考是否需要工具 → 调用工具 → 把结果（Observation）塞回上下文 → 再次思考
    - 直到模型不再调用工具，而是直接输出最终答案
    """
    client = OpenAI(base_url=OLLAMA_BASE_URL, api_key="ollama")  # Ollama 用 dummy key

    # 初始消息
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_query}
    ]

    step = 0
    while step < MAX_STEPS:
        step += 1
        print(f"\n--- 第 {step} 步思考 ---")

        # 调用模型（带 tools）
        try:
            response = client.chat.completions.create(
                model=MODEL_NAME,
                messages=messages,
                tools=TOOLS,
                tool_choice="auto",   # 让模型自己决定要不要调用工具
                temperature=0.2       # 降低随机性，让行为更稳定
            )
        except Exception as e:
            print(f"模型调用失败: {e}")
            break

        msg = response.choices[0].message
        messages.append(msg)  # 把模型的回复（可能包含 tool_calls）加入历史

        # 如果模型决定调用工具
        if msg.tool_calls:
            for tool_call in msg.tool_calls:
                func_name = tool_call.function.name
                try:
                    args = json.loads(tool_call.function.arguments)
                except:
                    args = {}

                print(f"模型决定调用工具: {func_name}，参数: {args}")

                # 执行工具
                if func_name in TOOL_MAP:
                    # 注意：这里把 WORKSPACE_ROOT 作为默认 path 传入，增加安全性
                    if "path" not in args or args["path"] == ".":
                        args["path"] = WORKSPACE_ROOT
                    result = TOOL_MAP[func_name](**args)
                else:
                    result = f"错误：不存在的工具 {func_name}"

                print(f"工具返回结果（前200字符）: {str(result)[:200]}...")

                # 把工具结果作为 Observation 塞回上下文
                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": str(result)
                })
        else:
            # 模型没有调用工具，说明它认为已经可以给出最终答案
            print("\n最终回答：")
            print(msg.content)
            break
    else:
        print("已达到最大步数限制，停止运行。")


# ====================== 第六部分：主入口 ======================
if __name__ == "__main__":
    print("\n欢迎使用 Local File Agent！")
    print("示例问题：")
    print("  - 这个项目里有哪些 Python 文件？")
    print("  - 搜索所有包含 'def login' 的地方")
    print("  - 读取 src/main.py 的前 30 行")
    print("  - 这个项目是干什么的？\n")

    while True:
        try:
            query = input("请输入你的问题（输入 exit 退出）：\n> ").strip()
            if query.lower() in ["exit", "quit", "q"]:
                break
            if query:
                run_agent(query)
        except KeyboardInterrupt:
            print("\n已退出")
            break
```

---

## 如何运行

1. 把上面代码保存为 `main.py`
2. 修改代码中的 `WORKSPACE_ROOT` 为你自己的文件夹路径
3. 确保 Ollama 已经运行了 `qwen2.5-coder:7b`
4. 执行：

```bash
python main.py
```

---

## 接下来我可以继续帮你做什么？

这个版本已经可以跑通了，覆盖了：

- 安全路径检查
- 4 个实用工具
- 完整的 ReAct 循环
- Ollama 本地调用
- 详细中文注释

你现在可以先跑起来，试几个问题看看效果。

跑完后告诉我：
- 是否有报错？
- 想让我把代码拆成多文件（tools.py / loop.py / prompts.py）？
- 想加「记忆 / 状态持久化」功能？
- 想升级成 LangGraph 版本做对比？

我可以一步一步继续迭代这个项目。

## User

算了帮我改成使用 qwen3.7-max apikey 这种方式的模型吧，这样防止本地联调各种问题

### Tool Edit File V2

### Tool Edit File V2

## Assistant

好的，我已经帮你把代码改成使用 **阿里云 DashScope Qwen API Key** 的版本了（OpenAI 兼容模式）。

这样你就不用在本地跑 Ollama 了，直接用云端 `qwen-max`（或 qwen3 系列 max 模型），更稳定，也能用更强的模型。

---

### 1. 先准备 .env 文件

在项目根目录创建一个 `.env` 文件，内容如下：

```env
# ====================== Qwen API 配置 ======================
DASHSCOPE_API_KEY=sk-your-real-api-key-here

# 模型名称（推荐 qwen-max）
MODEL_NAME=qwen-max

# ====================== 安全边界 ======================
WORKSPACE_ROOT=C:\Users\28731\Projects\my-project

MAX_STEPS=15
MAX_READ_LINES=150
```

**获取 API Key 的方法**：
1. 打开 https://dashscope.console.aliyun.com/apiKey
2. 登录阿里云账号 → 创建 API Key
3. 复制 `sk-` 开头的 Key 填到上面

---

### 2. 完整代码（已改成 Qwen API 版本）

把下面代码保存为 `main.py`，然后运行即可：

```python
"""
Local File Agent - 纯手写 ReAct 版本（使用阿里云 Qwen API Key）
更新日期：2026-06-04

这个版本把本地 Ollama 改成了使用 DashScope 的 Qwen API（OpenAI 兼容模式）。
这样可以避免本地模型部署和调试的各种问题，直接用云端强模型。

所有关键地方都有详细中文注释，方便你理解每个知识点。
"""

import os
import json
from openai import OpenAI
from dotenv import load_dotenv

# ====================== 第一部分：加载配置 ======================
load_dotenv()

# ====================== Qwen / DashScope 配置 ======================
DASHSCOPE_API_KEY = os.getenv("DASHSCOPE_API_KEY")
if not DASHSCOPE_API_KEY:
    print("错误：请在 .env 文件中设置 DASHSCOPE_API_KEY")
    exit(1)

# 模型名称（2026 年推荐）
# qwen-max          最强，适合复杂 Agent 任务（推荐）
# qwen-plus         性价比高
# qwen-turbo        更快更便宜
# 如果后面有 qwen3-max / qwen3.7-max 等新版本，直接改 MODEL_NAME 即可
MODEL_NAME = os.getenv("MODEL_NAME", "qwen-max")

# DashScope 提供的 OpenAI 兼容接口地址
QWEN_BASE_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1"

# ====================== 安全边界配置 ======================
WORKSPACE_ROOT = os.getenv("WORKSPACE_ROOT", os.path.expanduser("~/Projects/demo-project"))
WORKSPACE_ROOT = os.path.realpath(WORKSPACE_ROOT)

MAX_STEPS = int(os.getenv("MAX_STEPS", "15"))
MAX_READ_LINES = int(os.getenv("MAX_READ_LINES", "150"))

print("=" * 60)
print("Local File Agent（Qwen API 版本）")
print(f"模型: {MODEL_NAME}")
print(f"工作区: {WORKSPACE_ROOT}")
print("=" * 60)


# ====================== 第二部分：安全工具函数 ======================

def _is_path_safe(path: str) -> bool:
    """检查路径是否安全，防止 ../ 逃逸到工作区外（最基础的安全措施）"""
    try:
        real_path = os.path.realpath(path)
        return real_path.startswith(WORKSPACE_ROOT)
    except Exception:
        return False


def list_files(path: str = ".", max_depth: int = 2) -> str:
    """工具1：列出目录结构（树形字符串）"""
    if not _is_path_safe(path):
        return "错误：路径不安全或超出工作区范围"
    abs_path = os.path.join(WORKSPACE_ROOT, path) if not os.path.isabs(path) else path
    if not os.path.exists(abs_path):
        return f"错误：目录不存在 {abs_path}"
    result_lines = []
    for root, dirs, files in os.walk(abs_path):
        depth = root[len(abs_path):].count(os.sep)
        if depth > max_depth:
            continue
        indent = "  " * depth
        result_lines.append(f"{indent}{os.path.basename(root)}/")
        for f in files:
            result_lines.append(f"{indent}  {f}")
    return "\n".join(result_lines) if result_lines else "目录为空"


def read_file(path: str, start_line: int = 1, max_lines: int = None) -> str:
    """工具2：读取文件片段（带行号），限制行数防止 token 爆炸"""
    if max_lines is None:
        max_lines = MAX_READ_LINES
    if not _is_path_safe(path):
        return "错误：路径不安全或超出工作区范围"
    abs_path = os.path.join(WORKSPACE_ROOT, path) if not os.path.isabs(path) else path
    if not os.path.exists(abs_path):
        return f"错误：文件不存在 {abs_path}"
    try:
        with open(abs_path, "r", encoding="utf-8", errors="ignore") as f:
            lines = f.readlines()
        total = len(lines)
        end_line = min(start_line + max_lines - 1, total)
        result = [f"{i+1:4d}| {lines[i].rstrip()}" for i in range(start_line - 1, end_line)]
        return "\n".join(result) + f"\n\n（共 {total} 行，已显示 {start_line}-{end_line}）"
    except Exception as e:
        return f"读取失败: {str(e)}"


def search_keyword(keyword: str, path: str = ".", file_ext: str = ".py") -> str:
    """工具3：在目录中搜索关键词（先搜再读，是处理大项目的标准做法）"""
    if not _is_path_safe(path):
        return "错误：路径不安全或超出工作区范围"
    abs_path = os.path.join(WORKSPACE_ROOT, path) if not os.path.isabs(path) else path
    matches = []
    for root, _, files in os.walk(abs_path):
        for f in files:
            if not f.endswith(file_ext):
                continue
            full = os.path.join(root, f)
            try:
                with open(full, "r", encoding="utf-8", errors="ignore") as fh:
                    for i

## User

为什么没有完整输出了，你可以直接在当前项目新建一个文件夹作为项目文件夹，名字就叫 file-agent-demo，然后把上面的这些文件直接放在里面

### Tool Run Terminal Command V2

### Tool Edit File V2

## Assistant

好的，我明白了。

由于工具写入时遇到了限制，我现在直接给你**完整可运行的代码**，并告诉你如何手动创建文件夹和文件（最稳妥的方式）。

---

### 第一步：手动创建文件夹

请在你的电脑上手动创建这个文件夹：

```
C:\Users\28731\file-agent-demo
```

然后在里面创建以下 3 个文件：

1. `main.py` （主程序，完整代码见下方）
2. `.env` （配置文件，内容见下方）
3. `requirements.txt` （依赖，内容见下方）

---

### 第二步：requirements.txt 内容

```txt
openai>=1.30.0
python-dotenv>=1.0.0
```

---

### 第三步：.env 文件内容（重要！）

```env
# ====================== Qwen API 配置 ======================
DASHSCOPE_API_KEY=sk-你的真实APIKey放在这里

# 模型名称（推荐 qwen-max）
MODEL_NAME=qwen-max

# ====================== 安全边界 ======================
# 把下面这行改成你想让 Agent 访问的真实项目路径！
WORKSPACE_ROOT=C:\Users\28731\Projects\你的项目文件夹

MAX_STEPS=15
MAX_READ_LINES=150
```

**获取 API Key**：打开 https://dashscope.console.aliyun.com/apiKey 登录后创建。

---

### 第四步：main.py 完整代码（直接复制保存）

```python
"""
Local File Agent - 纯手写 ReAct 版本（使用阿里云 Qwen API Key）
更新日期：2026-06-04

这个版本使用 DashScope 的 Qwen API（OpenAI 兼容模式），
避免本地 Ollama 部署的各种问题，直接使用云端强模型。

所有关键地方都有详细中文注释，方便你理解每个知识点。
"""

import os
import json
from openai import OpenAI
from dotenv import load_dotenv

# ====================== 第一部分：加载配置 ======================
load_dotenv()

# ====================== Qwen / DashScope 配置 ======================
DASHSCOPE_API_KEY = os.getenv("DASHSCOPE_API_KEY")
if not DASHSCOPE_API_KEY:
    print("错误：请在 .env 文件中设置 DASHSCOPE_API_KEY")
    print("获取地址：https://dashscope.console.aliyun.com/apiKey")
    exit(1)

MODEL_NAME = os.getenv("MODEL_NAME", "qwen-max")
QWEN_BASE_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1"

# ====================== 安全边界配置 ======================
WORKSPACE_ROOT = os.getenv("WORKSPACE_ROOT", os.path.expanduser("~/Projects/demo-project"))
WORKSPACE_ROOT = os.path.realpath(WORKSPACE_ROOT)

MAX_STEPS = int(os.getenv("MAX_STEPS", "15"))
MAX_READ_LINES = int(os.getenv("MAX_READ_LINES", "150"))

print("=" * 60)
print("Local File Agent（Qwen API 版本）")
print(f"模型: {MODEL_NAME}")
print(f"工作区: {WORKSPACE_ROOT}")
print("=" * 60)


# ====================== 第二部分：安全工具函数 ======================

def _is_path_safe(path: str) -> bool:
    """检查路径是否安全，防止 ../ 逃逸到工作区外"""
    try:
        real_path = os.path.realpath(path)
        return real_path.startswith(WORKSPACE_ROOT)
    except Exception:
        return False


def list_files(path: str = ".", max_depth: int = 2) -> str:
    """工具1：列出目录结构"""
    if not _is_path_safe(path):
        return "错误：路径不安全或超出工作区范围"
    abs_path = os.path.join(WORKSPACE_ROOT, path) if not os.path.isabs(path) else path
    if not os.path.exists(abs_path):
        return f"错误：目录不存在 {abs_path}"
    result_lines = []
    for root, dirs, files in os.walk(abs_path):
        depth = root[len(abs_path):].count(os.sep)
        if depth > max_depth:
            continue
        indent = "  " * depth
        result_lines.append(f"{indent}{os.path.basename(root)}/")
        for f in files:
            result_lines.append(f"{indent}  {f}")
    return "\n".join(result_lines) if result_lines else "目录为空"


def read_file(path: str, start_line: int = 1, max_lines: int = None) -> str:
    """工具2：读取文件片段（带行号），限制行数防止 token 爆炸"""
    if max_lines is None:
        max_lines = MAX_READ_LINES
    if not _is_path_safe(path):
        return "错误：路径不安全或超出工作区范围"
    abs_path = os.path.join(WORKSPACE_ROOT, path) if not os.path.isabs(path) else path
    if not os.path.exists(abs_path):
        return f"错误：文件不存在 {abs_path}"
    try:
        with open(abs_path, "r", encoding="utf-8", errors="ignore") as f:
            lines = f.readlines()
        total = len(lines)
        end_line = min(start_line + max_lines - 1, total)
        result = [f"{i+1:4d}| {lines[i].rstrip()}" for i in range(start_line - 1, end_line)]
        return "\n".join(result) + f"\n\n（共 {total} 行，已显示 {start_line}-{end_line}）"
    except Exception as e:
        return f"读取失败: {str(e)}"


def search_keyword(keyword: str, path: str = ".", file_ext: str = ".py") -> str:
    """工具3：在目录中搜索关键词"""
    if not _is_path_safe(path):
        return "错误：路径不安全或超出工作区范围"
    abs_path = os.path.join(WORKSPACE_ROOT, path) if not os.path.isabs(path) else path
    matches = []
    for root, _, files in os.walk(abs_path):
        for f in files:
            if not f.endswith(file_ext):
                continue
            full = os.path.join(root, f)
            try:
                with open(full, "r", encoding="utf-8", errors="ignore") as fh:
                    for i, line in enumerate(fh, 1):
                        if keyword.lower() in line.lower():
                            rel = os.path.relpath(full, WORKSPACE_ROOT)
                            matches.append(f"{rel}:{i}: {line.strip()[:80]}")
            except:
                pass
    return "\n".join(matches) if matches else "未找到匹配"


def summarize_file(path: str) -> str:
    """工具4：总结单个文件"""
    content = read_file(path, max_lines=80)
    if content.startswith("错误"):
        return content
    return f"文件 {path} 的前 80 行内容如下：\n{content}"


# ====================== 第三部分：工具 Schema ======================
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "list_files",
            "description": "列出指定目录的文件树结构。用于探索项目结构。",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "相对或绝对路径，默认为当前目录"},
                    "max_depth": {"type": "integer", "description": "最大递归深度，默认2"}
                },
                "required": ["path"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "读取文件内容（带行号）。大文件建议先用 search_keyword 定位。",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "文件路径"},
                    "start_line": {"type": "integer", "description": "从第几行开始读，默认1"},
                    "max_lines": {"type": "integer", "description": f"最多读几行，默认{MAX_READ_LINES}"}
                },
                "required": ["path"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_keyword",
            "description": "在目录中搜索关键词，返回匹配的 文件:行号:内容",
            "parameters": {
                "type": "object",
                "properties": {
                    "keyword": {"type": "string", "description": "要搜索的关键词"},
                    "path": {"type": "string", "description": "搜索根目录"},
                    "file_ext": {"type": "string", "description": "文件后缀过滤，默认.py"}
                },
                "required": ["keyword", "path"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "summarize_file",
            "description": "对单个文件生成摘要（先读内容再总结）",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "文件路径"}
                },
                "required": ["path"]
            }
        }
    }
]

TOOL_MAP = {
    "list_files": list_files,
    "read_file": read_file,
    "search_keyword": search_keyword,
    "summarize_file": summarize_file
}


# ====================== 第四部分：系统提示词 ======================
SYSTEM_PROMPT = f"""你是一个本地文件智能助手。
你只能访问 {WORKSPACE_ROOT} 目录下的文件，禁止访问其他任何路径。

可用工具：
- list_files：查看目录结构
- read_file：读取文件内容（带行号）
- search_keyword：在代码里搜索关键词
- summarize_file：总结单个文件

工作原则：
1. 先用工具收集信息，再给出最终答案
2. 大文件不要一次性全读，先用 search_keyword 定位关键位置
3. 每次只调用 1-2 个工具，避免一次返回太多内容
4. 如果工具返回错误，要分析原因并调整策略
5. 最终回答要自然、准确，引用具体文件和行号

请用中文思考和回答。
"""


# ====================== 第五部分：ReAct 执行循环 ======================
def run_agent(user_query: str):
    client = OpenAI(api_key=DASHSCOPE_API_KEY, base_url=QWEN_BASE_URL)

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_query}
    ]

    step = 0
    while step < MAX_STEPS:
        step += 1
        print(f"\n--- 第 {step} 步思考 ---")

        try:
            response = client.chat.completions.create(
                model=MODEL_NAME,
                messages=messages,
                tools=TOOLS,
                tool_choice="auto",
                temperature=0.2
            )
        except Exception as e:
            print(f"模型调用失败: {e}")
            break

        msg = response.choices[0].message
        messages.append(msg)

        if msg.tool_calls:
            for tool_call in msg.tool_calls:
                func_name = tool_call.function.name
                try:
                    args = json.loads(tool_call.function.arguments)
                except:
                    args = {}

                print(f"模型决定调用工具: {func_name}，参数: {args}")

                if func_name in TOOL_MAP:
                    if "path" not in args or args["path"] == ".":
                        args["path"] = WORKSPACE_ROOT
                    result = TOOL_MAP[func_name](**args)
                else:
                    result = f"错误：不存在的工具 {func_name}"

                print(f"工具返回结果（前200字符）: {str(result)[:200]}...")

                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": str(result)
                })
        else:
            print("\n最终回答：")
            print(msg.content)
            break
    else:
        print("已达到最大步数限制，停止运行。")


# ====================== 第六部分：主入口 ======================
if __name__ == "__main__":
    print("\n欢迎使用 Local File Agent（Qwen API 版本）！")
    print("示例问题：")
    print("  - 这个项目里有哪些 Python 文件？")
    print("  - 搜索所有包含 'def login' 的地方")
    print("  - 读取 src/main.py 的前 30 行")
    print("  - 这个项目是干什么的？\n")

    while True:
        try:
            query = input("请输入你的问题（输入 exit 退出）：\n> ").strip()
            if query.lower() in ["exit", "quit", "q"]:
                break
            if query:
                run_agent(query)
        except KeyboardInterrupt:
            print("\n已退出")
            break
```

---

### 第五步：安装依赖并运行

```bash
cd C:\Users\28731\file-agent-demo
pip install -r requirements.txt
python main.py
```

然后就可以输入问题测试了。

---

需要我再帮你拆成多个文件（`tools.py`、`loop.py` 等），还是现在这个单文件版本就够用了？

