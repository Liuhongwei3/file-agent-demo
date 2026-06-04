"""
工具函数模块
包含 4 个核心工具：list_files、read_file、search_keyword、summarize_file
以及路径安全检查逻辑。
"""

import os
from config import (
    console,
    WORKSPACE_ROOT,
    MAX_READ_LINES,
    should_ignore,
)


def _is_path_safe(path: str) -> bool:
    """
    检查路径是否安全，防止 ../ 逃逸到工作区外
    这是 Agent 系统中最基础的安全措施（Zero Trust 思想）
    """
    try:
        real_path = os.path.realpath(path)
        if not real_path.startswith(WORKSPACE_ROOT):
            return False
        # 同时检查是否被 .agentignore 规则排除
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