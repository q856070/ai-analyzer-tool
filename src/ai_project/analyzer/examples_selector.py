from __future__ import annotations

from pathlib import Path

from ai_project.constants import DEFAULT_EXAMPLE_COUNT
from ai_project.models import ExampleFile
from ai_project.utils import is_text_file


PRIORITY_SUFFIXES = [
    ("Entity", "Representative entity or model"),
    ("Service", "Representative service layer implementation"),
    ("Controller", "Representative API layer implementation"),
    ("Repository", "Representative data access implementation"),
]

PREFERRED_ROOTS = ("src", "app", "server", "backend")
CODE_EXTENSIONS = {".py", ".cs", ".ts", ".tsx", ".js", ".jsx", ".go", ".java", ".kt"}


def select_examples(root: Path, limit: int = DEFAULT_EXAMPLE_COUNT) -> list[ExampleFile]:
    """挑选最具代表性的源码文件作为示例。"""

    selected: list[ExampleFile] = []
    seen: set[Path] = set()

    for suffix, rationale in PRIORITY_SUFFIXES:
        for path in sorted(root.rglob(f"*{suffix}.*")):
            if path.is_file() and _is_candidate_source(root, path) and path not in seen:
                selected.append(ExampleFile(path, _destination_name(root, path), rationale))
                seen.add(path)
                break

    if len(selected) < limit:
        for path in sorted(root.rglob("*"), key=lambda item: _sort_key(root, item)):
            if len(selected) >= limit:
                break
            if path.is_file() and _is_candidate_source(root, path) and path not in seen:
                selected.append(ExampleFile(path, _destination_name(root, path), "Representative project source file"))
                seen.add(path)

    return selected[:limit]


def _is_candidate_source(root: Path, path: Path) -> bool:
    """判断文件是否适合作为可读示例源码。"""

    if not is_text_file(path) or path.suffix.lower() not in CODE_EXTENSIONS:
        return False
    if not _is_not_generated(path):
        return False
    relative = path.relative_to(root)
    parts = {part.lower() for part in relative.parts}
    if {"tests"} & parts:
        return False
    return True


def _is_not_generated(path: Path) -> bool:
    """过滤构建产物、缓存目录和工具生成文件。"""

    lowered = str(path).lower()
    return not any(
        marker in lowered
        for marker in [
            "bin\\",
            "obj\\",
            "node_modules\\",
            ".git\\",
            ".ai\\",
            "__pycache__\\",
            "agents\\",
            "memory\\",
            "skills\\",
            "prompts\\",
        ]
    )


def _destination_name(root: Path, path: Path) -> str:
    """把原始相对路径映射为适合平铺存储的示例文件名。"""

    relative = path.relative_to(root)
    return "__".join(relative.parts)


def _sort_key(root: Path, path: Path) -> tuple[int, int, str]:
    """优先挑选常见源码根目录下、层级较浅的文件。"""

    if not path.is_file():
        return (99, 99, str(path))
    relative = path.relative_to(root)
    top = relative.parts[0].lower() if relative.parts else ""
    preferred = 0 if top in PREFERRED_ROOTS else 1
    depth = len(relative.parts)
    return (preferred, depth, str(relative))
