from __future__ import annotations

from pathlib import Path

from ai_project.models import ArchitectureInfo


LAYER_ALIASES = {
    "controller": "Controllers",
    "controllers": "Controllers",
    "service": "Services",
    "services": "Services",
    "repository": "Repositories",
    "repositories": "Repositories",
    "entity": "Entities",
    "entities": "Entities",
    "dto": "DTOs",
    "dtos": "DTOs",
    "model": "Models",
    "models": "Models",
    "domain": "Domain",
    "application": "Application",
    "infrastructure": "Infrastructure",
    "filter": "Filters",
    "filters": "Filters",
}

LAYER_RESPONSIBILITIES = {
    "Controllers": "API endpoints and request handling",
    "Services": "Business logic and application workflows",
    "Repositories": "Persistence and database access",
    "Entities": "Domain or database entities",
    "DTOs": "Data transfer contracts",
    "Models": "Application or domain models",
    "Domain": "Core domain logic",
    "Application": "Application orchestration",
    "Infrastructure": "External systems and infrastructure adapters",
    "Filters": "HTTP filters and request pipeline helpers",
}

PROJECT_ROLE_HINTS = {
    "authorize": ("API", "Web/API host and controller layer"),
    "webapi": ("API", "Web API entry layer"),
    "entry": ("Entry", "Application startup and composition root"),
    "repository": ("Repository", "Persistence, services, and data access"),
    "model": ("Model", "Entities, enums, DTO contracts, and schema-facing types"),
    "common": ("Common", "Shared contracts, helpers, and cross-cutting code"),
    "filters": ("Filters", "HTTP filters and request pipeline helpers"),
}


def detect_architecture(root: Path) -> ArchitectureInfo:
    """根据目录结构和项目命名推断整体架构。"""

    found_dirs: dict[str, str] = {}
    project_layers: list[str] = []
    project_responsibilities: list[str] = []

    for path in root.rglob("*"):
        if path.is_dir():
            name = path.name.lower()
            canonical = LAYER_ALIASES.get(name)
            # 同义目录名统一折叠到标准层名称，便于后续规则和文档输出。
            if canonical and canonical not in found_dirs:
                found_dirs[canonical] = str(path.relative_to(root))

    layers = []
    responsibilities = []
    for layer_name, description in LAYER_RESPONSIBILITIES.items():
        if layer_name in found_dirs:
            layers.append(layer_name)
            responsibilities.append(f"{layer_name}: {description}")

    for project_file in sorted(root.rglob("*.csproj")):
        project_name = project_file.stem.lower()
        for hint, (layer_name, description) in PROJECT_ROLE_HINTS.items():
            if project_name.endswith(f".{hint}") or project_name == hint:
                if layer_name not in project_layers:
                    project_layers.append(layer_name)
                project_responsibilities.append(f"{project_file.stem}: {description}")
                break

    if {"Controllers", "Services", "Repositories"} <= set(found_dirs):
        architecture_name = "Layered Architecture"
    elif {"api", "repository", "model"} <= {layer.lower() for layer in project_layers}:
        architecture_name = "Multi-project Layered Architecture"
    elif {"Domain", "Application", "Infrastructure"} <= set(found_dirs):
        architecture_name = "Clean Architecture"
    elif "Controllers" in found_dirs or "Models" in found_dirs:
        architecture_name = "MVC / Service-oriented"
    else:
        architecture_name = "Source-oriented structure"

    merged_layers = layers[:]
    for layer in project_layers:
        if layer not in merged_layers:
            merged_layers.append(layer)
    merged_paths = sorted(found_dirs.values())
    merged_paths.extend(
        str(project_file.relative_to(root))
        for project_file in sorted(root.rglob("*.csproj"))
        if any(project_file.stem.lower().endswith(f".{hint}") or project_file.stem.lower() == hint for hint in PROJECT_ROLE_HINTS)
    )

    return ArchitectureInfo(
        architecture_name=architecture_name,
        layers=merged_layers or ["Unknown"],
        module_paths=merged_paths,
        responsibilities=(responsibilities + project_responsibilities) or ["Insufficient structure markers found; keep iterating after more analysis."],
    )
