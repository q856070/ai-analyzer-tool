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
    """渲染项目概览文档，输出中英双语内容。"""

    stack = analysis.stack
    chinese_lines = [
        "# 项目概览",
        "",
        f"- 生成日期: {today_iso()}",
        f"- 语言: {stack.language}",
        f"- 框架: {stack.framework}",
        f"- 包管理器: {stack.package_manager}",
        f"- ORM / 数据访问: {stack.orm}",
        f"- 数据库: {stack.database}",
        f"- 缓存: {stack.cache}",
        f"- 构建命令: `{stack.build_command}`",
        f"- 测试命令: `{stack.test_command}`",
        f"- 运行命令: `{stack.run_command}`",
        "",
        "## 探测依据",
        "",
    ]
    chinese_lines.extend(f"- {item}" for item in stack.evidence or ["未捕获到探测依据"])
    english_lines = [
        "# Project Overview",
        "",
        f"- Generated on: {today_iso()}",
        f"- Language: {stack.language}",
        f"- Framework: {stack.framework}",
        f"- Package Manager: {stack.package_manager}",
        f"- ORM / Data Access: {stack.orm}",
        f"- Database: {stack.database}",
        f"- Cache: {stack.cache}",
        f"- Build Command: `{stack.build_command}`",
        f"- Test Command: `{stack.test_command}`",
        f"- Run Command: `{stack.run_command}`",
        "",
        "## Detection Evidence",
        "",
    ]
    english_lines.extend(f"- {item}" for item in stack.evidence or ["No evidence captured"])
    return _render_bilingual_lines(chinese_lines, english_lines)


def render_architecture_md(analysis: ProjectAnalysis) -> str:
    """渲染架构分析文档。"""

    info = analysis.architecture
    chinese_lines = [
        "# 架构",
        "",
        f"- 架构风格: {info.architecture_name}",
        "",
        "## 分层",
        "",
    ]
    chinese_lines.extend(f"- {layer}" for layer in info.layers)
    chinese_lines.extend(["", "## 职责", ""])
    chinese_lines.extend(f"- {item}" for item in info.responsibilities)
    chinese_lines.extend(["", "## 识别到的模块路径", ""])
    chinese_lines.extend(f"- {item}" for item in info.module_paths or ["未识别到明确的架构目录"])
    english_lines = [
        "# Architecture",
        "",
        f"- Architecture Style: {info.architecture_name}",
        "",
        "## Layers",
        "",
    ]
    english_lines.extend(f"- {layer}" for layer in info.layers)
    english_lines.extend(["", "## Responsibilities", ""])
    english_lines.extend(f"- {item}" for item in info.responsibilities)
    english_lines.extend(["", "## Detected Module Paths", ""])
    english_lines.extend(f"- {item}" for item in info.module_paths or ["No explicit architecture directories detected"])
    return _render_bilingual_lines(chinese_lines, english_lines)


def render_rules_md(analysis: ProjectAnalysis) -> str:
    """渲染编码规则和命名规则文档。"""

    rules = analysis.rules
    chinese_lines = ["# 编码规则", "", "## 命名规则", ""]
    chinese_lines.extend(f"- {item}" for item in rules.naming_rules)
    chinese_lines.extend(["", "## 推断出的编码规则", ""])
    chinese_lines.extend(f"- {item}" for item in rules.coding_rules)
    chinese_lines.extend(["", "## 依据", ""])
    chinese_lines.extend(f"- {item}" for item in rules.evidence or ["未捕获到直接代码证据"])
    english_lines = ["# Coding Rules", "", "## Naming Rules", ""]
    english_lines.extend(f"- {item}" for item in rules.naming_rules)
    english_lines.extend(["", "## Inferred Coding Rules", ""])
    english_lines.extend(f"- {item}" for item in rules.coding_rules)
    english_lines.extend(["", "## Evidence", ""])
    english_lines.extend(f"- {item}" for item in rules.evidence or ["No direct code evidence captured"])
    return _render_bilingual_lines(chinese_lines, english_lines)


def render_database_md(analysis: ProjectAnalysis) -> str:
    """渲染数据库线索文档。"""

    database = analysis.database
    chinese_lines = ["# 数据库", "", "## 摘要", ""]
    chinese_lines.extend(f"- {item}" for item in database.summary)
    chinese_lines.extend(["", "## 表线索", ""])
    chinese_lines.extend(f"- {item}" for item in database.tables or ["未推断出表名"])
    chinese_lines.extend(["", "## 依据", ""])
    chinese_lines.extend(f"- {item}" for item in database.evidence or ["未捕获到 Schema 证据"])
    english_lines = ["# Database", "", "## Summary", ""]
    english_lines.extend(f"- {item}" for item in database.summary)
    english_lines.extend(["", "## Table Hints", ""])
    english_lines.extend(f"- {item}" for item in database.tables or ["No tables inferred"])
    english_lines.extend(["", "## Evidence", ""])
    english_lines.extend(f"- {item}" for item in database.evidence or ["No schema evidence captured"])
    return _render_bilingual_lines(chinese_lines, english_lines)


def render_api_md(analysis: ProjectAnalysis) -> str:
    """渲染 API 探测结果。"""

    api = analysis.api
    chinese_lines = ["# 接口说明", "", "## 接口线索", ""]
    chinese_lines.extend(f"- {item}" for item in api.endpoints or ["未推断出接口"])
    chinese_lines.extend(["", "## 依据", ""])
    chinese_lines.extend(f"- {item}" for item in api.evidence or ["未捕获到 API 证据"])
    english_lines = ["# API Spec", "", "## Endpoint Hints", ""]
    english_lines.extend(f"- {item}" for item in api.endpoints or ["No endpoints inferred"])
    english_lines.extend(["", "## Evidence", ""])
    english_lines.extend(f"- {item}" for item in api.evidence or ["No API evidence captured"])
    return _render_bilingual_lines(chinese_lines, english_lines)


def render_agents_md(analysis: ProjectAnalysis) -> str:
    """渲染代理工作约束文档。"""

    stack = analysis.stack
    architecture = analysis.architecture
    rules = analysis.rules
    chinese_lines = [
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
        "- 生成和维护文档时默认输出中英双语，且中文在前、英文在后。",
        "",
        "## 技术栈",
        "",
        f"- 语言: {stack.language}",
        f"- 框架: {stack.framework}",
        f"- ORM / 数据访问: {stack.orm}",
        f"- 数据库: {stack.database}",
        f"- 缓存: {stack.cache}",
        "",
        "## 架构",
        "",
        f"- 风格: {architecture.architecture_name}",
    ]
    chinese_lines.extend(f"- 分层: {layer}" for layer in architecture.layers)
    chinese_lines.extend(["", "## 规则", ""])
    chinese_lines.extend(f"- {item}" for item in rules.coding_rules)
    chinese_lines.extend(f"- {item}" for item in rules.naming_rules)
    chinese_lines.extend([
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
    ])
    english_lines = [
        "# AGENTS.md",
        "",
        "## Role",
        "",
        "You are a pragmatic software engineer working in an existing codebase.",
        "Prefer extending existing patterns over introducing new abstractions.",
        "",
        "## Language Preferences",
        "",
        "- Use Chinese by default for interaction.",
        "- Generate and maintain bilingual documents by default, with Chinese first and English after it.",
        "",
        "## Tech Stack",
        "",
        f"- Language: {stack.language}",
        f"- Framework: {stack.framework}",
        f"- ORM / Data Access: {stack.orm}",
        f"- Database: {stack.database}",
        f"- Cache: {stack.cache}",
        "",
        "## Architecture",
        "",
        f"- Style: {architecture.architecture_name}",
    ]
    english_lines.extend(f"- Layer: {layer}" for layer in architecture.layers)
    english_lines.extend(["", "## Rules", ""])
    english_lines.extend(f"- {item}" for item in rules.coding_rules)
    english_lines.extend(f"- {item}" for item in rules.naming_rules)
    english_lines.extend([
        "",
        "## Commands",
        "",
        f"- Build: `{stack.build_command}`",
        f"- Test: `{stack.test_command}`",
        f"- Run: `{stack.run_command}`",
        "",
        "## Boundaries",
        "",
        "- Follow the detected architecture.",
        "- Update tests for behavior changes.",
        "- Ask before destructive schema or migration history changes.",
    ])
    return _render_bilingual_lines(chinese_lines, english_lines)


def render_build_skill(analysis: ProjectAnalysis) -> str:
    """渲染构建技能说明。"""

    return _render_bilingual_lines(
        [
            "# 构建",
            "",
            f"1. 运行 `{analysis.stack.build_command}`",
            f"2. 运行 `{analysis.stack.test_command}`",
            "3. 先修复问题再继续。",
        ],
        [
            "# Build",
            "",
            f"1. Run `{analysis.stack.build_command}`",
            f"2. Run `{analysis.stack.test_command}`",
            "3. Fix issues before proceeding",
        ],
    )


def render_test_skill(analysis: ProjectAnalysis) -> str:
    """渲染测试技能说明。"""

    return _render_bilingual_lines(
        [
            "# 测试",
            "",
            f"1. 运行 `{analysis.stack.test_command}`",
            "2. 检查失败现象和根因。",
            "3. 修复代码时同步更新测试。",
        ],
        [
            "# Test",
            "",
            f"1. Run `{analysis.stack.test_command}`",
            "2. Inspect failures and root causes",
            "3. Update tests together with code fixes",
        ],
    )


def render_api_skill(analysis: ProjectAnalysis) -> str:
    """渲染 API 相关操作指南。"""

    chinese_lines = [
        "# 接口",
        "",
        "1. 先阅读 `.ai/api_spec.md` 和 `.ai/architecture.md`。",
        "2. 保持现有接口风格、命名和分层方式。",
    ]
    english_lines = [
        "# API",
        "",
        "1. Read `.ai/api_spec.md` and `.ai/architecture.md` first.",
        "2. Preserve the existing endpoint style, naming, and layering.",
    ]
    if analysis.api.endpoints:
        preview = ", ".join(analysis.api.endpoints[:5])
        chinese_lines.append(f"3. 已识别到接口线索: {preview}。")
        english_lines.append(f"3. Existing endpoint hints detected: {preview}.")
    else:
        chinese_lines.append("3. 当前没有自动识别到接口，新增 API 前先查看示例代码。")
        english_lines.append("3. No endpoint was inferred automatically; inspect examples before adding new APIs.")
    return _render_bilingual_lines(chinese_lines, english_lines)


def render_debug_skill(analysis: ProjectAnalysis) -> str:
    """渲染调试流程说明。"""

    stack = analysis.stack
    chinese_lines = [
        "# 调试",
        "",
        "1. 用尽可能小的场景稳定复现问题。",
        f"2. 运行 `{stack.test_command}` 或最接近的验证命令。",
        "3. 检查日志、堆栈和失败路径。",
        "4. 条件允许时，先补回归测试再修复。",
        "5. 修改后重新运行构建和测试。",
    ]
    english_lines = [
        "# Debug",
        "",
        "1. Reproduce the issue with the smallest possible scenario.",
        f"2. Run `{stack.test_command}` or the closest existing verification command.",
        "3. Inspect logs, stack traces, and failing code paths.",
        "4. Add or update a regression test before applying the fix when feasible.",
        "5. Re-run build and tests after the change.",
    ]
    if stack.stack_id == "dotnet":
        chinese_lines.append("6. 对 ASP.NET Core 风格项目，重点检查控制器、服务、仓储和依赖注入注册。")
        english_lines.append("6. For ASP.NET Core style apps, inspect controllers, services, repositories, and dependency injection registrations.")
    elif stack.stack_id == "python":
        chinese_lines.append("6. 重点检查模块入口、包导入关系和运行环境假设。")
        english_lines.append("6. Inspect module entrypoints, package imports, and runtime environment assumptions.")
    elif stack.stack_id == "node":
        chinese_lines.append("6. 重点检查路由注册、脚本命令和环境配置。")
        english_lines.append("6. Inspect route wiring, package scripts, and environment-specific configuration.")
    return _render_bilingual_lines(chinese_lines, english_lines)


def render_migration_skill(analysis: ProjectAnalysis) -> str:
    """渲染数据库迁移说明。"""

    stack = analysis.stack
    chinese_lines = [
        "# 迁移",
        "",
        "1. 修改持久化行为前先查看 `.ai/database.md` 和当前 Schema 来源。",
        "2. 如果涉及 Schema 变更，在 `memory/decisions.md` 记录兼容性风险。",
    ]
    english_lines = [
        "# Migration",
        "",
        "1. Inspect `.ai/database.md` and current schema sources before changing persistence behavior.",
        "2. Record backward-compatibility risks in `memory/decisions.md` when schema changes are required.",
    ]
    if stack.orm != "Unknown":
        chinese_lines.append(f"3. 保持现有 ORM/数据访问方式: {stack.orm}。")
        english_lines.append(f"3. Preserve the existing ORM/data access approach: {stack.orm}.")
    else:
        chinese_lines.append("3. 默认保持现有数据访问风格，不要直接引入新的 ORM。")
        english_lines.append("3. Preserve the existing data access style instead of introducing a new ORM by default.")
    if stack.database != "Unknown":
        chinese_lines.append(f"4. 按识别出的数据库类型校验修改: {stack.database}。")
        english_lines.append(f"4. Validate changes against the detected database type: {stack.database}.")
    else:
        chinese_lines.append("4. 生成迁移或 SQL 前先确认数据库方言假设。")
        english_lines.append("4. Validate database dialect assumptions before generating migrations or SQL.")
    chinese_lines.append("5. 发生 Schema 相关变更后更新 `.ai/database.md` 和相关示例。")
    english_lines.append("5. Update `.ai/database.md` and relevant examples after schema-affecting changes.")
    return _render_bilingual_lines(chinese_lines, english_lines)


def render_deploy_skill(analysis: ProjectAnalysis) -> str:
    """渲染部署前检查说明。"""

    stack = analysis.stack
    chinese_lines = [
        "# 部署",
        "",
        f"1. 运行 `{stack.build_command}`。",
        f"2. 运行 `{stack.test_command}`。",
        "3. 校验环境配置、密钥处理方式和目标运行时假设。",
    ]
    english_lines = [
        "# Deploy",
        "",
        f"1. Run `{stack.build_command}`.",
        f"2. Run `{stack.test_command}`.",
        "3. Verify environment configuration, secrets handling, and target runtime assumptions.",
    ]
    if stack.run_command != "Unknown":
        chinese_lines.append(f"4. 条件允许时使用 `{stack.run_command}` 做启动冒烟验证。")
        english_lines.append(f"4. Smoke-test startup with `{stack.run_command}` when practical.")
    else:
        chinese_lines.append("4. 条件允许时用项目自己的启动命令做冒烟验证。")
        english_lines.append("4. Smoke-test startup with the project-specific run command when practical.")
    chinese_lines.append("5. 在 `memory/decisions.md` 记录部署相关决策。")
    english_lines.append("5. Record deployment-specific decisions in `memory/decisions.md`.")
    return _render_bilingual_lines(chinese_lines, english_lines)


def render_conventions_md(analysis: ProjectAnalysis) -> str:
    """渲染长期约定文档。"""

    chinese_lines = ["# 约定", ""]
    chinese_lines.extend(f"- {item}" for item in analysis.rules.naming_rules)
    chinese_lines.extend(f"- {item}" for item in analysis.rules.coding_rules)
    english_lines = ["# Conventions", ""]
    english_lines.extend(f"- {item}" for item in analysis.rules.naming_rules)
    english_lines.extend(f"- {item}" for item in analysis.rules.coding_rules)
    return _render_bilingual_lines(chinese_lines, english_lines)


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

    chinese_lines = [
        "# 示例代码",
        "",
        "以下是从被分析项目中挑选出的代表性源码文件。",
        "",
    ]
    english_lines = [
        "# Examples",
        "",
        "Representative source files selected from the analyzed project.",
        "",
    ]
    if not analysis.examples:
        chinese_lines.append("- 没有自动推断出合适的示例文件。")
        english_lines.append("- No suitable examples were inferred automatically.")
        return _render_bilingual_lines(chinese_lines, english_lines)

    for example in analysis.examples:
        relative = example.source.relative_to(analysis.root)
        chinese_lines.append(f"- `{example.destination_name}`")
        chinese_lines.append(f"  source: `{relative}`")
        chinese_lines.append(f"  rationale: {example.rationale}")
        english_lines.append(f"- `{example.destination_name}`")
        english_lines.append(f"  source: `{relative}`")
        english_lines.append(f"  rationale: {example.rationale}")
    return _render_bilingual_lines(chinese_lines, english_lines)


def _render_bilingual_lines(chinese_lines: list[str], english_lines: list[str]) -> str:
    """按统一顺序拼接双语 Markdown 行。"""

    return "\n".join(chinese_lines).rstrip() + "\n\n" + "\n".join(english_lines).rstrip() + "\n"
