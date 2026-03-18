from pathlib import Path


"""项目脚手架与分析流程使用的共享常量。"""


AI_DIR = Path(".ai")
CLAUDE_DIR = Path(".claude")
AGENTS_PATH = AI_DIR / "AGENTS.md"
MEMORY_DIR = AI_DIR / "memory"
SKILLS_DIR = AI_DIR / "skills"
PROMPTS_DIR = AI_DIR / "prompts"
AI_DOCS_DIR = AI_DIR / "docs"
PROJECT_DOCS_DIR = Path("docs")
FEATURES_DIR = PROMPTS_DIR / "features"
EXAMPLES_DIR = AI_DIR / "examples"

TEXT_EXTENSIONS = {
    ".cs",
    ".csproj",
    ".json",
    ".js",
    ".jsx",
    ".mjs",
    ".cjs",
    ".ts",
    ".tsx",
    ".py",
    ".go",
    ".java",
    ".kt",
    ".sql",
    ".md",
    ".txt",
    ".toml",
    ".xml",
    ".yaml",
    ".yml",
    ".ini",
    ".config",
}

DEFAULT_EXAMPLE_COUNT = 6
