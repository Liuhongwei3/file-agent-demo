"""
配置模块
负责加载 .env、初始化 Rich Console、工作区路径、Agent 忽略规则等。
"""

import os
from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel

# ====================== Rich 美化输出 ======================
# 设置合理宽度上限 + force_terminal 确保跨终端一致性
console = Console(width=120, force_terminal=True)

# ====================== 加载 .env 配置 ======================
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
                    if not line or line.startswith("#"):
                        continue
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

        for pattern in ALWAYS_IGNORE | IGNORED_PATHS:
            if basename == pattern:
                return True
            if rel_path == pattern or rel_path.startswith(pattern + "/"):
                return True
            if pattern.startswith("*.") and rel_path.endswith(pattern[1:]):
                return True
        return False
    except Exception:
        return False


def print_startup_info():
    """打印美化的启动信息"""
    console.print(Panel.fit(
        f"[bold cyan]模型[/bold cyan]: [yellow]{MODEL_NAME}[/yellow]\n"
        f"[bold cyan]工作区[/bold cyan]: [green]{WORKSPACE_ROOT}[/green]\n"
        f"[bold cyan]忽略规则[/bold cyan]: [magenta]{len(ALWAYS_IGNORE | IGNORED_PATHS)} 条[/magenta]",
        title="[bold magenta]Local File Agent（Qwen API 版本）[/bold magenta]",
        border_style="bright_blue"
    ))