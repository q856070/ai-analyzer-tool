from __future__ import annotations

from pathlib import Path

from ai_project.changelog import record_feature_log
from ai_project.constants import FEATURES_DIR
from ai_project.feature_context import find_related_architecture_paths, find_related_docs, find_related_endpoints
from ai_project.scaffold import feature_template, initialize_structure
from ai_project.utils import read_text_safe, slugify, today_iso, write_if_missing


def run_feature(root: Path, name: str) -> Path:
    """创建带项目上下文的功能说明文档。"""

    initialize_structure(root)
    slug = slugify(name)
    path = root / FEATURES_DIR / f"{slug}.md"
    related_docs = find_related_docs(root, name)
    related_modules = find_related_architecture_paths(root, name)
    related_endpoints = find_related_endpoints(root, name)
    content = (
        feature_template(name).rstrip()
        + _render_detected_context(root, related_docs, related_modules, related_endpoints)
        + f"\n\n## 元数据\n\n- 名称: {name}\n- 标识: {slug}\n- 创建时间: {today_iso()}\n"
    )
    created = write_if_missing(path, content)
    record_feature_log(root, name, path, related_docs, existed=not created)
    return path


def _render_detected_context(root: Path, related_docs: list[Path], related_modules: list[str], related_endpoints: list[str]) -> str:
    """追加项目上下文，让功能草案可以直接进入开发。"""

    lines = [
        "",
        "## 检测到的项目上下文",
        "",
    ]
    if related_docs:
        lines.append("- 相关文档:")
        lines.extend(f"  - `{path.relative_to(root)}`" for path in related_docs)
    else:
        lines.append("- 相关文档: 未根据功能名自动匹配到现有需求文档，请手动补充。")

    if related_modules:
        lines.append("- 可能涉及模块:")
        lines.extend(f"  - `{item}`" for item in related_modules)
    else:
        lines.append("- 可能涉及模块: 未从 `.ai/architecture.md` 自动匹配到模块。")

    if related_endpoints:
        lines.append("- 相关接口候选:")
        lines.extend(f"  - `{item}`" for item in related_endpoints)
    else:
        lines.append("- 相关接口候选: 未从 `.ai/api_spec.md` 自动匹配到接口。")

    if related_docs:
        lines.extend(_render_doc_excerpt_section(root, related_docs))
    return "\n".join(lines)


def _render_doc_excerpt_section(root: Path, related_docs: list[Path]) -> list[str]:
    """补充文档摘要，方便直接进入实现阶段。"""

    lines = ["", "## 现有文档摘要", ""]
    for path in related_docs[:3]:
        summary_line = _first_meaningful_line(path)
        lines.append(f"- `{path.relative_to(root)}`: {summary_line}")
    return lines


def _first_meaningful_line(path: Path) -> str:
    """提取文档中第一条有意义的摘要行。"""

    for raw_line in read_text_safe(path).splitlines():
        line = raw_line.strip().lstrip("#").strip()
        if line:
            return line
    return "未提取到摘要。"
