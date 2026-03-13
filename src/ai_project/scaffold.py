from __future__ import annotations

from pathlib import Path

from ai_project.constants import AGENTS_DIR, AI_DIR, DOCS_DIR, EXAMPLES_DIR, FEATURES_DIR, MEMORY_DIR, PROMPTS_DIR, SKILLS_DIR
from ai_project.models import StackInfo
from ai_project.utils import ensure_directory, write_if_missing


def scaffold_paths(root: Path) -> list[Path]:
    """返回初始化项目时需要确保存在的目录列表。"""

    return [
        root / AI_DIR,
        root / EXAMPLES_DIR,
        root / AGENTS_DIR,
        root / MEMORY_DIR,
        root / SKILLS_DIR,
        root / PROMPTS_DIR,
        root / DOCS_DIR,
        root / FEATURES_DIR,
    ]


def initialize_structure(root: Path, stack: StackInfo | None = None) -> list[Path]:
    """创建 AI 项目基础目录，并补齐缺失的默认文件。"""

    created: list[Path] = []
    for path in scaffold_paths(root):
        if not path.exists():
            ensure_directory(path)
            created.append(path)

    stack = stack or StackInfo()
    for relative_path, content in default_files(stack).items():
        full_path = root / relative_path
        if write_if_missing(full_path, content):
            created.append(full_path)
    return created


def default_files(stack: StackInfo) -> dict[str, str]:
    """生成初始化阶段写入的默认文件内容。"""

    build_command = stack.build_command if stack.build_command != "Unknown" else "<fill build command>"
    test_command = stack.test_command if stack.test_command != "Unknown" else "<fill test command>"
    run_command = stack.run_command if stack.run_command != "Unknown" else "<fill run command>"
    return {
        "ai-project.config": render_config(stack),
        ".ai/project.md": _bilingual_text(
            (
                "# 项目概览\n\n"
                f"- 语言: {stack.language}\n"
                f"- 框架: {stack.framework}\n"
                f"- ORM / 数据访问: {stack.orm}\n"
                f"- 数据库: {stack.database}\n"
                f"- 缓存: {stack.cache}\n"
            ),
            (
                "# Project Overview\n\n"
                f"- Language: {stack.language}\n"
                f"- Framework: {stack.framework}\n"
                f"- ORM / Data Access: {stack.orm}\n"
                f"- Database: {stack.database}\n"
                f"- Cache: {stack.cache}\n"
            ),
        ),
        ".ai/architecture.md": _bilingual_text(
            "# 架构\n\n- 分析完成后补充。\n",
            "# Architecture\n\n- Fill after analysis.\n",
        ),
        ".ai/coding_rules.md": _bilingual_text(
            (
                "# 编码规则\n\n"
                "- 遵循项目现有架构。\n"
                "- 优先复用已有模式，而不是新造抽象。\n"
                "- 行为变更时补充或更新测试。\n"
            ),
            (
                "# Coding Rules\n\n"
                "- Follow project architecture.\n"
                "- Prefer existing patterns over invention.\n"
                "- Add tests for behavior changes.\n"
            ),
        ),
        ".ai/database.md": _bilingual_text(
            "# 数据库\n\n- 从迁移、Schema 文件或 ORM 实体中补充。\n",
            "# Database\n\n- Fill from migrations, schema files, or ORM entities.\n",
        ),
        ".ai/api_spec.md": _bilingual_text(
            "# 接口说明\n\n- 在这里记录对外暴露的 API。\n",
            "# API Spec\n\n- Record externally visible APIs here.\n",
        ),
        ".ai/examples/README.md": _bilingual_text(
            "# 示例代码\n\n- 分析完成后会把具有代表性的源码复制到这里。\n",
            "# Examples\n\n- Representative code examples will be copied here after analysis.\n",
        ),
        "agents/AGENTS.md": _bilingual_text(
            (
                "# AGENTS.md\n\n"
                "## 角色\n\n"
                "你是一个在现有代码库中工作的务实软件工程师。\n"
                "优先扩展已有模式，而不是引入新的抽象。\n\n"
                "## 语言偏好\n\n"
                "- 默认使用中文进行交流。\n"
                "- 生成和维护文档时默认输出中英双语，且中文在前、英文在后。\n\n"
                "## 技术栈\n\n"
                f"- 语言: {stack.language}\n"
                f"- 框架: {stack.framework}\n"
                f"- ORM / 数据访问: {stack.orm}\n\n"
                "## 命令\n\n"
                f"- 构建: `{build_command}`\n"
                f"- 测试: `{test_command}`\n"
                f"- 运行: `{run_command}`\n"
            ),
            (
                "# AGENTS.md\n\n"
                "## Role\n\n"
                "You are a pragmatic software engineer working in an existing codebase.\n"
                "Prefer extending existing patterns over introducing new abstractions.\n\n"
                "## Language Preferences\n\n"
                "- Use Chinese by default for interaction.\n"
                "- Generate and maintain bilingual documents by default, with Chinese first and English after it.\n\n"
                "## Tech Stack\n\n"
                f"- Language: {stack.language}\n"
                f"- Framework: {stack.framework}\n"
                f"- ORM / Data Access: {stack.orm}\n\n"
                "## Commands\n\n"
                f"- Build: `{build_command}`\n"
                f"- Test: `{test_command}`\n"
                f"- Run: `{run_command}`\n"
            ),
        ),
        "agents/CLAUDE.md": _bilingual_text("请先阅读 `agents/AGENTS.md`。\n", "Read `agents/AGENTS.md` first.\n"),
        "agents/CODEX.md": _bilingual_text("请先阅读 `agents/AGENTS.md`。\n", "Read `agents/AGENTS.md` first.\n"),
        "agents/CURSOR.md": _bilingual_text("请先阅读 `agents/AGENTS.md`。\n", "Read `agents/AGENTS.md` first.\n"),
        "agents/COPILOT.md": _bilingual_text("请先阅读 `agents/AGENTS.md`。\n", "Read `agents/AGENTS.md` first.\n"),
        "memory/decisions.md": _bilingual_text("# 决策记录\n", "# Decisions\n"),
        "memory/conventions.md": _bilingual_text("# 约定\n", "# Conventions\n"),
        "memory/lessons.md": _bilingual_text("# 经验记录\n", "# Lessons\n"),
        "memory/architecture_history.md": _bilingual_text("# 架构演进记录\n", "# Architecture History\n"),
        "docs/CHANGELOG.md": _bilingual_text("# 变更日志\n", "# Changelog\n"),
        "skills/build.md": _bilingual_text(
            f"# 构建\n\n1. 运行 `{build_command}`\n2. 运行 `{test_command}`\n",
            f"# Build\n\n1. Run `{build_command}`\n2. Run `{test_command}`\n",
        ),
        "skills/test.md": _bilingual_text(
            f"# 测试\n\n1. 运行 `{test_command}`\n2. 检查失败原因\n",
            f"# Test\n\n1. Run `{test_command}`\n2. Inspect failures\n",
        ),
        "skills/api.md": _bilingual_text(
            "# 接口\n\n1. 先查看 `.ai/api_spec.md`\n2. 遵循现有接口命名和风格\n",
            "# API\n\n1. Review `.ai/api_spec.md`\n2. Follow existing endpoint conventions\n",
        ),
        "skills/debug.md": _bilingual_text(
            (
                "# 调试\n\n"
                "1. 先复现问题\n"
                "2. 阅读日志和错误输出\n"
                "3. 先添加或更新失败测试\n"
                "4. 再实现修复\n"
                "5. 重新运行构建和测试\n"
            ),
            (
                "# Debug\n\n"
                "1. Reproduce the issue\n"
                "2. Read logs and error output\n"
                "3. Add or update a failing test\n"
                "4. Implement the fix\n"
                "5. Re-run build and tests\n"
            ),
        ),
        "skills/migration.md": _bilingual_text(
            (
                "# 迁移\n\n"
                "1. 检查当前 Schema 来源\n"
                "2. 记录兼容性风险\n"
                "3. 执行迁移修改\n"
                "4. 更新 `.ai/database.md`\n"
            ),
            (
                "# Migration\n\n"
                "1. Inspect current schema source\n"
                "2. Record backward-compatibility risks\n"
                "3. Apply migration changes\n"
                "4. Update `.ai/database.md`\n"
            ),
        ),
        "skills/deploy.md": _bilingual_text(
            (
                "# 部署\n\n"
                "1. 构建项目\n"
                "2. 运行测试\n"
                "3. 校验部署前置条件\n"
                "4. 记录发布说明\n"
            ),
            (
                "# Deploy\n\n"
                "1. Build the project\n"
                "2. Run tests\n"
                "3. Verify deployment prerequisites\n"
                "4. Record release notes\n"
            ),
        ),
        "prompts/implement_feature.md": feature_template("<feature-name>"),
        "prompts/fix_bug.md": bug_template(),
        "prompts/refactor.md": refactor_template(),
    }


def feature_template(name: str) -> str:
    """返回功能需求模板，默认采用中文优先的双语格式。"""

    return _bilingual_text(
        (
            f"# 功能: {name}\n\n"
            "## 背景\n\n"
            "说明为什么需要这个功能。\n\n"
            "## 需求\n\n"
            "- 需求 1\n"
            "- 需求 2\n\n"
            "## 约束\n\n"
            "- 复用现有架构\n"
            "- 除非明确要求，否则保持向后兼容\n\n"
            "## 验收标准\n\n"
            "- 功能行为已实现\n"
            "- 测试已新增或更新\n"
            "- 文档/上下文已按需更新\n"
        ),
        (
            f"# Feature: {name}\n\n"
            "## Background\n\n"
            "Describe why this feature is needed.\n\n"
            "## Requirements\n\n"
            "- Requirement 1\n"
            "- Requirement 2\n\n"
            "## Constraints\n\n"
            "- Reuse existing architecture\n"
            "- Keep backward compatibility unless explicitly changed\n\n"
            "## Acceptance Criteria\n\n"
            "- Behavior implemented\n"
            "- Tests added or updated\n"
            "- Docs/context updated when needed\n"
        ),
    )


def bug_template() -> str:
    """返回缺陷修复模板。"""

    return _bilingual_text(
        (
            "# 缺陷修复\n\n"
            "## 现象\n\n"
            "说明缺陷表现。\n\n"
            "## 期望行为\n\n"
            "说明正确行为。\n\n"
            "## 验收标准\n\n"
            "- 缺陷已复现\n"
            "- 修复已完成\n"
            "- 已补充回归测试\n"
        ),
        (
            "# Bug Fix\n\n"
            "## Symptom\n\n"
            "Describe the bug.\n\n"
            "## Expected Behavior\n\n"
            "Describe the correct behavior.\n\n"
            "## Acceptance Criteria\n\n"
            "- Bug reproduced\n"
            "- Fix implemented\n"
            "- Regression test added\n"
        ),
    )


def refactor_template() -> str:
    """返回重构说明模板。"""

    return _bilingual_text(
        (
            "# 重构\n\n"
            "## 目标\n\n"
            "说明希望改进的代码问题。\n\n"
            "## 约束\n\n"
            "- 保持行为不变\n"
            "- 除非明确说明，否则保留公开契约\n\n"
            "## 验收标准\n\n"
            "- 代码已简化\n"
            "- 测试仍然通过\n"
        ),
        (
            "# Refactor\n\n"
            "## Goal\n\n"
            "Describe the desired code improvement.\n\n"
            "## Constraints\n\n"
            "- Keep behavior unchanged\n"
            "- Preserve public contracts unless specified\n\n"
            "## Acceptance Criteria\n\n"
            "- Code simplified\n"
            "- Tests still pass\n"
        ),
    )


def render_config(stack: StackInfo) -> str:
    """渲染项目配置，并持久化默认语言偏好。"""

    return (
        "version = 1\n"
        f"stack = {stack.stack_id}\n"
        f"language = {stack.language}\n"
        f"framework = {stack.framework}\n"
        f"build_command = {stack.build_command}\n"
        f"test_command = {stack.test_command}\n"
        f"run_command = {stack.run_command}\n"
        "default_interaction_language = zh-CN\n"
        "documentation_format = bilingual\n"
        "documentation_languages = zh-CN,en-US\n"
        "documentation_language_order = zh-first\n"
    )


def _bilingual_text(chinese: str, english: str) -> str:
    """把中文和英文内容按“中文在前、英文在后”拼成同一份文档。"""

    return chinese.rstrip() + "\n\n" + english.rstrip() + "\n"
