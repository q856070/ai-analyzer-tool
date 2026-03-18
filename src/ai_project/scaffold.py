from __future__ import annotations
from pathlib import Path

from ai_project.constants import AGENTS_PATH, AI_DIR, AI_DOCS_DIR, CLAUDE_DIR, EXAMPLES_DIR, FEATURES_DIR, MEMORY_DIR
from ai_project.models import StackInfo
from ai_project.utils import ensure_directory, write_if_missing


def scaffold_paths(root: Path) -> list[Path]:
    """返回初始化项目时需要确保存在的目录列表。"""

    return [
        root / AI_DIR,
        root / CLAUDE_DIR,
        root / EXAMPLES_DIR,
        root / MEMORY_DIR,
        root / AI_DOCS_DIR,
    ]


def initialize_structure(root: Path, stack: StackInfo | None = None) -> list[Path]:
    """创建 AI 项目基础目录，并补齐缺失的默认文件。"""

    created: list[Path] = []
    created.extend(_migrate_legacy_agents_dir(root))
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


def _migrate_legacy_agents_dir(root: Path) -> list[Path]:
    """把旧版 `.ai/agents` 目录迁移到 `.ai/AGENTS.md`。"""

    legacy_dir = root / AI_DIR / "agents"
    legacy_agents = legacy_dir / "AGENTS.md"
    target = root / AGENTS_PATH
    migrated: list[Path] = []

    if legacy_agents.exists() and not target.exists():
        ensure_directory(target.parent)
        shutil.copyfile(legacy_agents, target)
        migrated.append(target)

    if legacy_dir.exists():
        for path in sorted(legacy_dir.rglob("*"), reverse=True):
            try:
                if path.is_file():
                    path.unlink()
                elif path.is_dir():
                    path.rmdir()
            except OSError:
                continue
        try:
            legacy_dir.rmdir()
        except OSError:
            pass

    return migrated


def default_files(stack: StackInfo) -> dict[str, str]:
    """生成初始化阶段写入的默认文件内容。"""

    build_command = stack.build_command if stack.build_command != "Unknown" else "<填写构建命令>"
    test_command = stack.test_command if stack.test_command != "Unknown" else "<填写测试命令>"
    run_command = stack.run_command if stack.run_command != "Unknown" else "<填写运行命令>"
    return {
        "ai-project.config": render_config(stack),
        "AGENTS.md": render_root_agents_md(),
        "CLAUDE.md": render_root_agent_entry(),
        str(CLAUDE_DIR / "CLAUDE.md"): render_root_agent_entry(),
        str(AGENTS_PATH): _join_lines(
            [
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
                "- 生成和维护文档时仅输出中文说明。",
                "",
                "## 技术栈",
                "",
                f"- 语言: {_display_value(stack.language)}",
                f"- 框架: {_display_value(stack.framework)}",
                f"- ORM / 数据访问: {_display_value(stack.orm)}",
                "",
                "## 命令",
                "",
                f"- 构建: `{build_command}`",
                f"- 测试: `{test_command}`",
                f"- 运行: `{run_command}`",
            ]
        ),
        str(AI_DIR / "project.md"): _join_lines(
            [
                "# 项目概览",
                "",
                f"- 语言: {_display_value(stack.language)}",
                f"- 框架: {_display_value(stack.framework)}",
                f"- ORM / 数据访问: {_display_value(stack.orm)}",
                f"- 数据库: {_display_value(stack.database)}",
                f"- 缓存: {_display_value(stack.cache)}",
            ]
        ),
        str(AI_DIR / "architecture.md"): _join_lines(["# 架构", "", "- 分析完成后补充。"]),
        str(AI_DIR / "coding_rules.md"): _join_lines(
            [
                "# 编码规则",
                "",
                "- 遵循项目现有架构。",
                "- 优先复用已有模式，而不是新造抽象。",
                "- 行为变更时补充或更新测试。",
            ]
        ),
        str(AI_DIR / "api_spec.md"): _join_lines(["# 接口说明", "", "- 在这里记录对外暴露的 API。"]),
        str(EXAMPLES_DIR / "README.md"): _join_lines(["# 示例代码", "", "- 分析完成后会把具有代表性的源码复制到这里。"]),
        str(MEMORY_DIR / "lessons.md"): "# 经验记录\n",
        str(AI_DOCS_DIR / "CHANGELOG.md"): "# 变更日志\n",
    }


def feature_template(name: str) -> str:
    """返回功能需求模板。"""

    return _join_lines(
        [
            f"# 功能: {name}",
            "",
            "## 背景",
            "",
            "说明为什么需要这个功能。",
            "",
            "## 需求",
            "",
            "- 需求 1",
            "- 需求 2",
            "",
            "## 约束",
            "",
            "- 复用现有架构。",
            "- 除非明确要求，否则保持向后兼容。",
            "",
            "## 验收标准",
            "",
            "- 功能行为已实现。",
            "- 测试已新增或更新。",
            "- 文档或上下文已按需更新。",
        ]
    )


def bug_template() -> str:
    """返回缺陷修复模板。"""

    return _join_lines(
        [
            "# 缺陷修复",
            "",
            "## 现象",
            "",
            "说明缺陷表现。",
            "",
            "## 期望行为",
            "",
            "说明正确行为。",
            "",
            "## 验收标准",
            "",
            "- 缺陷已复现。",
            "- 修复已完成。",
            "- 已补充回归测试。",
        ]
    )


def refactor_template() -> str:
    """返回重构说明模板。"""

    return _join_lines(
        [
            "# 重构",
            "",
            "## 目标",
            "",
            "说明希望改进的代码问题。",
            "",
            "## 约束",
            "",
            "- 保持行为不变。",
            "- 除非明确说明，否则保留公开契约。",
            "",
            "## 验收标准",
            "",
            "- 代码已简化。",
            "- 测试仍然通过。",
        ]
    )


def render_config(stack: StackInfo) -> str:
    """渲染项目配置，并持久化中文文档偏好。"""

    return (
        "version = 1\n"
        f"stack = {stack.stack_id}\n"
        f"language = {stack.language}\n"
        f"framework = {stack.framework}\n"
        f"build_command = {stack.build_command}\n"
        f"test_command = {stack.test_command}\n"
        f"run_command = {stack.run_command}\n"
        "default_interaction_language = zh-CN\n"
        "documentation_format = chinese\n"
        "documentation_languages = zh-CN\n"
        f"ai_workspace_root = {AI_DIR.as_posix()}\n"
        f"agents_path = {AGENTS_PATH.as_posix()}\n"
        f"memory_dir = {MEMORY_DIR.as_posix()}\n"
        f"features_dir = {FEATURES_DIR.as_posix()}\n"
        f"changelog_path = {(AI_DOCS_DIR / 'CHANGELOG.md').as_posix()}\n"
    )


def render_root_agents_md() -> str:
    """渲染仓库根目录的 Agent 入口文件，引导工具读取 .ai 脚手架。"""

    return _join_lines(
        [
            "# AGENTS.md",
            "",
            "开始任何分析、编码、修改前，先阅读以下项目上下文：",
            "",
            "1. `.ai/project.md`",
            "2. `.ai/architecture.md`",
            "3. `.ai/coding_rules.md`",
            "4. `.ai/database.md`",
            "5. `.ai/api_spec.md`",
            "",
            "如果以下内容存在，也一并参考：",
            "",
            "- `.ai/database.md`",
            "- `.ai/memory/decisions.md`",
            "- `.ai/memory/lessons.md`",
            "- `.ai/prompts/features/`",
            "- `.ai/docs/CHANGELOG.md`",
            "- `.ai/examples/`",
            "",
            "工作要求：",
            "",
            "- 默认使用中文交流和输出。",
            "- 优先遵循现有架构和代码风格。",
            "- 优先复用现有实现，不随意引入新抽象。",
            "- 涉及行为变更时同步更新测试。",
        ]
    )


def render_root_agent_entry() -> str:
    """渲染 Claude/Codex 等根目录入口文件。"""

    return _join_lines(
        [
            "先阅读 `AGENTS.md`。",
            "默认使用中文。",
        ]
    )


def _display_value(value: str) -> str:
    """把内部占位值转换成更适合面向用户展示的中文。"""

    return "未知" if value == "Unknown" else value


def _join_lines(lines: list[str]) -> str:
    """按统一格式拼接 Markdown 文本。"""

    return "\n".join(lines).rstrip() + "\n"
