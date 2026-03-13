from __future__ import annotations

import re
from pathlib import Path

from ai_project.models import DatabaseInfo
from ai_project.utils import read_text_safe


CREATE_TABLE_RE = re.compile(r"create\s+table\s+([`\[]?[\w.]+[`\]]?)", re.IGNORECASE)
SUGAR_TABLE_RE = re.compile(r'SugarTable\s*\(\s*"([^"]+)"\s*\)')
PROPERTY_RE = re.compile(r"public\s+\w+[<>\w, ?]*\s+(\w+)\s*{", re.IGNORECASE)


def extract_database_info(root: Path) -> DatabaseInfo:
    """从 SQL 和 ORM 标记中提取数据库表线索。"""

    tables: list[str] = []
    evidence: list[str] = []
    summary: list[str] = []

    for path in root.rglob("*"):
        if not path.is_file():
            continue
        if path.suffix.lower() not in {".sql", ".cs", ".ts", ".py", ".java"}:
            continue
        text = read_text_safe(path)
        if not text:
            continue

        for table in CREATE_TABLE_RE.findall(text):
            tables.append(_clean_name(table))
            if len(evidence) < 8:
                evidence.append(f"{path.relative_to(root)} -> create table {table}")

        for table in SUGAR_TABLE_RE.findall(text):
            tables.append(table)
            # 属性名可以帮助快速理解实体映射的大致字段结构。
            props = PROPERTY_RE.findall(text)[:5]
            descriptor = ", ".join(props) if props else "table mapping found"
            summary.append(f"{table}: {descriptor}")
            if len(evidence) < 8:
                evidence.append(f"{path.relative_to(root)} -> SugarTable({table})")

    unique_tables = sorted(dict.fromkeys(tables))
    if unique_tables and not summary:
        summary = [f"Discovered {len(unique_tables)} table hints from SQL or ORM mappings."]
    if not unique_tables:
        summary = ["No explicit schema definition detected; inspect migrations, ORM models, or schema export files."]

    return DatabaseInfo(summary=summary, tables=unique_tables, evidence=evidence)


def _clean_name(value: str) -> str:
    """移除 SQL 方言中的表名包裹符号。"""

    return value.strip("`[]")
