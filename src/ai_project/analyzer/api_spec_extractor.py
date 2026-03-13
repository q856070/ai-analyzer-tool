from __future__ import annotations

import re
from pathlib import Path

from ai_project.models import ApiInfo
from ai_project.utils import read_text_safe


HTTP_ATTR_RE = re.compile(r"\[(HttpGet|HttpPost|HttpPut|HttpDelete|HttpPatch)(?:\(\"([^\"]*)\"\))?\]")
ROUTE_ATTR_RE = re.compile(r"\[Route\(\"([^\"]+)\"\)\]")
FASTAPI_RE = re.compile(r"@\w+\.(get|post|put|delete|patch)\((['\"])(/[^'\"]*)\2")
EXPRESS_RE = re.compile(r"\b(?:app|router)\.(get|post|put|delete|patch)\((['\"])(/[^'\"]*)\2")
CLASS_RE = re.compile(r"\bclass\s+(\w+Controller)\b")
METHOD_RE = re.compile(r"\b(public|internal|protected)\b.*\(")
CSHARP_NORMALIZE_REPLACEMENTS = (
    (re.compile(r"\]\s*(?=\[|\b(?:public|internal|protected)\b|\bclass\b)"), "]\n"),
    (re.compile(r"\{\s*(?=\[|\b(?:public|internal|protected)\b)"), "{\n"),
    (re.compile(r"\}\s*(?=\[|\b(?:public|internal|protected)\b)"), "}\n"),
)


def extract_api_info(root: Path) -> ApiInfo:
    """从 .NET、FastAPI、Express 等常见风格中提取接口路径。"""

    endpoints: list[str] = []
    evidence: list[str] = []

    for path in root.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in {".cs", ".py", ".ts", ".tsx", ".js", ".jsx"}:
            continue
        parts = {part.lower() for part in path.relative_to(root).parts}
        if "tests" in parts or ".ai" in parts:
            # 排除测试和生成目录，避免把样例或夹具误识别为真实接口。
            continue
        text = read_text_safe(path)
        if not text:
            continue

        if path.suffix.lower() == ".cs":
            endpoints.extend(_extract_dotnet_endpoints(text, path, root, evidence))
        else:
            endpoints.extend(_extract_script_endpoints(text, path, root, evidence))

    unique = sorted(dict.fromkeys(endpoints))
    if not unique:
        evidence.append("No HTTP endpoint patterns detected from supported frameworks.")
    return ApiInfo(endpoints=unique, evidence=evidence)


def _extract_dotnet_endpoints(text: str, path: Path, root: Path, evidence: list[str]) -> list[str]:
    """从 C# 控制器属性中解析接口定义。"""

    text = _normalize_csharp_layout(text)
    controller_name = _controller_token(text, path)
    lines = text.splitlines()
    pending_attrs: list[str] = []
    class_route = ""
    found: list[str] = []

    for raw_line in lines:
        line = raw_line.strip()
        if not line:
            continue
        if line.startswith("[") and line.endswith("]"):
            # Attribute 先暂存，等遇到 class / method 再统一解析。
            pending_attrs.append(line)
            continue

        if "class " in line and "Controller" in line:
            class_route = _route_from_attrs(pending_attrs, controller_name)
            pending_attrs = []
            continue

        if METHOD_RE.search(line):
            endpoints = _endpoints_from_attrs(pending_attrs, class_route, controller_name)
            for endpoint in endpoints:
                found.append(endpoint)
                if len(evidence) < 12:
                    evidence.append(f"{path.relative_to(root)} -> {endpoint}")
            pending_attrs = []
            continue

        pending_attrs = []

    return found


def _extract_script_endpoints(text: str, path: Path, root: Path, evidence: list[str]) -> list[str]:
    """从脚本语言框架装饰器或路由调用中提取接口。"""

    found: list[str] = []
    for regex in (FASTAPI_RE, EXPRESS_RE):
        for match in regex.finditer(text):
            method = match.group(1).upper()
            route = match.group(3)
            endpoint = f"{method} {route}"
            found.append(endpoint)
            if len(evidence) < 12:
                evidence.append(f"{path.relative_to(root)} -> {endpoint}")
    return found


def _normalize_csharp_layout(text: str) -> str:
    """把内联属性/方法格式整理成更易逐行解析的布局。"""

    normalized = text
    for pattern, replacement in CSHARP_NORMALIZE_REPLACEMENTS:
        normalized = pattern.sub(replacement, normalized)
    return normalized


def _normalize_route(base_route: str, route: str) -> str:
    """合并类级路由和方法级路由，并规范斜杠。"""

    base_route = base_route.strip()
    route = route.strip()
    parts = [part.strip("/") for part in [base_route, route] if part and part.strip("/")]
    if not parts:
        return "/"
    return "/" + "/".join(parts)


def _controller_token(text: str, path: Path) -> str:
    """解析控制器名，供 `[controller]` 替换使用。"""

    match = CLASS_RE.search(text)
    if match:
        return match.group(1).removesuffix("Controller")
    return path.stem.removesuffix("Controller")


def _route_from_attrs(attrs: list[str], controller_name: str) -> str:
    """从 attribute 列表中提取类级路由。"""

    for attr in attrs:
        route_match = ROUTE_ATTR_RE.search(attr)
        if route_match:
            return _replace_controller_token(route_match.group(1), controller_name)
    return controller_name


def _endpoints_from_attrs(attrs: list[str], class_route: str, controller_name: str) -> list[str]:
    """从方法 attribute 列表中组装最终接口路径。"""

    methods: list[tuple[str, str]] = []
    method_route = ""
    for attr in attrs:
        http_match = HTTP_ATTR_RE.search(attr)
        if http_match:
            methods.append((http_match.group(1).replace("Http", "").upper(), http_match.group(2) or ""))
            continue
        route_match = ROUTE_ATTR_RE.search(attr)
        if route_match:
            method_route = _replace_controller_token(route_match.group(1), controller_name)

    endpoints: list[str] = []
    for method, inline_route in methods:
        route = inline_route or method_route
        endpoints.append(f"{method} {_normalize_route(class_route, route)}")
    return endpoints


def _replace_controller_token(route: str, controller_name: str) -> str:
    """替换 ASP.NET Core 路由模板中的 `[controller]` 标记。"""

    return route.replace("[controller]", controller_name)
