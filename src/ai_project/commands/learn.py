from __future__ import annotations

import subprocess
from pathlib import Path

from ai_project.analyzer.project_analyzer import analyze_project
from ai_project.changelog import record_iteration_log
from ai_project.generator.documents import write_analysis_outputs
from ai_project.scaffold import initialize_structure
from ai_project.utils import append_markdown_section, today_iso


def run_learn(root: Path) -> Path:
    """根据当前项目状态和 git 工作区变化更新经验文档。"""

    initialize_structure(root)
    analysis = analyze_project(root)
    outputs = write_analysis_outputs(analysis)
    summary = _git_diff_summary(root)
    lessons_path = root / "memory" / "lessons.md"
    history_path = root / "memory" / "architecture_history.md"
    append_markdown_section(lessons_path, today_iso(), summary)
    append_markdown_section(history_path, today_iso(), _architecture_history_entry(summary))
    record_iteration_log(root, analysis, outputs, summary)
    return lessons_path


def _git_diff_summary(root: Path) -> str:
    """采集 git diff 和未跟踪文件，用于后续学习记录。"""

    try:
        diff_result = subprocess.run(
            ["git", "diff", "--name-status"],
            cwd=root,
            check=False,
            capture_output=True,
            text=True,
            timeout=15,
        )
        status_result = subprocess.run(
            ["git", "status", "--short", "--untracked-files=all"],
            cwd=root,
            check=False,
            capture_output=True,
            text=True,
            timeout=15,
        )
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return "Git is unavailable; record lessons manually."

    if diff_result.returncode != 0 or status_result.returncode != 0:
        return "Git diff could not be collected; ensure the target path is a git repository."

    lines = [line.strip() for line in diff_result.stdout.splitlines() if line.strip()]
    status_lines = [line.strip() for line in status_result.stdout.splitlines() if line.strip()]
    # `git diff` 不包含未跟踪文件，这里用 `git status` 结果补全。
    for line in status_lines:
        if line not in lines:
            lines.append(line)
    if not lines:
        return "No current git diff detected."

    return "Current working tree changes:\n\n" + "\n".join(f"- {line}" for line in lines[:50])


def _architecture_history_entry(summary: str) -> str:
    """从变更摘要中提取更偏架构层面的文件变化。"""

    if "No current git diff detected." in summary:
        return "No architecture-relevant changes detected."
    if "could not be collected" in summary or "unavailable" in summary:
        return summary
    interesting = []
    for line in summary.splitlines():
        lowered = line.lower()
        if _is_generated_path(lowered):
            continue
        # 只保留更可能反映架构调整的路径和关键词，减少噪声。
        if any(token in lowered for token in ["src/", "src\\", "service", "controller", "repository", "entity", "schema", "migration", "domain", "application", "infrastructure"]):
            interesting.append(line.lstrip("- ").strip())
    if not interesting:
        return "Code changed, but no architecture-specific paths were inferred automatically."
    return "Architecture-relevant file changes:\n\n" + "\n".join(f"- {line}" for line in interesting)


def _is_generated_path(line: str) -> bool:
    """判断路径是否属于工具自动生成的文档或元数据。"""

    markers = [
        ".ai/",
        ".ai\\",
        "agents/",
        "agents\\",
        "memory/",
        "memory\\",
        "skills/",
        "skills\\",
        "prompts/",
        "prompts\\",
        "ai-project.config",
        "ai-project.prompt.md",
        "readme.md",
        ".gitignore",
    ]
    return any(marker in line for marker in markers)
