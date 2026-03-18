from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
import subprocess

from ai_project.cli import main
from ai_project.generator.documents import copy_examples
from ai_project.models import ApiInfo, ArchitectureInfo, DatabaseInfo, ExampleFile, ProjectAnalysis, RulesInfo, StackInfo


class CliTests(unittest.TestCase):
    def test_init_feature_prompt(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            (root / "docs").mkdir()
            (root / "docs" / "kanban-requirements.md").write_text("# Kanban Requirements\n\nBoard filters and metrics.\n", encoding="utf-8")
            (root / ".ai").mkdir()
            (root / ".ai" / "agents").mkdir()
            (root / ".ai" / "agents" / "legacy.txt").write_text("legacy\n", encoding="utf-8")
            (root / ".ai" / "api_spec.md").write_text("# API Spec\n\n## Endpoint Hints\n\n- POST /api/Kanban/GetProductionBoard\n", encoding="utf-8")
            (root / ".ai" / "architecture.md").write_text(
                "# Architecture\n\n## Detected Module Paths\n\n- src\\Kanban\\Dashboard\n- src\\Shared\\Filters\n",
                encoding="utf-8",
            )

            self.assertEqual(main(["--path", str(root), "init"]), 0)
            self.assertTrue((root / ".ai" / "project.md").exists())
            self.assertTrue((root / "ai-project.config").exists())
            self.assertTrue((root / "AGENTS.md").exists())
            self.assertTrue((root / "CLAUDE.md").exists())
            self.assertTrue((root / ".claude" / "CLAUDE.md").exists())
            self.assertTrue((root / ".ai" / "AGENTS.md").exists())
            self.assertFalse((root / ".ai" / "agents").exists())
            self.assertTrue((root / ".ai" / "docs" / "CHANGELOG.md").exists())
            self.assertTrue((root / ".ai" / "memory" / "lessons.md").exists())
            self.assertFalse((root / ".ai" / "database.md").exists())
            self.assertFalse((root / ".ai" / "memory" / "decisions.md").exists())
            self.assertFalse((root / ".ai" / "memory" / "conventions.md").exists())
            self.assertFalse((root / ".ai" / "memory" / "architecture_history.md").exists())
            self.assertFalse((root / ".ai" / "skills").exists())
            self.assertFalse((root / ".ai" / "prompts" / "implement_feature.md").exists())
            self.assertFalse((root / ".ai" / "prompts" / "fix_bug.md").exists())
            self.assertFalse((root / ".ai" / "prompts" / "refactor.md").exists())
            config_text = (root / "ai-project.config").read_text(encoding="utf-8")
            root_agents_text = (root / "AGENTS.md").read_text(encoding="utf-8")
            root_claude_text = (root / "CLAUDE.md").read_text(encoding="utf-8")
            nested_claude_text = (root / ".claude" / "CLAUDE.md").read_text(encoding="utf-8")
            agents_text = (root / ".ai" / "AGENTS.md").read_text(encoding="utf-8")
            project_text = (root / ".ai" / "project.md").read_text(encoding="utf-8")
            self.assertIn("default_interaction_language = zh-CN", config_text)
            self.assertIn("documentation_format = chinese", config_text)
            self.assertIn("documentation_languages = zh-CN", config_text)
            self.assertIn("agents_path = .ai/AGENTS.md", config_text)
            self.assertIn("memory_dir = .ai/memory", config_text)
            self.assertIn(".ai/project.md", root_agents_text)
            self.assertIn(".ai/architecture.md", root_agents_text)
            self.assertIn(".ai/coding_rules.md", root_agents_text)
            self.assertIn("默认使用中文交流", root_agents_text)
            self.assertIn("先阅读 `AGENTS.md`", root_claude_text)
            self.assertIn("先阅读 `AGENTS.md`", nested_claude_text)
            self.assertIn("默认使用中文进行交流", agents_text)
            self.assertNotIn("Use Chinese by default for interaction", agents_text)
            self.assertIn("# 项目概览", project_text)
            self.assertNotIn("# Project Overview", project_text)

            self.assertEqual(main(["--path", str(root), "feature", "kanban"]), 0)
            self.assertTrue((root / ".ai" / "prompts" / "features" / "kanban.md").exists())
            feature_text = (root / ".ai" / "prompts" / "features" / "kanban.md").read_text(encoding="utf-8")
            self.assertIn("# 功能: kanban", feature_text)
            self.assertNotIn("# Feature: kanban", feature_text)
            self.assertIn("docs\\kanban-requirements.md", feature_text)
            self.assertIn("POST /api/Kanban/GetProductionBoard", feature_text)

            self.assertEqual(main(["--path", str(root), "prompt", "--feature", "kanban"]), 0)
            bundle = root / ".ai" / "ai-project.prompt.md"
            self.assertTrue(bundle.exists())
            bundle_text = bundle.read_text(encoding="utf-8")
            self.assertIn("kanban", bundle_text)
            self.assertIn("默认使用中文进行交流", bundle_text)
            self.assertIn("# 功能: kanban", bundle_text)
            self.assertIn("## docs\\kanban-requirements.md", bundle_text)
            changelog_text = (root / ".ai" / "docs" / "CHANGELOG.md").read_text(encoding="utf-8")
            self.assertIn("命令: `feature`", changelog_text)
            self.assertIn("命令: `prompt`", changelog_text)

    def test_analyze_dotnet_project(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            (root / "Controllers").mkdir()
            (root / "Services").mkdir()
            (root / "Repositories").mkdir()
            (root / "Entities").mkdir()
            (root / "Sample.csproj").write_text(
                "<Project><PropertyGroup><TargetFramework>net8.0</TargetFramework></PropertyGroup>"
                "<ItemGroup><PackageReference Include=\"SqlSugarCore\" Version=\"1.0.0\" />"
                "<PackageReference Include=\"StackExchange.Redis\" Version=\"1.0.0\" /></ItemGroup></Project>",
                encoding="utf-8",
            )
            (root / "Entities" / "UserEntity.cs").write_text(
                "[SugarTable(\"users\")]\npublic class UserEntity { public long Id { get; set; } public string Name { get; set; } }",
                encoding="utf-8",
            )
            (root / "Services" / "UserService.cs").write_text(
                "public class UserService { public async Task<Result<UserEntity>> GetAsync() { return null; } }",
                encoding="utf-8",
            )
            (root / "Controllers" / "UserController.cs").write_text(
                "[Route(\"users\")]\npublic class UserController { [HttpGet(\"by-phone\")] public object GetByPhone() { return null; } }",
                encoding="utf-8",
            )

            self.assertEqual(main(["--path", str(root), "analyze"]), 0)
            project_md = (root / ".ai" / "project.md").read_text(encoding="utf-8")
            architecture_md = (root / ".ai" / "architecture.md").read_text(encoding="utf-8")
            self.assertIn("SqlSugar", project_md)
            self.assertIn("# 项目概览", project_md)
            self.assertNotIn("# Project Overview", project_md)
            self.assertTrue((root / "ai-project.config").exists())
            self.assertIn("命令: `analyze`", (root / ".ai" / "docs" / "CHANGELOG.md").read_text(encoding="utf-8"))
            self.assertIn("# 架构", architecture_md)
            self.assertNotIn("# Architecture", architecture_md)
            self.assertIn("分层架构", architecture_md)
            self.assertIn("users", (root / ".ai" / "database.md").read_text(encoding="utf-8"))
            self.assertIn("GET /users/by-phone", (root / ".ai" / "api_spec.md").read_text(encoding="utf-8"))
            agents_md = (root / ".ai" / "AGENTS.md").read_text(encoding="utf-8")
            self.assertIn("语言: C#", agents_md)
            self.assertIn("默认使用中文进行交流", agents_md)
            examples_index = (root / ".ai" / "examples" / "README.md").read_text(encoding="utf-8")
            self.assertIn("Controllers__UserController.cs", examples_index)
            self.assertIn("代表性的接口层实现", examples_index)

    def test_detects_multi_project_layered_architecture(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            (root / "src" / "Demo.Authorize" / "Controllers").mkdir(parents=True)
            (root / "src" / "Demo.Repository" / "Service").mkdir(parents=True)
            (root / "src" / "Demo.Model" / "Entity").mkdir(parents=True)
            (root / "src" / "Demo.Common").mkdir(parents=True)
            (root / "src" / "Demo.Authorize" / "Demo.Authorize.csproj").write_text("<Project />", encoding="utf-8")
            (root / "src" / "Demo.Repository" / "Demo.Repository.csproj").write_text("<Project />", encoding="utf-8")
            (root / "src" / "Demo.Model" / "Demo.Model.csproj").write_text("<Project />", encoding="utf-8")
            (root / "src" / "Demo.Common" / "Demo.Common.csproj").write_text("<Project />", encoding="utf-8")

            self.assertEqual(main(["--path", str(root), "analyze"]), 0)
            architecture = (root / ".ai" / "architecture.md").read_text(encoding="utf-8")
            self.assertIn("多项目分层架构", architecture)
            self.assertIn("Demo.Repository: 负责持久化、服务和数据访问", architecture)
            self.assertIn("Demo.Model: 负责实体、枚举、DTO 契约及贴近 Schema 的类型", architecture)
            self.assertIn("服务", architecture)
            self.assertIn("实体", architecture)

    def test_detects_multi_project_layered_architecture_with_host_project(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            (root / "DemoServer" / "Controllers").mkdir(parents=True)
            (root / "Demo.Repository" / "Service").mkdir(parents=True)
            (root / "Demo.Model" / "Entity").mkdir(parents=True)
            (root / "Demo.Common").mkdir(parents=True)
            (root / "DemoServer" / "DemoServer.csproj").write_text("<Project />", encoding="utf-8")
            (root / "Demo.Repository" / "Demo.Repository.csproj").write_text("<Project />", encoding="utf-8")
            (root / "Demo.Model" / "Demo.Model.csproj").write_text("<Project />", encoding="utf-8")
            (root / "Demo.Common" / "Demo.Common.csproj").write_text("<Project />", encoding="utf-8")
            (root / "DemoServer" / "Program.cs").write_text("var app = builder.Build();\n", encoding="utf-8")

            self.assertEqual(main(["--path", str(root), "analyze"]), 0)

            architecture = (root / ".ai" / "architecture.md").read_text(encoding="utf-8")
            self.assertIn("多项目分层架构", architecture)
            self.assertIn("DemoServer: 负责 Web/API 入口层", architecture)
            self.assertIn("DemoServer\\DemoServer.csproj", architecture)

    def test_extracts_dotnet_routes_from_inline_attributes(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            (root / "Controllers").mkdir()
            (root / "Inline.csproj").write_text("<Project />", encoding="utf-8")
            (root / "Controllers" / "InlineController.cs").write_text(
                '[Route("api/[controller]")] public class InlineController : ControllerBase { '
                '[HttpGet][Route("health")] public IActionResult Health() { return Ok(); } '
                '[HttpPost("save")] public IActionResult Save() { return Ok(); } }',
                encoding="utf-8",
            )

            self.assertEqual(main(["--path", str(root), "analyze"]), 0)
            api_spec = (root / ".ai" / "api_spec.md").read_text(encoding="utf-8")
            self.assertIn("GET /api/Inline/health", api_spec)
            self.assertIn("POST /api/Inline/save", api_spec)

    def test_examples_prefer_source_and_keep_unique_names(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            (root / "src" / "pkg").mkdir(parents=True)
            (root / "src" / "pkg" / "__init__.py").write_text("x = 1\n", encoding="utf-8")
            (root / "src" / "pkg" / "__main__.py").write_text("print('ok')\n", encoding="utf-8")
            (root / "README.md").write_text("# docs\n", encoding="utf-8")
            (root / "pyproject.toml").write_text("[project]\nname='demo'\n", encoding="utf-8")

            self.assertEqual(main(["--path", str(root), "analyze"]), 0)
            example_names = {path.name for path in (root / ".ai" / "examples").iterdir()}
            self.assertIn("src__pkg____init__.py", example_names)
            self.assertIn("src__pkg____main__.py", example_names)
            self.assertIn("README.md", example_names)
            self.assertNotIn("README__md", example_names)

    def test_analyze_python_cli_project_detects_unittest(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            (root / "src" / "demo").mkdir(parents=True)
            (root / "tests").mkdir()
            (root / "pyproject.toml").write_text("[project]\nname='demo'\n", encoding="utf-8")
            (root / "src" / "demo" / "__main__.py").write_text("print('demo')\n", encoding="utf-8")

            self.assertEqual(main(["--path", str(root), "analyze"]), 0)
            project_md = (root / ".ai" / "project.md").read_text(encoding="utf-8")
            self.assertIn("框架: Python 命令行", project_md)
            self.assertIn("测试命令: `python -m unittest discover -s tests`", project_md)
            self.assertIn("运行命令: `python -m demo`", project_md)
            self.assertFalse((root / ".ai" / "database.md").exists())

    def test_learn_updates_lessons_and_history_without_git(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)

            self.assertEqual(main(["--path", str(root), "learn"]), 0)
            self.assertIn("无法采集 Git 变更", (root / ".ai" / "memory" / "lessons.md").read_text(encoding="utf-8"))
            self.assertFalse((root / ".ai" / "memory" / "architecture_history.md").exists())
            self.assertIn("命令: `learn`", (root / ".ai" / "docs" / "CHANGELOG.md").read_text(encoding="utf-8"))

    def test_learn_captures_untracked_files_in_git_repo(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            try:
                subprocess.run(["git", "init"], cwd=root, check=True, capture_output=True, text=True, timeout=15)
            except (FileNotFoundError, subprocess.TimeoutExpired, subprocess.CalledProcessError):
                self.skipTest("git unavailable for repository test")

            (root / "src").mkdir()
            (root / "src" / "new_module.py").write_text("print('x')\n", encoding="utf-8")

            self.assertEqual(main(["--path", str(root), "learn"]), 0)
            lessons = (root / ".ai" / "memory" / "lessons.md").read_text(encoding="utf-8")
            self.assertIn("new_module.py", lessons)

    def test_learn_refreshes_analysis_outputs(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            try:
                subprocess.run(["git", "init"], cwd=root, check=True, capture_output=True, text=True, timeout=15)
            except (FileNotFoundError, subprocess.TimeoutExpired, subprocess.CalledProcessError):
                self.skipTest("git unavailable for repository test")

            (root / "src" / "demo").mkdir(parents=True)
            (root / "tests").mkdir()
            (root / "pyproject.toml").write_text("[project]\nname='demo'\n", encoding="utf-8")
            (root / "src" / "demo" / "__main__.py").write_text("print('demo')\n", encoding="utf-8")

            self.assertEqual(main(["--path", str(root), "learn"]), 0)

            project_md = (root / ".ai" / "project.md").read_text(encoding="utf-8")
            agents_md = (root / ".ai" / "AGENTS.md").read_text(encoding="utf-8")
            changelog = (root / ".ai" / "docs" / "CHANGELOG.md").read_text(encoding="utf-8")

            self.assertIn("框架: Python 命令行", project_md)
            self.assertIn("运行命令: `python -m demo`", project_md)
            self.assertIn("语言: Python", agents_md)
            self.assertIn("刷新输出数量", changelog)

    def test_analyze_fastapi_project_generates_api_spec(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            (root / "src").mkdir()
            (root / "tests").mkdir()
            (root / "pyproject.toml").write_text("[project]\nname='demo'\n", encoding="utf-8")
            (root / "src" / "app.py").write_text(
                "from fastapi import FastAPI\napp = FastAPI()\n@app.get('/health')\ndef health():\n    return {'ok': True}\n",
                encoding="utf-8",
            )
            (root / "tests" / "test_api.py").write_text(
                "from fastapi import FastAPI\napp = FastAPI()\n@app.get('/should-not-count')\ndef health():\n    return {'ok': True}\n",
                encoding="utf-8",
            )

            self.assertEqual(main(["--path", str(root), "analyze"]), 0)
            api_spec = (root / ".ai" / "api_spec.md").read_text(encoding="utf-8")
            self.assertIn("GET /health", api_spec)
            self.assertNotIn("GET /should-not-count", api_spec)

    def test_examples_index_includes_source_and_rationale(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            (root / "src").mkdir()
            (root / "src" / "main.py").write_text("print('hello')\n", encoding="utf-8")
            (root / "pyproject.toml").write_text("[project]\nname='demo'\n", encoding="utf-8")

            self.assertEqual(main(["--path", str(root), "analyze"]), 0)
            index = (root / ".ai" / "examples" / "README.md").read_text(encoding="utf-8")
            self.assertIn("src__main.py", index)
            self.assertIn("来源:", index)
            self.assertIn("说明:", index)

    def test_decision_creates_memory_file_on_demand(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)

            self.assertEqual(main(["--path", str(root), "init"]), 0)
            self.assertFalse((root / ".ai" / "memory" / "decisions.md").exists())

            self.assertEqual(main(["--path", str(root), "decision", "api-style", "--reason", "keep consistency"]), 0)

            decision_text = (root / ".ai" / "memory" / "decisions.md").read_text(encoding="utf-8")
            self.assertIn("api-style", decision_text)
            self.assertIn("keep consistency", decision_text)

    def test_copy_examples_does_not_unlink_existing_readme(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            examples_root = root / ".ai" / "examples"
            examples_root.mkdir(parents=True)
            readme = examples_root / "README.md"
            stale = examples_root / "stale.py"
            source = root / "src" / "main.py"
            source.parent.mkdir(parents=True)
            source.write_text("print('hello')\n", encoding="utf-8")
            readme.write_text("old index\n", encoding="utf-8")
            stale.write_text("stale\n", encoding="utf-8")

            analysis = ProjectAnalysis(
                root=root,
                stack=StackInfo(),
                architecture=ArchitectureInfo(),
                rules=RulesInfo(),
                database=DatabaseInfo(),
                api=ApiInfo(),
                examples=[ExampleFile(source=source, destination_name="src__main.py", rationale="Representative source file")],
            )

            original_unlink = Path.unlink

            def guarded_unlink(path: Path, *args: object, **kwargs: object) -> None:
                if path.name == "README.md":
                    raise PermissionError("README.md is in use")
                original_unlink(path, *args, **kwargs)

            try:
                Path.unlink = guarded_unlink  # type: ignore[method-assign]
                outputs = copy_examples(analysis)
            finally:
                Path.unlink = original_unlink  # type: ignore[method-assign]

            self.assertFalse(stale.exists())
            self.assertTrue(readme.exists())
            self.assertTrue((examples_root / "src__main.py").exists())
            self.assertIn(readme, outputs)

    def test_copy_examples_ignores_permission_error_when_removing_stale_file(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            examples_root = root / ".ai" / "examples"
            examples_root.mkdir(parents=True)
            stale = examples_root / "stale.py"
            source = root / "src" / "main.py"
            source.parent.mkdir(parents=True)
            source.write_text("print('hello')\n", encoding="utf-8")
            stale.write_text("stale\n", encoding="utf-8")

            analysis = ProjectAnalysis(
                root=root,
                stack=StackInfo(),
                architecture=ArchitectureInfo(),
                rules=RulesInfo(),
                database=DatabaseInfo(),
                api=ApiInfo(),
                examples=[ExampleFile(source=source, destination_name="src__main.py", rationale="Representative source file")],
            )

            original_unlink = Path.unlink

            def guarded_unlink(path: Path, *args: object, **kwargs: object) -> None:
                if path.name == "stale.py":
                    raise PermissionError("stale example is in use")
                original_unlink(path, *args, **kwargs)

            try:
                Path.unlink = guarded_unlink  # type: ignore[method-assign]
                outputs = copy_examples(analysis)
            finally:
                Path.unlink = original_unlink  # type: ignore[method-assign]

            self.assertTrue(stale.exists())
            self.assertTrue((examples_root / "src__main.py").exists())
            self.assertIn(examples_root / "README.md", outputs)


if __name__ == "__main__":
    unittest.main()
