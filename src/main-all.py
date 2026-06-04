"""
Local File Agent - 纯手写 ReAct 版本（使用阿里云 Qwen API Key）
更新日期：2026-06-04

这个版本使用 DashScope 的 Qwen API（OpenAI 兼容模式），
避免本地 Ollama 部署的各种问题，直接使用云端强模型。

所有关键地方都有详细中文注释，方便你理解每个知识点。
适合 Python 新手和 Agent 初学者学习。
"""

import os
import json
from openai import OpenAI
from dotenv import load_dotenv

# ====================== Rich 美化输出 ======================
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.text import Text
from rich.table import Table

console = Console()

# ====================== 第一部分：加载配置 ======================
load_dotenv()

# ====================== Qwen / DashScope 配置 ======================
DASHSCOPE_API_KEY = os.getenv("DASHSCOPE_API_KEY")
if not DASHSCOPE_API_KEY or DASHSCOPE_API_KEY.startswith("sk-请在这里填写"):
    console.print("[bold red]错误：请在 .env 文件中设置 DASHSCOPE_API_KEY[/bold red]")
    console.print("[yellow]获取地址：https://dashscope.console.aliyun.com/apiKey[/yellow]")
    exit(1)

MODEL_NAME = os.getenv("MODEL_NAME", "qwen-max")
QWEN_BASE_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1"

# ====================== 安全边界配置 ======================
WORKSPACE_ROOT = os.getenv("WORKSPACE_ROOT", os.path.expanduser("~/Projects/demo-project"))
WORKSPACE_ROOT = os.path.realpath(WORKSPACE_ROOT)

MAX_STEPS = int(os.getenv("MAX_STEPS", "15"))
MAX_READ_LINES = int(os.getenv("MAX_READ_LINES", "150"))

# ====================== Agent Ignore 配置 ======================
AGENTIGNORE_FILE = os.path.join(WORKSPACE_ROOT, ".agentignore")


def load_agentignore() -> set:
    """
    加载 .agentignore 文件中的忽略规则
    返回一个 set，包含所有要忽略的目录/文件名（小写，用于不区分大小写匹配）
    """
    ignored = set()
    if os.path.exists(AGENTIGNORE_FILE):
        try:
            with open(AGENTIGNORE_FILE, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    # 跳过空行和注释
                    if not line or line.startswith("#"):
                        continue
                    # 去掉末尾的 /（目录标记）
                    line = line.rstrip("/")
                    ignored.add(line.lower())
        except Exception as e:
            console.print(f"[yellow]警告：读取 .agentignore 失败: {e}[/yellow]")
    return ignored


# 全局忽略规则（启动时加载一次）
IGNORED_PATHS = load_agentignore()

# 默认总是忽略的目录（即使 .agentignore 不存在）
ALWAYS_IGNORE = {".git", "__pycache__", "node_modules", ".venv", "venv", ".idea", ".vscode"}


def should_ignore(path: str) -> bool:
    """
    检查路径是否应该被忽略
    知识点：类似 .gitignore 的过滤机制，避免 Agent 扫描敏感或无用目录
    """
    try:
        real_path = os.path.realpath(path)
        basename = os.path.basename(real_path).lower()
        rel_path = os.path.relpath(real_path, WORKSPACE_ROOT).lower().replace("\\", "/")

        # 检查是否匹配 ALWAYS_IGNORE 或 IGNORED_PATHS
        for pattern in ALWAYS_IGNORE | IGNORED_PATHS:
            if basename == pattern:
                return True
            if rel_path == pattern or rel_path.startswith(pattern + "/"):
                return True
            # 支持简单的通配符 *.xxx
            if pattern.startswith("*.") and rel_path.endswith(pattern[1:]):
                return True
        return False
    except Exception:
        return False


# 使用 Rich Panel 美化启动信息
console.print(Panel.fit(
    f"[bold cyan]模型[/bold cyan]: [yellow]{MODEL_NAME}[/yellow]\n"
    f"[bold cyan]工作区[/bold cyan]: [green]{WORKSPACE_ROOT}[/green]\n"
    f"[bold cyan]忽略规则[/bold cyan]: [magenta]{len(ALWAYS_IGNORE | IGNORED_PATHS)} 条[/magenta]",
    title="[bold magenta]Local File Agent（Qwen API 版本）[/bold magenta]",
    border_style="bright_blue"
))


# ====================== 第二部分：安全工具函数 ======================

def _is_path_safe(path: str) -> bool:
    """
    检查路径是否安全，防止 ../ 逃逸到工作区外
    这是 Agent 系统中最基础的安全措施（Zero Trust 思想）
    """
    try:
        real_path = os.path.realpath(path)
        if not real_path.startswith(WORKSPACE_ROOT):
            return False
        # 新增：同时检查是否被 .agentignore 规则排除
        if should_ignore(real_path):
            return False
        return True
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
    for root, dirs, files in os.walk(abs_path, topdown=True):
        # 关键：跳过被忽略的目录（修改 dirs 列表，os.walk 就不会进入这些目录）
        dirs[:] = [d for d in dirs if not should_ignore(os.path.join(root, d))]

        depth = root[len(abs_path):].count(os.sep)
        if depth > max_depth:
            continue
        indent = "  " * depth
        result_lines.append(f"{indent}{os.path.basename(root)}/")
        for f in files:
            # 也过滤掉被忽略的文件
            if not should_ignore(os.path.join(root, f)):
                result_lines.append(f"{indent}  {f}")
    return "\n".join(result_lines) if result_lines else "目录为空"


def read_file(path: str, start_line: int = 1, max_lines: int = None) -> str:
    """
    工具2：读取文件片段（带行号），限制行数防止 token 爆炸和上下文溢出
    知识点：大文件必须分段读取，这是 Agent 处理长上下文的标准做法。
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
        result = [f"{i+1:4d}| {lines[i].rstrip()}" for i in range(start_line - 1, end_line)]
        return "\n".join(result) + f"\n\n（共 {total} 行，已显示 {start_line}-{end_line}）"
    except Exception as e:
        return f"读取失败: {str(e)}"


def search_keyword(keyword: str, path: str = ".", file_ext: str = ".py") -> str:
    """
    工具3：在目录中搜索关键词
    知识点：先搜索再读取，是 Agent 高效处理大项目的常用策略（避免 token 浪费）。
    """
    if not _is_path_safe(path):
        return "错误：路径不安全或超出工作区范围"
    abs_path = os.path.join(WORKSPACE_ROOT, path) if not os.path.isabs(path) else path
    matches = []
    for root, dirs, files in os.walk(abs_path, topdown=True):
        # 跳过被忽略的目录
        dirs[:] = [d for d in dirs if not should_ignore(os.path.join(root, d))]

        for f in files:
            if not f.endswith(file_ext):
                continue
            # 跳过被忽略的文件
            if should_ignore(os.path.join(root, f)):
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
    工具4：总结单个文件（演示多轮工具调用 + 模型自己处理信息）
    """
    content = read_file(path, max_lines=80)
    if content.startswith("错误"):
        return content
    return f"文件 {path} 的前 80 行内容如下：\n{content}"


# ====================== 第三部分：工具 Schema（给模型看的 JSON Schema） ======================
# 知识点：Function Calling 的核心是给模型清晰的 JSON Schema，描述写得越好，模型越不容易调用错。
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


# ====================== 第五部分：ReAct 执行循环（核心！） ======================
def run_agent(user_query: str):
    """
    ReAct 循环核心实现
    知识点：
    - ReAct = Reason（思考） + Act（行动）
    - 模型先思考是否需要工具 → 调用工具 → 把结果（Observation）塞回上下文 → 再次思考
    - 直到模型不再调用工具，而是直接输出最终答案
    """
    client = OpenAI(api_key=DASHSCOPE_API_KEY, base_url=QWEN_BASE_URL)

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_query}
    ]

    step = 0
    while step < MAX_STEPS:
        step += 1

        # 美化思考步数标题
        console.print(Panel.fit(
            f"[bold yellow]第 {step} 步[/bold yellow]",
            title="[bold cyan]思考中...[/bold cyan]",
            border_style="yellow"
        ))

        try:
            response = client.chat.completions.create(
                model=MODEL_NAME,
                messages=messages,
                tools=TOOLS,
                tool_choice="auto",
                temperature=0.2
            )
        except Exception as e:
            console.print(f"[bold red]模型调用失败: {e}[/bold red]")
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

                # 工具调用信息 - 青色
                console.print(Text.assemble(
                    ("模型决定调用工具: ", "bold cyan"),
                    (func_name, "bold yellow"),
                    (f"，参数: {args}", "cyan")
                ))

                if func_name in TOOL_MAP:
                    if "path" not in args or args["path"] == ".":
                        args["path"] = WORKSPACE_ROOT
                    result = TOOL_MAP[func_name](**args)
                else:
                    result = f"错误：不存在的工具 {func_name}"

                # 工具返回结果 - 灰色（截断显示）
                result_preview = str(result)[:300] + ("..." if len(str(result)) > 300 else "")
                console.print(Panel(
                    result_preview,
                    title="[dim]工具返回结果[/dim]",
                    border_style="dim",
                    padding=(0, 1)
                ))

                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": str(result)
                })
        else:
            # 最终回答 - 使用 Markdown 渲染（支持表格、代码块等）
            console.print(Panel(
                Markdown(msg.content),
                title="[bold green]最终回答[/bold green]",
                border_style="green",
                padding=(1, 2)
            ))
            break
    else:
        console.print("[bold red]已达到最大步数限制，停止运行。[/bold red]")


# ====================== 第六部分：主入口 ======================
if __name__ == "__main__":
    # 美化欢迎信息
    welcome_text = Text.assemble(
        ("欢迎使用 ", "bold white"),
        ("Local File Agent", "bold cyan"),
        ("（Qwen API 版本）！\n\n", "bold white"),
        ("示例问题：\n", "bold yellow"),
        ("  • 这个项目里有哪些 Python 文件？\n", "green"),
        ("  • 搜索所有包含 'def login' 的地方\n", "green"),
        ("  • 读取 src/main.py 的前 30 行\n", "green"),
        ("  • 这个项目是干什么的？", "green")
    )
    console.print(Panel(welcome_text, border_style="bright_blue", padding=(1, 2)))

    while True:
        try:
            # 用户输入提示 - 蓝色
            query = console.input("[bold blue]请输入你的问题（输入 exit 退出）：[/bold blue]\n> ").strip()
            if query.lower() in ["exit", "quit", "q"]:
                console.print("[bold magenta]再见！[/bold magenta]")
                break
            if query:
                run_agent(query)
        except KeyboardInterrupt:
            console.print("\n[bold red]已退出[/bold red]")
            break