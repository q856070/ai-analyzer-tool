from __future__ import annotations

from pathlib import Path

from ai_project.models import ArchitectureInfo


LAYER_ALIASES = {
    "controller": "控制器",
    "controllers": "控制器",
    "service": "服务",
    "services": "服务",
    "repository": "仓储",
    "repositories": "仓储",
    "entity": "实体",
    "entities": "实体",
    "dto": "DTO",
    "dtos": "DTO",
    "model": "模型",
    "models": "模型",
    "domain": "领域",
    "application": "应用",
    "infrastructure": "基础设施",
    "filter": "过滤器",
    "filters": "过滤器",
}

LAYER_RESPONSIBILITIES = {
    "控制器": "负责 API 接口和请求处理",
    "服务": "负责业务逻辑和应用流程",
    "仓储": "负责持久化与数据访问",
    "实体": "负责领域或数据库实体定义",
    "DTO": "负责数据传输对象定义",
    "模型": "负责应用模型或领域模型",
    "领域": "负责核心领域逻辑",
    "应用": "负责应用层编排",
    "基础设施": "负责外部系统和基础设施适配",
    "过滤器": "负责 HTTP 过滤器和请求管线辅助逻辑",
}

PROJECT_ROLE_HINTS = {
    "authorize": ("API", "Web/API 宿主和控制器层"),
    "webapi": ("API", "Web API 入口层"),
    "entry": ("入口", "应用启动与组合根"),
    "repository": ("仓储项目", "负责持久化、服务和数据访问"),
    "model": ("模型项目", "负责实体、枚举、DTO 契约及贴近 Schema 的类型"),
    "common": ("公共项目", "负责共享契约、工具类和横切代码"),
    "filters": ("过滤器项目", "负责 HTTP 过滤器和请求管线辅助逻辑"),
}


def detect_architecture(root: Path) -> ArchitectureInfo:
    """根据目录结构和项目命名推断整体架构。"""

    found_dirs: dict[str, str] = {}
    project_layers: list[str] = []
    project_responsibilities: list[str] = []
    project_module_paths: list[str] = []

    for path in root.rglob("*"):
        if path.is_dir():
            canonical = LAYER_ALIASES.get(path.name.lower())
            if canonical and canonical not in found_dirs:
                found_dirs[canonical] = str(path.relative_to(root))

    layers: list[str] = []
    responsibilities: list[str] = []
    for layer_name, description in LAYER_RESPONSIBILITIES.items():
        if layer_name in found_dirs:
            layers.append(layer_name)
            responsibilities.append(f"{layer_name}: {description}")

    for project_file in sorted(root.rglob("*.csproj")):
        inferred_role = _infer_project_role(project_file)
        if inferred_role is None:
            continue
        layer_name, description = inferred_role
        if layer_name not in project_layers:
            project_layers.append(layer_name)
        project_responsibilities.append(f"{project_file.stem}: {description}")
        project_module_paths.append(str(project_file.relative_to(root)))

    if {"控制器", "服务", "仓储"} <= set(found_dirs):
        architecture_name = "分层架构"
    elif {"API", "仓储项目", "模型项目"} <= set(project_layers):
        architecture_name = "多项目分层架构"
    elif {"领域", "应用", "基础设施"} <= set(found_dirs):
        architecture_name = "整洁架构"
    elif "控制器" in found_dirs or "模型" in found_dirs:
        architecture_name = "MVC / 服务化结构"
    else:
        architecture_name = "按源码目录组织"

    merged_layers = layers[:]
    for layer in project_layers:
        if layer not in merged_layers:
            merged_layers.append(layer)

    merged_paths = sorted(found_dirs.values())
    merged_paths.extend(project_module_paths)

    return ArchitectureInfo(
        architecture_name=architecture_name,
        layers=merged_layers or ["未知"],
        module_paths=merged_paths,
        responsibilities=(responsibilities + project_responsibilities) or ["暂未识别出明确的架构标记，建议补充分析。"],
    )


def _infer_project_role(project_file: Path) -> tuple[str, str] | None:
    """根据项目命名和宿主文件推断项目职责。"""

    project_name = project_file.stem.lower()
    for hint, role in PROJECT_ROLE_HINTS.items():
        if project_name.endswith(f".{hint}") or project_name == hint:
            return role

    project_dir = project_file.parent
    if (project_dir / "Controllers").exists() or (project_dir / "Program.cs").exists() or (project_dir / "Startup.cs").exists():
        return ("API", "负责 Web/API 入口层")

    return None
