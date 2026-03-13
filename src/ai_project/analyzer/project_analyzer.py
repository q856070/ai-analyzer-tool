from __future__ import annotations

from pathlib import Path

from ai_project.analyzer.api_spec_extractor import extract_api_info
from ai_project.analyzer.architecture_detector import detect_architecture
from ai_project.analyzer.db_schema_extractor import extract_database_info
from ai_project.analyzer.examples_selector import select_examples
from ai_project.analyzer.rules_extractor import extract_rules
from ai_project.analyzer.stack_detector import detect_stack
from ai_project.models import ProjectAnalysis


def analyze_project(root: Path) -> ProjectAnalysis:
    """串联各分析器，生成完整的项目分析结果。"""

    return ProjectAnalysis(
        root=root,
        stack=detect_stack(root),
        architecture=detect_architecture(root),
        rules=extract_rules(root),
        database=extract_database_info(root),
        api=extract_api_info(root),
        examples=select_examples(root),
    )
