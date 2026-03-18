from __future__ import annotations

import shutil
from pathlib import Path

from ai_project.constants import AGENTS_PATH, AI_DIR, EXAMPLES_DIR
from ai_project.models import ProjectAnalysis
from ai_project.scaffold import initialize_structure, render_config
from ai_project.utils import overwrite_text, today_iso


def write_analysis_outputs(analysis: ProjectAnalysis) -> list[Path]:
    """把分析结果写回项目文档、技能说明和示例目录。"""

    root = analysis.root
    initialize_structure(root, analysis.stack)

    overwrite_text(root / AI_DIR / "project.md", render_project_md(analysis))
    overwrite_text(root / AI_DIR / "architecture.md", render_architecture_md(analysis))
    overwrite_text(root / AI_DIR / "coding_rules.md", render_rules_md(analysis))
    overwrite_text(root / AI_DIR / "api_spec.md", render_api_md(analysis))
    overwrite_text(root / "ai-project.config", render_config(analysis.stack))
    overwrite_text(root / AGENTS_PATH, render_agents_md(analysis))

    outputs = [
        root / AI_DIR / "project.md",
        root / AI_DIR / "architecture.md",
        root / AI_DIR / "coding_rules.md",
        root / AI_DIR / "api_spec.md",
        root / Path("ai-project.config"),
        root / AGENTS_PATH,
    ]
    database_path = root / AI_DIR / "database.md"
    if _has_database_evidence(analysis):
        overwrite_text(database_path, render_database_md(analysis))
        outputs.append(database_path)
    outputs.extend(copy_examples(analysis))
    return outputs


def render_project_md(analysis: ProjectAnalysis) -> str:
    """渲染项目概览文档。"""

    stack = analysis.stack
    lines = [
        "# 项目概览",
        "",
        f"- 生成日期: {today_iso()}",
        f"- 语言: {_display_value(stack.language)}",
        f"- 框架: {_display_value(stack.framework)}",
        f"- 包管理器: {_display_value(stack.package_manager)}",
        f"- ORM / 数据访问: {_display_value(stack.orm)}",
        f"- 数据库: {_display_value(stack.database)}",
        f"- 缓存: {_display_value(stack.cache)}",
        f"- 构建命令: `{stack.build_command}`",
        f"- 测试命令: `{stack.test_command}`",
        f"- 运行命令: `{stack.run_command}`",
        "",
        "## 探测依据",
        "",
    ]
    lines.extend(f"- {item}" for item in stack.evidence or ["未捕获到探测依据。"])
    return _join_lines(lines)


def render_architecture_md(analysis: ProjectAnalysis) -> str:
    """渲染架构分析文档。"""

    info = analysis.architecture
    lines = [
        "# 架构",
        "",
        f"- 架构风格: {_display_value(info.architecture_name)}",
        "",
        "## 分层",
        "",
    ]
    lines.extend(f"- {item}" for item in info.layers)
    lines.extend(["", "## 职责", ""])
    lines.extend(f"- {item}" for item in info.responsibilities)
    lines.extend(["", "## 识别到的模块路径", ""])
    lines.extend(f"- {item}" for item in info.module_paths or ["未识别到明确的模块路径。"])
    return _join_lines(lines)


def render_rules_md(analysis: ProjectAnalysis) -> str:
    """渲染编码规则和命名规则文档。"""

    rules = analysis.rules
    lines = ["# 编码规则", "", "## 命名规则", ""]
    lines.extend(f"- {item}" for item in rules.naming_rules)
    lines.extend(["", "## 推断出的编码规则", ""])
    lines.extend(f"- {item}" for item in rules.coding_rules)
    lines.extend(["", "## 依据", ""])
    lines.extend(f"- {item}" for item in rules.evidence or ["未捕获到直接代码证据。"])
    return _join_lines(lines)


def render_database_md(analysis: ProjectAnalysis) -> str:
    """渲染数据库线索文档。"""

    database = analysis.database
    lines = ["# 数据库", "", "## 摘要", ""]
    lines.extend(f"- {item}" for item in database.summary)
    lines.extend(["", "## 表线索", ""])
    lines.extend(f"- {item}" for item in database.tables or ["未推断出表名。"])
    lines.extend(["", "## 依据", ""])
    lines.extend(f"- {item}" for item in database.evidence or ["未捕获到 Schema 证据。"])
    return _join_lines(lines)


def render_api_md(analysis: ProjectAnalysis) -> str:
    """渲染 API 探测结果。"""

    api = analysis.api
    lines = ["# 接口说明", "", "## 接口线索", ""]
    lines.extend(f"- {item}" for item in api.endpoints or ["未推断出接口。"])
    lines.extend(["", "## 依据", ""])
    lines.extend(f"- {item}" for item in api.evidence or ["未捕获到 API 证据。"])
    return _join_lines(lines)


def render_agents_md(analysis: ProjectAnalysis) -> str:
    """渲染代理工作约束文档。"""

    stack = analysis.stack
    architecture = analysis.architecture
    rules = analysis.rules
    lines = [
        "# AGENTS.md",
        "",
        "## 角色",
        "",
        "你是一个在现有代码库中工作的务实软件工程师。",
        "优先扩展已有模式，而不是引入新的抽象。",
        "",
        "## 语言偏好",
        "",
        "- 默认使用中文进行交流。",
        "- 所有 AI 相关说明文档保持中文。",
        "",
        "## 技术栈",
        "",
        f"- 语言: {_display_value(stack.language)}",
        f"- 框架: {_display_value(stack.framework)}",
        f"- ORM / 数据访问: {_display_value(stack.orm)}",
        f"- 数据库: {_display_value(stack.database)}",
        f"- 缓存: {_display_value(stack.cache)}",
        "",
        "## 架构",
        "",
        f"- 风格: {_display_value(architecture.architecture_name)}",
    ]
    lines.extend(f"- 分层: {item}" for item in architecture.layers)
    lines.extend(["", "## 规则", ""])
    lines.extend(f"- {item}" for item in rules.coding_rules)
    lines.extend(f"- {item}" for item in rules.naming_rules)
    lines.extend(
        [
            "",
            "## 命令",
            "",
            f"- 构建: `{stack.build_command}`",
            f"- 测试: `{stack.test_command}`",
            f"- 运行: `{stack.run_command}`",
            "",
            "## 边界",
            "",
            "- 遵循识别出的架构。",
            "- 行为变更时更新测试。",
            "- 涉及破坏性 Schema 或迁移历史变更前先确认。",
        ]
    )
    return _join_lines(lines)

def copy_examples(analysis: ProjectAnalysis) -> list[Path]:
    """复制示例源码，并刷新索引文件。"""

    examples_root = analysis.root / EXAMPLES_DIR
    index_path = examples_root / "README.md"
    if examples_root.exists():
        for existing in examples_root.iterdir():
            if existing.is_file() and existing != index_path:
                try:
                    existing.unlink()
                except PermissionError:
                    continue
    outputs: list[Path] = []
    for example in analysis.examples:
        destination = examples_root / example.destination_name
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(example.source, destination)
        outputs.append(destination)
    overwrite_text(index_path, render_examples_index(analysis))
    outputs.append(index_path)
    return outputs


def render_examples_index(analysis: ProjectAnalysis) -> str:
    """渲染示例文件索引。"""

    lines = [
        "# 示例代码",
        "",
        "以下是从被分析项目中挑选出的代表性源码文件。",
        "",
    ]
    if not analysis.examples:
        lines.append("- 没有自动推断出合适的示例文件。")
        return _join_lines(lines)

    for example in analysis.examples:
        relative = example.source.relative_to(analysis.root)
        lines.append(f"- `{example.destination_name}`")
        lines.append(f"  来源: `{relative}`")
        lines.append(f"  说明: {example.rationale}")
    return _join_lines(lines)


def _display_value(value: str) -> str:
    """把内部占位值转换成更适合面向用户展示的中文。"""

    return "未知" if value == "Unknown" else value


def _has_database_evidence(analysis: ProjectAnalysis) -> bool:
    """仅在识别到真实数据库线索时生成数据库文档。"""

    database = analysis.database
    return bool(database.tables or database.evidence)


def _join_lines(lines: list[str]) -> str:
    """按统一格式拼接 Markdown 文本。"""

    return "\n".join(lines).rstrip() + "\n"
