from __future__ import annotations

from pathlib import Path

from ai_project.scaffold import initialize_structure
from ai_project.utils import append_markdown_section, today_iso


def run_decision(root: Path, name: str, reason: str, impact: str) -> Path:
    """向决策记录追加一条结构化决策说明。"""

    initialize_structure(root)
    path = root / ".ai" / "memory" / "decisions.md"
    append_markdown_section(
        path,
        f"{today_iso()} - {name}",
        (
            f"**决策 / Decision**: {name}\n\n"
            f"**原因 / Reason**: {reason or 'TBD'}\n\n"
            f"**影响 / Impact**: {impact or 'TBD'}"
        ),
    )
    return path
