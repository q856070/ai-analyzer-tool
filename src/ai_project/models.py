from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path


@dataclass(slots=True)
class StackInfo:
    """描述项目技术栈、命令和探测证据。"""

    language: str = "Unknown"
    framework: str = "Unknown"
    package_manager: str = "Unknown"
    orm: str = "Unknown"
    database: str = "Unknown"
    cache: str = "Unknown"
    test_command: str = "Unknown"
    build_command: str = "Unknown"
    run_command: str = "Unknown"
    stack_id: str = "generic"
    evidence: list[str] = field(default_factory=list)


@dataclass(slots=True)
class ArchitectureInfo:
    """描述项目架构名称、层次和职责。"""

    architecture_name: str = "Unknown"
    layers: list[str] = field(default_factory=list)
    module_paths: list[str] = field(default_factory=list)
    responsibilities: list[str] = field(default_factory=list)


@dataclass(slots=True)
class RulesInfo:
    """汇总命名约定、编码规则和推断证据。"""

    naming_rules: list[str] = field(default_factory=list)
    coding_rules: list[str] = field(default_factory=list)
    evidence: list[str] = field(default_factory=list)


@dataclass(slots=True)
class DatabaseInfo:
    """保存数据库线索、表名和来源证据。"""

    summary: list[str] = field(default_factory=list)
    tables: list[str] = field(default_factory=list)
    evidence: list[str] = field(default_factory=list)


@dataclass(slots=True)
class ApiInfo:
    """保存接口路径和对应的提取证据。"""

    endpoints: list[str] = field(default_factory=list)
    evidence: list[str] = field(default_factory=list)


@dataclass(slots=True)
class ExampleFile:
    """表示被选中的示例源码文件及其说明。"""

    source: Path
    destination_name: str
    rationale: str


@dataclass(slots=True)
class ProjectAnalysis:
    """聚合一次项目分析得到的全部结果。"""

    root: Path
    stack: StackInfo
    architecture: ArchitectureInfo
    rules: RulesInfo
    database: DatabaseInfo
    api: ApiInfo
    examples: list[ExampleFile] = field(default_factory=list)
