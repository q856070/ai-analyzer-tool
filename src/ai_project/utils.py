from __future__ import annotations

import json
import re
from datetime import datetime
from pathlib import Path

from ai_project.constants import TEXT_EXTENSIONS


def ensure_directory(path: Path) -> None:
    """确保目录存在，不存在时递归创建。"""

    path.mkdir(parents=True, exist_ok=True)


def write_if_missing(path: Path, content: str) -> bool:
    """仅在目标文件不存在时写入内容。"""

    if path.exists():
        return False
    ensure_directory(path.parent)
    path.write_text(content, encoding="utf-8")
    return True


def overwrite_text(path: Path, content: str) -> None:
    """覆盖写入 UTF-8 文本，并自动创建父目录。"""

    ensure_directory(path.parent)
    path.write_text(content, encoding="utf-8")


def append_markdown_section(path: Path, title: str, body: str) -> None:
    """向 Markdown 文件追加一个二级标题区块。"""

    ensure_directory(path.parent)
    existing = path.read_text(encoding="utf-8") if path.exists() else ""
    section = f"\n## {title}\n\n{body.strip()}\n"
    path.write_text(existing.rstrip() + section + "\n", encoding="utf-8")


def slugify(value: str) -> str:
    """将任意名称转换为适合文件名的 slug。"""

    slug = re.sub(r"[^a-zA-Z0-9_-]+", "-", value.strip().lower()).strip("-")
    return slug or "item"


def today_iso() -> str:
    """返回当前日期的 ISO 字符串。"""

    return datetime.now().strftime("%Y-%m-%d")


def read_text_safe(path: Path, limit: int = 200_000) -> str:
    """以容错方式读取文本文件，无法解码时返回空字符串。"""

    if not path.exists() or not path.is_file():
        return ""
    try:
        raw = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        try:
            raw = path.read_text(encoding="utf-8-sig")
        except UnicodeDecodeError:
            return ""
    return raw[:limit]


def is_text_file(path: Path) -> bool:
    """按扩展名判断文件是否可作为文本处理。"""

    return path.suffix.lower() in TEXT_EXTENSIONS


def load_json(path: Path) -> dict:
    """读取 JSON 文件；格式非法时返回空对象。"""

    try:
        return json.loads(read_text_safe(path))
    except json.JSONDecodeError:
        return {}
