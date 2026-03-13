from __future__ import annotations

import shutil
from pathlib import Path

from ai_project.constants import AGENTS_DIR, AI_DIR, EXAMPLES_DIR, MEMORY_DIR, SKILLS_DIR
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
    overwrite_text(root / AI_DIR / "database.md", render_database_md(analysis))
    overwrite_text(root / AI_DIR / "api_spec.md", render_api_md(analysis))
    overwrite_text(root / "ai-project.config", render_config(analysis.stack))
    overwrite_text(root / AGENTS_DIR / "AGENTS.md", render_agents_md(analysis))
    overwrite_text(root / SKILLS_DIR / "build.md", render_build_skill(analysis))
    overwrite_text(root / SKILLS_DIR / "test.md", render_test_skill(analysis))
    overwrite_text(root / SKILLS_DIR / "api.md", render_api_skill(analysis))
    overwrite_text(root / SKILLS_DIR / "debug.md", render_debug_skill(analysis))
    overwrite_text(root / SKILLS_DIR / "migration.md", render_migration_skill(analysis))
    overwrite_text(root / SKILLS_DIR / "deploy.md", render_deploy_skill(analysis))
    overwrite_text(root / MEMORY_DIR / "conventions.md", render_conventions_md(analysis))

    outputs = [
        root / AI_DIR / "project.md",
        root / AI_DIR / "architecture.md",
        root / AI_DIR / "coding_rules.md",
        root / AI_DIR / "database.md",
        root / AI_DIR / "api_spec.md",
        root / Path("ai-project.config"),
        root / AGENTS_DIR / "AGENTS.md",
        root / SKILLS_DIR / "build.md",
        root / SKILLS_DIR / "test.md",
        root / SKILLS_DIR / "api.md",
        root / SKILLS_DIR / "debug.md",
        root / SKILLS_DIR / "migration.md",
        root / SKILLS_DIR / "deploy.md",
        root / MEMORY_DIR / "conventions.md",
    ]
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


def render_build_skill(analysis: ProjectAnalysis) -> str:
    """渲染构建技能说明。"""

    return _join_lines(
        [
            "# 构建",
            "",
            f"1. 运行 `{analysis.stack.build_command}`。",
            f"2. 运行 `{analysis.stack.test_command}`。",
            "3. 发现问题先修复再继续。",
        ]
    )


def render_test_skill(analysis: ProjectAnalysis) -> str:
    """渲染测试技能说明。"""

    return _join_lines(
        [
            "# 测试",
            "",
            f"1. 运行 `{analysis.stack.test_command}`。",
            "2. 检查失败现象和根因。",
            "3. 修复代码时同步更新测试。",
        ]
    )


def render_api_skill(analysis: ProjectAnalysis) -> str:
    """渲染 API 相关操作指南。"""

    lines = [
        "# 接口",
        "",
        "1. 先阅读 `.ai/api_spec.md` 和 `.ai/architecture.md`。",
        "2. 保持现有接口风格、命名和分层方式。",
    ]
    if analysis.api.endpoints:
        lines.append(f"3. 已识别到接口线索: {', '.join(analysis.api.endpoints[:5])}。")
    else:
        lines.append("3. 当前没有自动识别到接口，新增 API 前先查看示例代码。")
    return _join_lines(lines)


def render_debug_skill(analysis: ProjectAnalysis) -> str:
    """渲染调试流程说明。"""

    stack = analysis.stack
    lines = [
        "# 调试",
        "",
        "1. 用尽可能小的场景稳定复现问题。",
        f"2. 运行 `{stack.test_command}` 或最接近的验证命令。",
        "3. 检查日志、堆栈和失败路径。",
        "4. 条件允许时，先补回归测试再修复。",
        "5. 修改后重新运行构建和测试。",
    ]
    if stack.stack_id == "dotnet":
        lines.append("6. 对 ASP.NET Core 风格项目，重点检查控制器、服务、仓储和依赖注入注册。")
    elif stack.stack_id == "python":
        lines.append("6. 重点检查模块入口、包导入关系和运行环境假设。")
    elif stack.stack_id == "node":
        lines.append("6. 重点检查路由注册、脚本命令和环境配置。")
    return _join_lines(lines)


def render_migration_skill(analysis: ProjectAnalysis) -> str:
    """渲染数据库迁移说明。"""

    stack = analysis.stack
    lines = [
        "# 迁移",
        "",
        "1. 修改持久化行为前先查看 `.ai/database.md` 和当前 Schema 来源。",
        "2. 如果涉及 Schema 变更，在 `.ai/memory/decisions.md` 记录兼容性风险。",
    ]
    if stack.orm != "Unknown":
        lines.append(f"3. 保持现有 ORM 或数据访问方式: {stack.orm}。")
    else:
        lines.append("3. 默认保持现有数据访问风格，不要直接引入新的 ORM。")
    if stack.database != "Unknown":
        lines.append(f"4. 按识别出的数据库类型校验修改: {stack.database}。")
    else:
        lines.append("4. 生成迁移或 SQL 前先确认数据库方言假设。")
    lines.append("5. 发生 Schema 相关变更后更新 `.ai/database.md` 和相关示例。")
    return _join_lines(lines)


def render_deploy_skill(analysis: ProjectAnalysis) -> str:
    """渲染部署前检查说明。"""

    stack = analysis.stack
    lines = [
        "# 部署",
        "",
        f"1. 运行 `{stack.build_command}`。",
        f"2. 运行 `{stack.test_command}`。",
        "3. 校验环境配置、密钥处理方式和目标运行时假设。",
    ]
    if stack.run_command != "Unknown":
        lines.append(f"4. 条件允许时使用 `{stack.run_command}` 做启动冒烟验证。")
    else:
        lines.append("4. 条件允许时用项目自己的启动命令做冒烟验证。")
    lines.append("5. 在 `.ai/memory/decisions.md` 记录部署相关决策。")
    return _join_lines(lines)


def render_conventions_md(analysis: ProjectAnalysis) -> str:
    """渲染长期约定文档。"""

    lines = ["# 约定", ""]
    lines.extend(f"- {item}" for item in analysis.rules.naming_rules)
    lines.extend(f"- {item}" for item in analysis.rules.coding_rules)
    return _join_lines(lines)


def copy_examples(analysis: ProjectAnalysis) -> list[Path]:
    """复制示例源码，并刷新索引文件。"""

    examples_root = analysis.root / EXAMPLES_DIR
    if examples_root.exists():
        for existing in examples_root.iterdir():
            if existing.is_file():
                existing.unlink()
    outputs: list[Path] = []
    for example in analysis.examples:
        destination = examples_root / example.destination_name
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(example.source, destination)
        outputs.append(destination)
    index_path = examples_root / "README.md"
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


def _join_lines(lines: list[str]) -> str:
    """按统一格式拼接 Markdown 文本。"""

    return "\n".join(lines).rstrip() + "\n"
