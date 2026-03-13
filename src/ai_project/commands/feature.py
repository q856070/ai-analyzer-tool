from __future__ import annotations

from pathlib import Path

from ai_project.constants import FEATURES_DIR
from ai_project.scaffold import feature_template, initialize_structure
from ai_project.utils import slugify, today_iso, write_if_missing


def run_feature(root: Path, name: str) -> Path:
    """创建功能需求文档模板，并补充元数据。"""

    initialize_structure(root)
    slug = slugify(name)
    path = root / FEATURES_DIR / f"{slug}.md"
    content = (
        feature_template(name).rstrip()
        + (
            f"\n\n## 元数据\n\n- 名称: {name}\n- 标识: {slug}\n- 创建时间: {today_iso()}\n\n"
            f"## Metadata\n\n- Name: {name}\n- Slug: {slug}\n- Created: {today_iso()}\n"
        )
    )
    write_if_missing(path, content)
    return path
