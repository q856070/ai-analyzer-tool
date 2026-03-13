from __future__ import annotations

from pathlib import Path

from ai_project.changelog import record_prompt_log
from ai_project.constants import AGENTS_DIR, AI_DIR, MEMORY_DIR, SKILLS_DIR
from ai_project.feature_context import iter_prompt_related_paths
from ai_project.utils import overwrite_text, read_text_safe


def run_prompt(root: Path, feature: str | None, output: str | None) -> Path:
    """把最相关的项目上下文汇总成一份提示词文档。"""

    sections: list[tuple[str, Path]] = []
    for relative in [
        Path(AGENTS_DIR) / "AGENTS.md",
        Path(AI_DIR) / "project.md",
        Path(AI_DIR) / "architecture.md",
        Path(AI_DIR) / "coding_rules.md",
        Path(AI_DIR) / "database.md",
        Path(AI_DIR) / "api_spec.md",
        Path(MEMORY_DIR) / "decisions.md",
        Path(MEMORY_DIR) / "conventions.md",
        Path(MEMORY_DIR) / "lessons.md",
        Path(SKILLS_DIR) / "api.md",
        Path(SKILLS_DIR) / "build.md",
        Path(SKILLS_DIR) / "test.md",
        Path(SKILLS_DIR) / "debug.md",
        Path(SKILLS_DIR) / "migration.md",
    ]:
        path = root / relative
        if path.exists():
            sections.append((str(relative), path))

    if feature:
        for path in _feature_related_sections(root, feature):
            sections.append((str(path.relative_to(root)), path))

    lines = ["# AI 项目提示词包", ""]
    for title, path in sections:
        lines.append(f"## {title}")
        lines.append("")
        lines.append(read_text_safe(path).rstrip())
        lines.append("")

    output_path = root / (output or str(AI_DIR / "ai-project.prompt.md"))
    overwrite_text(output_path, "\n".join(lines).rstrip() + "\n")
    record_prompt_log(root, output_path, [title for title, _ in sections], feature)
    return output_path


def _feature_related_sections(root: Path, feature: str) -> list[Path]:
    """附加功能文档及相关项目文档，并去重。"""

    feature_path = Path(feature)
    if feature_path.is_absolute():
        return [feature_path] if feature_path.exists() else []

    related_paths = iter_prompt_related_paths(root, feature_path.stem)
    deduped: list[Path] = []
    seen: set[Path] = set()
    for path in related_paths:
        if path.exists() and path not in seen:
            deduped.append(path)
            seen.add(path)
    return deduped
