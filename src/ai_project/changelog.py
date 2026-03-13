from __future__ import annotations

from pathlib import Path

from ai_project.constants import AI_DOCS_DIR
from ai_project.models import ProjectAnalysis
from ai_project.utils import append_markdown_section, today_iso


def record_analysis_log(root: Path, analysis: ProjectAnalysis, outputs: list[Path], context: str) -> Path:
    """记录分析命令的摘要和本次输出文件列表。"""

    path = root / AI_DOCS_DIR / "CHANGELOG.md"
    title = f"{today_iso()} - {context}"
    lines = [
        f"- 命令: `{context}`",
        f"- 技术栈: {analysis.stack.language} / {analysis.stack.framework}",
        f"- 架构: {analysis.architecture.architecture_name}",
        f"- 生成或刷新数量: {len(outputs)}",
        "- 关键输出:",
    ]
    lines.extend(f"  - `{_relative(root, item)}`" for item in outputs[:12])
    if len(outputs) > 12:
        lines.append(f"  - 以及另外 {len(outputs) - 12} 项")
    append_markdown_section(path, title, "\n".join(lines))
    return path


def record_iteration_log(root: Path, analysis: ProjectAnalysis, outputs: list[Path], summary: str) -> Path:
    """记录 learn 命令的工作区总结。"""

    path = root / AI_DOCS_DIR / "CHANGELOG.md"
    title = f"{today_iso()} - learn"
    lines = [
        "- 命令: `learn`",
        f"- 技术栈: {analysis.stack.language} / {analysis.stack.framework}",
        f"- 架构: {analysis.architecture.architecture_name}",
        f"- 刷新输出数量: {len(outputs)}",
        "- 迭代摘要:",
        *[f"  {line}" for line in summary.splitlines()[:20]],
    ]
    append_markdown_section(path, title, "\n".join(lines))
    return path


def record_feature_log(root: Path, feature_name: str, feature_path: Path, related_docs: list[Path], existed: bool) -> Path:
    """记录功能文档脚手架行为。"""

    path = root / AI_DOCS_DIR / "CHANGELOG.md"
    title = f"{today_iso()} - feature"
    lines = [
        "- 命令: `feature`",
        f"- 功能: {feature_name}",
        f"- 目标文件: `{_relative(root, feature_path)}`",
        f"- 写入模式: {'复用已有文件' if existed else '创建新文件'}",
    ]
    if related_docs:
        lines.append("- 关联文档:")
        lines.extend(f"  - `{_relative(root, item)}`" for item in related_docs)
    append_markdown_section(path, title, "\n".join(lines))
    return path


def record_prompt_log(root: Path, output_path: Path, sections: list[str], feature: str | None) -> Path:
    """记录提示词包生成结果。"""

    path = root / AI_DOCS_DIR / "CHANGELOG.md"
    title = f"{today_iso()} - prompt"
    lines = [
        "- 命令: `prompt`",
        f"- 输出文件: `{_relative(root, output_path)}`",
        f"- 关联功能: {feature or '无'}",
        f"- 区块数量: {len(sections)}",
        "- 收录内容:",
    ]
    lines.extend(f"  - `{section}`" for section in sections[:20])
    if len(sections) > 20:
        lines.append(f"  - 以及另外 {len(sections) - 20} 项")
    append_markdown_section(path, title, "\n".join(lines))
    return path


def _relative(root: Path, path: Path) -> str:
    """优先输出相对路径，跨目录时回退为原始路径。"""

    try:
        return str(path.relative_to(root))
    except ValueError:
        return str(path)
