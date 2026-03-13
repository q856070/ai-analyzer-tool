from __future__ import annotations

import re
from collections import Counter
from pathlib import Path

from ai_project.models import RulesInfo
from ai_project.utils import is_text_file, read_text_safe


SUFFIXES = ["Entity", "Service", "Controller", "Repository", "Dto", "Model"]


def extract_rules(root: Path) -> RulesInfo:
    """从文件命名和代码片段中提取项目约定。"""

    name_counter: Counter[str] = Counter()
    evidence: list[str] = []
    async_hits = 0
    result_hits = 0

    for path in root.rglob("*"):
        if not path.is_file() or not is_text_file(path):
            continue
        stem = path.stem
        for suffix in SUFFIXES:
            if stem.endswith(suffix):
                name_counter[suffix] += 1
        text = read_text_safe(path, limit=20_000)
        if re.search(r"\basync\b", text):
            async_hits += 1
        if "Result<" in text or "Result <" in text or "ActionResult" in text:
            result_hits += 1
        if len(evidence) < 6 and any(stem.endswith(suffix) for suffix in SUFFIXES):
            evidence.append(str(path.relative_to(root)))

    naming_rules = [f"{suffix} suffix appears in {count} files" for suffix, count in name_counter.most_common() if count > 0]
    coding_rules = []
    if async_hits:
        coding_rules.append("Asynchronous patterns are used in the codebase; prefer async APIs when extending behavior.")
    if result_hits:
        coding_rules.append("Wrapped return types appear in the codebase; preserve existing response envelope conventions.")
    if not coding_rules:
        coding_rules.append("No strong code-level rules were inferred automatically; use examples and architecture as the primary source of truth.")

    return RulesInfo(
        naming_rules=naming_rules or ["No strong naming convention inferred yet."],
        coding_rules=coding_rules,
        evidence=evidence,
    )
