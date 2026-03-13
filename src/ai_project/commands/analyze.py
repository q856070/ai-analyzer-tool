from __future__ import annotations

from pathlib import Path

from ai_project.changelog import record_analysis_log
from ai_project.analyzer.project_analyzer import analyze_project
from ai_project.generator.documents import write_analysis_outputs


def run_analyze(root: Path) -> list[Path]:
    """分析目标项目并刷新所有 AI 相关文档。"""

    analysis = analyze_project(root)
    outputs = write_analysis_outputs(analysis)
    record_analysis_log(root, analysis, outputs, "analyze")
    return outputs
