from __future__ import annotations

from pathlib import Path

from ai_project.constants import AGENTS_DIR, AI_DIR, MEMORY_DIR, PROMPTS_DIR, SKILLS_DIR
from ai_project.utils import overwrite_text, read_text_safe


def run_prompt(root: Path, feature: str | None, output: str | None) -> Path:
    """把核心上下文文件聚合为一份提示词包。"""

    sections: list[tuple[str, Path]] = []
    for relative in [
        Path(AGENTS_DIR) / "AGENTS.md",
        Path(AI_DIR) / "project.md",
        Path(AI_DIR) / "architecture.md",
        Path(AI_DIR) / "coding_rules.md",
        Path(AI_DIR) / "database.md",
        Path(MEMORY_DIR) / "decisions.md",
        Path(MEMORY_DIR) / "conventions.md",
        Path(MEMORY_DIR) / "lessons.md",
        Path(SKILLS_DIR) / "build.md",
        Path(SKILLS_DIR) / "test.md",
        Path(SKILLS_DIR) / "debug.md",
    ]:
        path = root / relative
        if path.exists():
            sections.append((str(relative), path))

    if feature:
        feature_path = Path(feature)
        if not feature_path.is_absolute():
            feature_path = root / PROMPTS_DIR / "features" / f"{feature_path.stem}.md"
        if feature_path.exists():
            sections.append((str(feature_path.relative_to(root)), feature_path))

    lines = ["# AI 项目提示词包", "", "# AI Project Prompt Bundle", ""]
    for title, path in sections:
        lines.append(f"## {title}")
        lines.append("")
        lines.append(read_text_safe(path).rstrip())
        lines.append("")

    output_path = root / (output or "ai-project.prompt.md")
    overwrite_text(output_path, "\n".join(lines).rstrip() + "\n")
    return output_path
