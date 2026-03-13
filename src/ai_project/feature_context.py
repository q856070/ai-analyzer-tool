from __future__ import annotations

from pathlib import Path

from ai_project.constants import AI_DIR, FEATURES_DIR, PROJECT_DOCS_DIR
from ai_project.utils import read_text_safe, slugify


def feature_tokens(name: str) -> list[str]:
    """Normalize the requested feature name into searchable tokens."""

    tokens = [token for token in slugify(name).split("-") if token and not token.isdigit()]
    return tokens or [slugify(name)]


def find_related_docs(root: Path, feature_name: str, limit: int = 6) -> list[Path]:
    """Find existing requirement or implementation docs that likely match the feature."""

    tokens = set(feature_tokens(feature_name))
    doc_candidates: list[tuple[int, Path]] = []
    generated_candidates: list[tuple[int, Path]] = []
    for path in _iter_candidate_docs(root):
        haystack = f"{path.stem.lower()} {path.name.lower()}"
        score = sum(1 for token in tokens if token in haystack)
        if score <= 0:
            continue
        if PROJECT_DOCS_DIR.name in path.parts:
            doc_candidates.append((-score, path))
        else:
            generated_candidates.append((-score, path))

    # Real project docs are usually the stronger source of truth; only fall back to
    # older generated feature drafts when no matching business docs exist.
    preferred = doc_candidates or generated_candidates
    return [path for _, path in sorted(preferred)[:limit]]


def find_related_endpoints(root: Path, feature_name: str, limit: int = 12) -> list[str]:
    """Collect endpoint hints from the generated API spec that match the feature tokens."""

    api_spec = root / AI_DIR / "api_spec.md"
    if not api_spec.exists():
        return []

    tokens = set(feature_tokens(feature_name))
    endpoints: list[str] = []
    for raw_line in read_text_safe(api_spec).splitlines():
        line = raw_line.strip()
        if not line.startswith("- "):
            continue
        endpoint = line[2:].strip()
        lowered = endpoint.lower()
        if any(token in lowered for token in tokens):
            endpoints.append(endpoint)
    return list(dict.fromkeys(endpoints))[:limit]


def find_related_architecture_paths(root: Path, feature_name: str, limit: int = 8) -> list[str]:
    """Collect architecture module paths that may be touched by the feature."""

    architecture = root / AI_DIR / "architecture.md"
    if not architecture.exists():
        return []

    tokens = set(feature_tokens(feature_name))
    module_paths: list[str] = []
    in_module_section = False
    for raw_line in read_text_safe(architecture).splitlines():
        line = raw_line.strip()
        if line.startswith("## "):
            in_module_section = line.lower() in {"## detected module paths", "## 识别到的模块路径"}
            continue
        if not in_module_section or not line.startswith("- "):
            continue
        path_value = line[2:].strip()
        lowered = path_value.lower()
        if any(token in lowered for token in tokens):
            module_paths.append(path_value)
    return module_paths[:limit]


def iter_prompt_related_paths(root: Path, feature_name: str) -> list[Path]:
    """Return project-local files that should be attached to a feature-oriented prompt bundle."""

    related: list[Path] = []
    seen: set[Path] = set()
    for path in find_related_docs(root, feature_name):
        if path not in seen:
            related.append(path)
            seen.add(path)
    feature_path = root / FEATURES_DIR / f"{slugify(feature_name)}.md"
    if feature_path.exists() and feature_path not in seen:
        related.append(feature_path)
    return related


def _iter_candidate_docs(root: Path) -> list[Path]:
    """Limit matching to requirement-like markdown files to avoid noisy source matches."""

    candidates: list[Path] = []
    for base in (root / PROJECT_DOCS_DIR, root / FEATURES_DIR):
        if not base.exists():
            continue
        candidates.extend(path for path in base.rglob("*.md") if path.is_file())
    return candidates
