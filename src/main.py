"""
Local File Agent - 纯手写 ReAct 版本（使用阿里云 Qwen API Key）
项目入口文件

这个版本已经拆分为多个模块：
- config.py     : 配置 + Rich Console + .agentignore 加载
- tools.py      : 4 个工具函数 + 安全检查
- agent.py      : ReAct 执行循环
- prompts.py    : 系统提示词

所有关键地方都有详细中文注释，适合 Python 新手和 Agent 初学者学习。
"""

from rich.panel import Panel
from rich.text import Text
from config import console, WORKSPACE_ROOT
from agent import run_agent


def print_welcome():
    """打印美化的欢迎信息"""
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


def main():
    """主入口函数"""
    print_welcome()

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


if __name__ == "__main__":
    main()