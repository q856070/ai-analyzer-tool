from __future__ import annotations

from pathlib import Path

from ai_project.constants import DOCS_DIR
from ai_project.models import ProjectAnalysis
from ai_project.utils import append_markdown_section, today_iso


def record_analysis_log(root: Path, analysis: ProjectAnalysis, outputs: list[Path], context: str) -> Path:
    """记录分析命令的摘要和本次输出文件列表。"""

    path = root / DOCS_DIR / "CHANGELOG.md"
    title = f"{today_iso()} - {context}"
    lines = [
        f"- 命令 / Command: `{context}`",
        f"- 技术栈 / Stack: {analysis.stack.language} / {analysis.stack.framework}",
        f"- 架构 / Architecture: {analysis.architecture.architecture_name}",
        f"- 生成或刷新数量 / Generated or refreshed outputs: {len(outputs)}",
        "- 关键输出 / Key outputs:",
    ]
    lines.extend(f"  - `{_relative(root, item)}`" for item in outputs[:12])
    if len(outputs) > 12:
        lines.append(f"  - ... and {len(outputs) - 12} more")
    append_markdown_section(path, title, "\n".join(lines))
    return path


def record_iteration_log(root: Path, analysis: ProjectAnalysis, outputs: list[Path], summary: str) -> Path:
    """记录 learn 命令的工作区总结。"""

    path = root / DOCS_DIR / "CHANGELOG.md"
    title = f"{today_iso()} - learn"
    lines = [
        "- 命令 / Command: `learn`",
        f"- 技术栈 / Stack: {analysis.stack.language} / {analysis.stack.framework}",
        f"- 架构 / Architecture: {analysis.architecture.architecture_name}",
        f"- 刷新输出数量 / Refreshed outputs: {len(outputs)}",
        "- 迭代摘要 / Iteration summary:",
        *[f"  {line}" for line in summary.splitlines()[:20]],
    ]
    append_markdown_section(path, title, "\n".join(lines))
    return path


def _relative(root: Path, path: Path) -> str:
    """优先输出相对路径，跨目录时回退为原始路径。"""

    try:
        return str(path.relative_to(root))
    except ValueError:
        return str(path)
