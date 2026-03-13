from __future__ import annotations

import re
from pathlib import Path

from ai_project.models import StackInfo
from ai_project.utils import load_json, read_text_safe


def detect_stack(root: Path) -> StackInfo:
    """根据常见项目标记推断技术栈和基础命令。"""

    if list(root.glob("*.csproj")) or list(root.rglob("*.csproj")):
        return _detect_dotnet(root)
    if (root / "package.json").exists():
        return _detect_node(root)
    if (root / "pyproject.toml").exists() or (root / "requirements.txt").exists():
        return _detect_python(root)
    if (root / "go.mod").exists():
        return _detect_go(root)
    if (root / "pom.xml").exists():
        return _detect_java(root)
    return StackInfo(evidence=["No known stack marker found"])


def _detect_dotnet(root: Path) -> StackInfo:
    """推断 .NET 项目的框架、ORM、数据库和命令。"""

    project_file = next(iter(root.glob("*.csproj")), None) or next(iter(root.rglob("*.csproj")), None)
    content = read_text_safe(project_file) if project_file else ""
    framework_match = re.search(r"<TargetFramework>([^<]+)</TargetFramework>", content)
    framework = framework_match.group(1) if framework_match else ".NET"
    orm = "SqlSugar" if "SqlSugar" in content or _contains(root, "SqlSugar") else "Entity Framework Core" if _contains(root, "EntityFrameworkCore") else "ADO.NET / Unknown"
    database = _first_match(root, ["MySql", "MySQL", "Npgsql", "PostgreSQL", "SqlServer", "Microsoft.Data.SqlClient", "SQLite"], default="Unknown")
    cache = "Redis" if _contains(root, "Redis") else "Unknown"
    return StackInfo(
        language="C#",
        framework=framework,
        package_manager="NuGet",
        orm=orm,
        database=database,
        cache=cache,
        build_command="dotnet build",
        test_command="dotnet test",
        run_command="dotnet run",
        stack_id="dotnet",
        evidence=[str(project_file)] if project_file else ["*.csproj detected"],
    )


def _detect_node(root: Path) -> StackInfo:
    """根据 package.json 推断 Node.js 项目栈信息。"""

    package = load_json(root / "package.json")
    deps = {**package.get("dependencies", {}), **package.get("devDependencies", {})}
    dep_names = " ".join(deps.keys())
    framework = "Next.js" if "next" in deps else "NestJS" if "@nestjs/core" in deps else "Express" if "express" in deps else "React" if "react" in deps else "Node.js"
    orm = "Prisma" if "prisma" in dep_names else "Sequelize" if "sequelize" in dep_names else "TypeORM" if "typeorm" in dep_names else "Unknown"
    database = _dep_database(dep_names)
    cache = "Redis" if "redis" in dep_names or "ioredis" in dep_names else "Unknown"
    scripts = package.get("scripts", {})
    return StackInfo(
        language="TypeScript" if "typescript" in dep_names else "JavaScript",
        framework=framework,
        package_manager="npm",
        orm=orm,
        database=database,
        cache=cache,
        build_command=scripts.get("build", "npm run build"),
        test_command=scripts.get("test", "npm test"),
        run_command=scripts.get("start", "npm start"),
        stack_id="node",
        evidence=["package.json"],
    )


def _detect_python(root: Path) -> StackInfo:
    """根据 Python 依赖和入口文件推断项目类型。"""

    dep_text = read_text_safe(root / "requirements.txt") + "\n" + read_text_safe(root / "pyproject.toml")
    lowered = dep_text.lower()
    framework = (
        "FastAPI"
        if "fastapi" in lowered
        else "Django"
        if "django" in lowered
        else "Flask"
        if "flask" in lowered
        else "Python CLI"
        if _has_python_entrypoint(root)
        else "Python"
    )
    orm = "SQLAlchemy" if "sqlalchemy" in lowered else "Django ORM" if "django" in lowered else "Unknown"
    database = _first_string(lowered, [("postgres", "PostgreSQL"), ("mysql", "MySQL"), ("sqlite", "SQLite")], default="Unknown")
    cache = "Redis" if "redis" in lowered else "Unknown"
    test_command = _python_test_command(root, lowered)
    run_command = _python_run_command(root)
    return StackInfo(
        language="Python",
        framework=framework,
        package_manager="pip",
        orm=orm,
        database=database,
        cache=cache,
        build_command="python -m compileall .",
        test_command=test_command,
        run_command=run_command,
        stack_id="python",
        evidence=["requirements.txt / pyproject.toml"],
    )


def _detect_go(root: Path) -> StackInfo:
    """根据 go.mod 推断 Go 项目栈信息。"""

    mod = read_text_safe(root / "go.mod").lower()
    database = _first_string(mod, [("postgres", "PostgreSQL"), ("mysql", "MySQL"), ("sqlite", "SQLite")], default="Unknown")
    return StackInfo(
        language="Go",
        framework="Go",
        package_manager="go",
        orm="GORM" if "gorm.io" in mod else "Unknown",
        database=database,
        cache="Redis" if "redis" in mod else "Unknown",
        build_command="go build ./...",
        test_command="go test ./...",
        run_command="go run .",
        stack_id="go",
        evidence=["go.mod"],
    )


def _detect_java(root: Path) -> StackInfo:
    """根据 pom.xml 推断 Java 项目栈信息。"""

    pom = read_text_safe(root / "pom.xml").lower()
    framework = "Spring Boot" if "spring-boot" in pom else "Java"
    orm = "JPA / Hibernate" if "hibernate" in pom or "spring-data-jpa" in pom else "Unknown"
    return StackInfo(
        language="Java",
        framework=framework,
        package_manager="Maven",
        orm=orm,
        database=_first_string(pom, [("postgres", "PostgreSQL"), ("mysql", "MySQL"), ("sqlite", "SQLite")], default="Unknown"),
        cache="Redis" if "redis" in pom else "Unknown",
        build_command="mvn package",
        test_command="mvn test",
        run_command="mvn spring-boot:run" if framework == "Spring Boot" else "java -jar <artifact>",
        stack_id="java",
        evidence=["pom.xml"],
    )


def _contains(root: Path, needle: str) -> bool:
    """在常见配置文件中搜索指定关键字。"""

    needle = needle.lower()
    for path in root.rglob("*"):
        if path.is_file() and path.suffix.lower() in {".csproj", ".props", ".targets", ".config", ".json"}:
            if needle in read_text_safe(path).lower():
                return True
    return False


def _first_match(root: Path, choices: list[str], default: str) -> str:
    """返回第一个命中的候选关键字。"""

    for choice in choices:
        if _contains(root, choice):
            return choice
    return default


def _dep_database(text: str) -> str:
    """从依赖名称中推断数据库类型。"""

    lowered = text.lower()
    if "pg" in lowered or "postgres" in lowered:
        return "PostgreSQL"
    if "mysql" in lowered:
        return "MySQL"
    if "sqlite" in lowered:
        return "SQLite"
    if "mssql" in lowered or "sqlserver" in lowered:
        return "SQL Server"
    return "Unknown"


def _first_string(text: str, pairs: list[tuple[str, str]], default: str) -> str:
    """按顺序匹配字符串片段并返回映射后的值。"""

    for token, value in pairs:
        if token in text:
            return value
    return default


def _has_python_entrypoint(root: Path) -> bool:
    """检查项目中是否存在 Python 模块入口文件。"""

    return any(path.name == "__main__.py" for path in root.rglob("__main__.py"))


def _python_test_command(root: Path, dependency_text: str) -> str:
    """推断最合适的 Python 测试命令。"""

    if "pytest" in dependency_text or (root / "pytest.ini").exists():
        return "python -m pytest"
    if (root / "tests").exists():
        return "python -m unittest discover -s tests"
    return "python -m unittest"


def _python_run_command(root: Path) -> str:
    """优先从 `src` 目录推断 Python 模块运行命令。"""

    src_root = root / "src"
    if src_root.exists():
        for path in src_root.rglob("__main__.py"):
            # `src/pkg/__main__.py` 需要还原为 `python -m pkg` 形式。
            package = ".".join(path.relative_to(src_root).with_suffix("").parts[:-1])
            if package:
                return f"python -m {package}"
    for path in root.rglob("__main__.py"):
        if "src" not in path.parts:
            package = ".".join(path.relative_to(root).with_suffix("").parts[:-1])
            if package:
                return f"python -m {package}"
    return "python -m <module>"
