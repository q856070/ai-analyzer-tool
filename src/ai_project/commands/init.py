from __future__ import annotations

from pathlib import Path

from ai_project.models import StackInfo
from ai_project.scaffold import initialize_structure


def run_init(root: Path) -> list[Path]:
    """初始化 AI 项目目录和默认文件。"""

    return initialize_structure(root, StackInfo())
