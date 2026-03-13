from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
import subprocess

from ai_project.cli import main


class CliTests(unittest.TestCase):
    def test_init_feature_prompt(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)

            self.assertEqual(main(["--path", str(root), "init"]), 0)
            self.assertTrue((root / ".ai" / "project.md").exists())
            self.assertTrue((root / "ai-project.config").exists())
            self.assertTrue((root / "docs" / "CHANGELOG.md").exists())
            config_text = (root / "ai-project.config").read_text(encoding="utf-8")
            agents_text = (root / "agents" / "AGENTS.md").read_text(encoding="utf-8")
            project_text = (root / ".ai" / "project.md").read_text(encoding="utf-8")
            self.assertIn("default_interaction_language = zh-CN", config_text)
            self.assertIn("documentation_format = bilingual", config_text)
            self.assertIn("documentation_languages = zh-CN,en-US", config_text)
            self.assertIn("documentation_language_order = zh-first", config_text)
            self.assertIn("默认使用中文进行交流", agents_text)
            self.assertIn("Use Chinese by default for interaction", agents_text)
            self.assertLess(agents_text.index("默认使用中文进行交流"), agents_text.index("Use Chinese by default for interaction"))
            self.assertIn("# 项目概览", project_text)
            self.assertIn("# Project Overview", project_text)
            self.assertLess(project_text.index("# 项目概览"), project_text.index("# Project Overview"))

            self.assertEqual(main(["--path", str(root), "feature", "user-login"]), 0)
            self.assertTrue((root / "prompts" / "features" / "user-login.md").exists())
            feature_text = (root / "prompts" / "features" / "user-login.md").read_text(encoding="utf-8")
            self.assertIn("# 功能: user-login", feature_text)
            self.assertIn("# Feature: user-login", feature_text)
            self.assertLess(feature_text.index("# 功能: user-login"), feature_text.index("# Feature: user-login"))

            self.assertEqual(main(["--path", str(root), "prompt", "--feature", "user-login"]), 0)
            bundle = root / "ai-project.prompt.md"
            self.assertTrue(bundle.exists())
            bundle_text = bundle.read_text(encoding="utf-8")
            self.assertIn("user-login", bundle_text)
            self.assertIn("默认使用中文进行交流", bundle_text)
            self.assertIn("# 功能: user-login", bundle_text)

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
            self.assertIn("# Project Overview", project_md)
            self.assertLess(project_md.index("# 项目概览"), project_md.index("# Project Overview"))
            self.assertTrue((root / "ai-project.config").exists())
            self.assertIn("Command: `analyze`", (root / "docs" / "CHANGELOG.md").read_text(encoding="utf-8"))
            self.assertIn("# 架构", architecture_md)
            self.assertIn("# Architecture", architecture_md)
            self.assertIn("Layered Architecture", architecture_md)
            self.assertIn("users", (root / ".ai" / "database.md").read_text(encoding="utf-8"))
            self.assertIn("GET /users/by-phone", (root / ".ai" / "api_spec.md").read_text(encoding="utf-8"))
            agents_md = (root / "agents" / "AGENTS.md").read_text(encoding="utf-8")
            self.assertIn("语言: C#", agents_md)
            self.assertIn("Language: C#", agents_md)
            self.assertIn("默认使用中文进行交流", agents_md)
            self.assertIn("SqlSugar", (root / "skills" / "migration.md").read_text(encoding="utf-8"))
            self.assertIn("controllers, services, repositories", (root / "skills" / "debug.md").read_text(encoding="utf-8"))
            examples_index = (root / ".ai" / "examples" / "README.md").read_text(encoding="utf-8")
            self.assertIn("Controllers__UserController.cs", examples_index)
            self.assertIn("Representative API layer implementation", examples_index)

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
            self.assertIn("Multi-project Layered Architecture", architecture)
            self.assertIn("Demo.Repository: Persistence, services, and data access", architecture)
            self.assertIn("Demo.Model: Entities, enums, DTO contracts, and schema-facing types", architecture)
            self.assertIn("Services", architecture)
            self.assertIn("Entities", architecture)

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
            self.assertIn("Framework: Python CLI", project_md)
            self.assertIn("Test Command: `python -m unittest discover -s tests`", project_md)
            self.assertIn("Run Command: `python -m demo`", project_md)
            self.assertIn("module entrypoints", (root / "skills" / "debug.md").read_text(encoding="utf-8"))

    def test_learn_updates_lessons_and_history_without_git(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)

            self.assertEqual(main(["--path", str(root), "learn"]), 0)
            self.assertIn("Git diff could not be collected", (root / "memory" / "lessons.md").read_text(encoding="utf-8"))
            self.assertTrue((root / "memory" / "architecture_history.md").exists())
            self.assertIn("Command: `learn`", (root / "docs" / "CHANGELOG.md").read_text(encoding="utf-8"))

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
            lessons = (root / "memory" / "lessons.md").read_text(encoding="utf-8")
            history = (root / "memory" / "architecture_history.md").read_text(encoding="utf-8")
            self.assertIn("new_module.py", lessons)
            self.assertIn("new_module.py", history)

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
            agents_md = (root / "agents" / "AGENTS.md").read_text(encoding="utf-8")
            history = (root / "memory" / "architecture_history.md").read_text(encoding="utf-8")
            changelog = (root / "docs" / "CHANGELOG.md").read_text(encoding="utf-8")

            self.assertIn("Framework: Python CLI", project_md)
            self.assertIn("Run Command: `python -m demo`", project_md)
            self.assertIn("Language: Python", agents_md)
            self.assertNotIn(".ai/project.md", history)
            self.assertIn("Refreshed outputs", changelog)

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
            self.assertIn("source:", index)
            self.assertIn("rationale:", index)


if __name__ == "__main__":
    unittest.main()
