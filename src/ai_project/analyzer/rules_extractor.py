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

    naming_rules = [f"后缀 `{suffix}` 出现在 {count} 个文件中" for suffix, count in name_counter.most_common() if count > 0]
    coding_rules = []
    if async_hits:
        coding_rules.append("代码库中存在异步模式，扩展功能时优先复用 async 风格。")
    if result_hits:
        coding_rules.append("代码库中存在统一返回包装类型，新增接口时保持现有响应封装约定。")
    if not coding_rules:
        coding_rules.append("暂未自动推断出强约束的代码规则，优先以示例代码和架构文档为准。")

    return RulesInfo(
        naming_rules=naming_rules or ["暂未推断出稳定的命名约定。"],
        coding_rules=coding_rules,
        evidence=evidence,
    )
