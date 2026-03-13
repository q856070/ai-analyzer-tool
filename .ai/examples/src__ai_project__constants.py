from pathlib import Path


"""项目脚手架与分析流程使用的共享常量。"""


AI_DIR = ".ai"
AGENTS_DIR = "agents"
MEMORY_DIR = "memory"
SKILLS_DIR = "skills"
PROMPTS_DIR = "prompts"
DOCS_DIR = "docs"
FEATURES_DIR = Path(PROMPTS_DIR) / "features"
EXAMPLES_DIR = Path(AI_DIR) / "examples"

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
