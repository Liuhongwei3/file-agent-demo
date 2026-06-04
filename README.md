# Local File Agent - 纯手写 ReAct 版本（Qwen API）

这是一个教学用的本地文件智能助手项目，基于纯手写 ReAct 模式实现，使用阿里云 DashScope Qwen API（OpenAI 兼容模式）。

## 项目目标
让 Agent 能够通过自然语言与你对话，帮助你探索本地文件夹、读取文件、搜索代码、生成摘要等。

## 功能特性
- 4 个安全工具：list_files、read_file、search_keyword、summarize_file
- 严格路径安全检查（防止 ../ 逃逸）
- 完整的 ReAct 决策循环
- 中文详细注释，适合 Python 新手和 Agent 初学者
- 支持 Qwen-max 等强模型

## 快速开始

### 1. 安装依赖
```bash
pip install -r requirements.txt
```

> **注意**：已包含 `rich` 库，用于美化控制台输出（彩色、表格渲染、Panel 等）。

### 2. 配置 .env 文件
在项目根目录创建 `.env` 文件，内容如下（把 API Key 和 WORKSPACE_ROOT 改成你自己的）：

```env
DASHSCOPE_API_KEY=sk-你的真实APIKey
MODEL_NAME=qwen-max
WORKSPACE_ROOT=你的项目文件夹
MAX_STEPS=15
MAX_READ_LINES=150
```

**获取 API Key**：https://dashscope.console.aliyun.com/apiKey

### 3. 运行
因为所有源代码已移到 `src/` 目录下，运行方式有两种：

**方式一（推荐）：**
```bash
cd src
python main.py
```

**方式二（从项目根目录运行）：**
```bash
python src/main.py
```

然后输入问题，例如：
- 这个项目里有哪些 Python 文件？
- 搜索所有包含 'def login' 的地方
- 读取 src/main.py 的前 30 行

## 项目结构（已拆分模块）

```
file-agent-demo/
├── src/                 # 所有 Python 源代码
│   ├── main.py          # 入口文件（欢迎界面 + 主循环）
│   ├── config.py        # 配置 + Rich Console + .agentignore 加载
│   ├── tools.py         # 4 个工具函数（list_files / read_file / search_keyword / summarize_file）
│   ├── agent.py         # ReAct 执行循环（核心逻辑）
│   └── prompts.py       # 系统提示词
├── .agentignore         # Agent 忽略规则（类似 .gitignore）
├── .env                 # 环境配置（API Key、工作区路径等）
├── requirements.txt
└── README.md
```

## 文件说明
- `src/main.py`：程序入口，只负责启动和用户交互循环
- `src/config.py`：集中管理所有配置（.env、路径、忽略规则等）
- `src/tools.py`：所有工具函数 + 安全检查逻辑
- `src/agent.py`：ReAct 决策循环的核心实现
- `src/prompts.py`：系统提示词（独立管理，方便修改指令）
- `requirements.txt`：依赖
- `.env`：配置（不要提交到 git）
- `.agentignore`：**Agent 忽略规则**（类似 `.gitignore`），指定不扫描的目录/文件

## .agentignore 功能说明
项目启动时会自动加载 `.agentignore` 文件，Agent 在扫描目录时会跳过匹配的路径。

**默认忽略的目录**（即使 `.agentignore` 不存在）：
- `.git`、`.venv`、`venv`、`node_modules`、`__pycache__`、`.idea`、`.vscode` 等

**支持的规则格式**：
- 目录/文件名：`.git`、`node_modules`
- 通配符：`*.log`、`*.pyc`
- 相对路径：`logs/*.log`
- 注释：以 `#` 开头

**效果**：
- `list_files` 不会显示被忽略的目录/文件
- `search_keyword` 不会搜索被忽略的目录/文件
- `read_file` 如果路径被忽略会返回安全错误

这可以防止 Agent 扫描敏感信息（如 `.git` 历史、`.env` 密钥）或大量无用文件（如 `node_modules`）。

## 控制台美化输出说明
- 思考步数：黄色 Panel
- 工具调用：青色文字
- 工具返回结果：灰色 Panel（自动截断）
- 最终回答：绿色 Markdown Panel（**自动渲染表格、代码块、列表等**）
- 用户输入提示：蓝色
- 错误信息：红色

这样可以清晰区分用户输入、模型思考、工具执行、最终答案。

## 知识点覆盖
- Function Calling / Tool Use
- ReAct 循环
- 上下文管理
- 安全边界设计
- Token 控制

## 后续扩展建议
- 拆分为多文件（tools.py / loop.py / prompts.py）
- 添加记忆 / 状态持久化
- 升级到 LangGraph 版本

这个项目是学习 AI Agent 开发的绝佳起点！

**模块化优势**：
- 每个文件职责单一，易于理解和维护
- 以后可以轻松扩展（如添加新工具、换框架、加记忆模块）
- 注释保留在对应模块中，方便按功能学习