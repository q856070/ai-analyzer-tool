from __future__ import annotations

from pathlib import Path

from ai_project.scaffold import initialize_structure
from ai_project.utils import append_markdown_section, today_iso


def run_rule(root: Path, name: str, content: str) -> Path:
    """向编码规则文档追加一条规则。"""

    initialize_structure(root)
    path = root / ".ai" / "coding_rules.md"
    append_markdown_section(path, f"{today_iso()} - {name}", content or "- 补充规则说明 / Fill rule details")
    return path
