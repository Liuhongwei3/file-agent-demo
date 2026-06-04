"""
Agent 执行循环模块
实现纯手写 ReAct 模式的核心逻辑。
"""

import os
import json
from openai import OpenAI
from rich.panel import Panel
from rich.text import Text
from rich.markdown import Markdown

from config import (
    console,
    DASHSCOPE_API_KEY,
    QWEN_BASE_URL,
    MODEL_NAME,
    WORKSPACE_ROOT,
    MAX_STEPS,
)
from prompts import SYSTEM_PROMPT
from tools import list_files, read_file, search_keyword, summarize_file

# ====================== 工具 Schema（给模型看的 JSON Schema） ======================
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
                    "max_lines": {"type": "integer", "description": f"最多读几行，默认120"}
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

                # 工具返回结果 - 灰色 Panel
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
            # 最终回答 - Markdown 渲染
            console.print(Panel(
                Markdown(msg.content, code_theme="monokai"),
                title="[bold green]最终回答[/bold green]",
                border_style="green",
                padding=(1, 2)
            ))
            break
    else:
        console.print("[bold red]已达到最大步数限制，停止运行。[/bold red]")