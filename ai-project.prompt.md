# AI 项目提示词包

# AI Project Prompt Bundle

## agents\AGENTS.md

# AGENTS.md

## Role

You are a pragmatic software engineer working in an existing codebase.
Prefer extending existing patterns over introducing new abstractions.

## Tech Stack

- Language: Python
- Framework: Python CLI
- ORM / Data Access: Unknown
- Database: Unknown
- Cache: Unknown

## Architecture

- Style: Source-oriented structure
- Layer: Unknown

## Rules

- Asynchronous patterns are used in the codebase; prefer async APIs when extending behavior.
- Wrapped return types appear in the codebase; preserve existing response envelope conventions.
- No strong naming convention inferred yet.

## Commands

- Build: `python -m compileall .`
- Test: `python -m unittest discover -s tests`
- Run: `python -m ai_project`

## Boundaries

- Follow the detected architecture.
- Update tests for behavior changes.
- Ask before destructive schema or migration history changes.

## .ai\project.md

# Project Overview

- Generated on: 2026-03-13
- Language: Python
- Framework: Python CLI
- Package Manager: pip
- ORM / Data Access: Unknown
- Database: Unknown
- Cache: Unknown
- Build Command: `python -m compileall .`
- Test Command: `python -m unittest discover -s tests`
- Run Command: `python -m ai_project`

## Detection Evidence

- requirements.txt / pyproject.toml

## .ai\architecture.md

# Architecture

- Architecture Style: Source-oriented structure

## Layers

- Unknown

## Responsibilities

- Insufficient structure markers found; keep iterating after more analysis.

## Detected Module Paths

- No explicit architecture directories detected

## .ai\coding_rules.md

# Coding Rules

## Naming Rules

- No strong naming convention inferred yet.

## Inferred Coding Rules

- Asynchronous patterns are used in the codebase; prefer async APIs when extending behavior.
- Wrapped return types appear in the codebase; preserve existing response envelope conventions.

## Evidence

- No direct code evidence captured

## .ai\database.md

# Database

## Summary

- No explicit schema definition detected; inspect migrations, ORM models, or schema export files.

## Table Hints

- No tables inferred

## Evidence

- No schema evidence captured

## memory\decisions.md

# Decisions
## 2026-03-12 - self-host

**Decision**: self-host

**Reason**: Use the tool against its own repository to find gaps early.

**Impact**: Analyzer and generators should stay grounded in real output quality.

## memory\conventions.md

# Conventions

- No strong naming convention inferred yet.
- Asynchronous patterns are used in the codebase; prefer async APIs when extending behavior.
- Wrapped return types appear in the codebase; preserve existing response envelope conventions.

## memory\lessons.md

# Lessons
## 2026-03-12

No current git diff detected.
## 2026-03-12

Current working tree changes:

- ?? .ai/
- ?? .gitignore
- ?? README.md
- ?? agents/
- ?? ai-project.config
- ?? ai-project.prompt.md
- ?? memory/
- ?? prompts/
- ?? pyproject.toml
- ?? skills/
- ?? src/
- ?? tests/
## 2026-03-12

Current working tree changes:

- ?? .ai/api_spec.md
- ?? .ai/architecture.md
- ?? .ai/coding_rules.md
- ?? .ai/database.md
- ?? .ai/examples/src__ai_project____init__.py
- ?? .ai/examples/src__ai_project____main__.py
- ?? .ai/examples/src__ai_project__cli.py
- ?? .ai/examples/src__ai_project__constants.py
- ?? .ai/examples/src__ai_project__models.py
- ?? .ai/examples/src__ai_project__scaffold.py
- ?? .ai/project.md
- ?? .gitignore
- ?? README.md
- ?? agents/AGENTS.md
- ?? agents/CLAUDE.md
- ?? agents/CODEX.md
- ?? agents/COPILOT.md
- ?? agents/CURSOR.md
- ?? ai-project.config
- ?? ai-project.prompt.md
- ?? memory/architecture_history.md
- ?? memory/conventions.md
- ?? memory/decisions.md
- ?? memory/lessons.md
- ?? prompts/features/self-bootstrap.md
- ?? prompts/fix_bug.md
- ?? prompts/implement_feature.md
- ?? prompts/refactor.md
- ?? pyproject.toml
- ?? skills/build.md
- ?? skills/debug.md
- ?? skills/deploy.md
- ?? skills/migration.md
- ?? skills/test.md
- ?? src/ai_project/__init__.py
- ?? src/ai_project/__main__.py
- ?? src/ai_project/analyzer/__init__.py
- ?? src/ai_project/analyzer/architecture_detector.py
- ?? src/ai_project/analyzer/db_schema_extractor.py
- ?? src/ai_project/analyzer/examples_selector.py
- ?? src/ai_project/analyzer/project_analyzer.py
- ?? src/ai_project/analyzer/rules_extractor.py
- ?? src/ai_project/analyzer/stack_detector.py
- ?? src/ai_project/cli.py
- ?? src/ai_project/commands/__init__.py
- ?? src/ai_project/commands/analyze.py
- ?? src/ai_project/commands/decision.py
- ?? src/ai_project/commands/feature.py
- ?? src/ai_project/commands/init.py
- ?? src/ai_project/commands/learn.py
## 2026-03-13

Current working tree changes:

- ?? .ai/api_spec.md
- ?? .ai/architecture.md
- ?? .ai/coding_rules.md
- ?? .ai/database.md
- ?? .ai/examples/src__ai_project____init__.py
- ?? .ai/examples/src__ai_project____main__.py
- ?? .ai/examples/src__ai_project__cli.py
- ?? .ai/examples/src__ai_project__constants.py
- ?? .ai/examples/src__ai_project__models.py
- ?? .ai/examples/src__ai_project__scaffold.py
- ?? .ai/project.md
- ?? .gitignore
- ?? README.md
- ?? agents/AGENTS.md
- ?? agents/CLAUDE.md
- ?? agents/CODEX.md
- ?? agents/COPILOT.md
- ?? agents/CURSOR.md
- ?? ai-project.config
- ?? ai-project.prompt.md
- ?? memory/architecture_history.md
- ?? memory/conventions.md
- ?? memory/decisions.md
- ?? memory/lessons.md
- ?? prompts/features/self-bootstrap.md
- ?? prompts/fix_bug.md
- ?? prompts/implement_feature.md
- ?? prompts/refactor.md
- ?? pyproject.toml
- ?? skills/build.md
- ?? skills/debug.md
- ?? skills/deploy.md
- ?? skills/migration.md
- ?? skills/test.md
- ?? src/ai_project/__init__.py
- ?? src/ai_project/__main__.py
- ?? src/ai_project/analyzer/__init__.py
- ?? src/ai_project/analyzer/architecture_detector.py
- ?? src/ai_project/analyzer/db_schema_extractor.py
- ?? src/ai_project/analyzer/examples_selector.py
- ?? src/ai_project/analyzer/project_analyzer.py
- ?? src/ai_project/analyzer/rules_extractor.py
- ?? src/ai_project/analyzer/stack_detector.py
- ?? src/ai_project/cli.py
- ?? src/ai_project/commands/__init__.py
- ?? src/ai_project/commands/analyze.py
- ?? src/ai_project/commands/decision.py
- ?? src/ai_project/commands/feature.py
- ?? src/ai_project/commands/init.py
- ?? src/ai_project/commands/learn.py
## 2026-03-13

Current working tree changes:

- ?? .ai/api_spec.md
- ?? .ai/architecture.md
- ?? .ai/coding_rules.md
- ?? .ai/database.md
- ?? .ai/examples/README.md
- ?? .ai/examples/src__ai_project____init__.py
- ?? .ai/examples/src__ai_project____main__.py
- ?? .ai/examples/src__ai_project__cli.py
- ?? .ai/examples/src__ai_project__constants.py
- ?? .ai/examples/src__ai_project__models.py
- ?? .ai/examples/src__ai_project__scaffold.py
- ?? .ai/project.md
- ?? .gitignore
- ?? README.md
- ?? agents/AGENTS.md
- ?? agents/CLAUDE.md
- ?? agents/CODEX.md
- ?? agents/COPILOT.md
- ?? agents/CURSOR.md
- ?? ai-project.config
- ?? ai-project.prompt.md
- ?? memory/architecture_history.md
- ?? memory/conventions.md
- ?? memory/decisions.md
- ?? memory/lessons.md
- ?? prompts/features/self-bootstrap.md
- ?? prompts/fix_bug.md
- ?? prompts/implement_feature.md
- ?? prompts/refactor.md
- ?? pyproject.toml
- ?? skills/api.md
- ?? skills/build.md
- ?? skills/debug.md
- ?? skills/deploy.md
- ?? skills/migration.md
- ?? skills/test.md
- ?? src/ai_project/__init__.py
- ?? src/ai_project/__main__.py
- ?? src/ai_project/analyzer/__init__.py
- ?? src/ai_project/analyzer/api_spec_extractor.py
- ?? src/ai_project/analyzer/architecture_detector.py
- ?? src/ai_project/analyzer/db_schema_extractor.py
- ?? src/ai_project/analyzer/examples_selector.py
- ?? src/ai_project/analyzer/project_analyzer.py
- ?? src/ai_project/analyzer/rules_extractor.py
- ?? src/ai_project/analyzer/stack_detector.py
- ?? src/ai_project/cli.py
- ?? src/ai_project/commands/__init__.py
- ?? src/ai_project/commands/analyze.py
- ?? src/ai_project/commands/decision.py
## 2026-03-13

Current working tree changes:

- ?? .ai/api_spec.md
- ?? .ai/architecture.md
- ?? .ai/coding_rules.md
- ?? .ai/database.md
- ?? .ai/examples/README.md
- ?? .ai/examples/src__ai_project____init__.py
- ?? .ai/examples/src__ai_project____main__.py
- ?? .ai/examples/src__ai_project__changelog.py
- ?? .ai/examples/src__ai_project__cli.py
- ?? .ai/examples/src__ai_project__constants.py
- ?? .ai/examples/src__ai_project__models.py
- ?? .ai/project.md
- ?? .gitignore
- ?? README.md
- ?? agents/AGENTS.md
- ?? agents/CLAUDE.md
- ?? agents/CODEX.md
- ?? agents/COPILOT.md
- ?? agents/CURSOR.md
- ?? ai-project.config
- ?? ai-project.prompt.md
- ?? docs/CHANGELOG.md
- ?? memory/architecture_history.md
- ?? memory/conventions.md
- ?? memory/decisions.md
- ?? memory/lessons.md
- ?? prompts/features/self-bootstrap.md
- ?? prompts/fix_bug.md
- ?? prompts/implement_feature.md
- ?? prompts/refactor.md
- ?? pyproject.toml
- ?? skills/api.md
- ?? skills/build.md
- ?? skills/debug.md
- ?? skills/deploy.md
- ?? skills/migration.md
- ?? skills/test.md
- ?? src/ai_project/__init__.py
- ?? src/ai_project/__main__.py
- ?? src/ai_project/analyzer/__init__.py
- ?? src/ai_project/analyzer/api_spec_extractor.py
- ?? src/ai_project/analyzer/architecture_detector.py
- ?? src/ai_project/analyzer/db_schema_extractor.py
- ?? src/ai_project/analyzer/examples_selector.py
- ?? src/ai_project/analyzer/project_analyzer.py
- ?? src/ai_project/analyzer/rules_extractor.py
- ?? src/ai_project/analyzer/stack_detector.py
- ?? src/ai_project/changelog.py
- ?? src/ai_project/cli.py
- ?? src/ai_project/commands/__init__.py
## 2026-03-13

Current working tree changes:

- ?? .ai/api_spec.md
- ?? .ai/architecture.md
- ?? .ai/coding_rules.md
- ?? .ai/database.md
- ?? .ai/examples/README.md
- ?? .ai/examples/src__ai_project____init__.py
- ?? .ai/examples/src__ai_project____main__.py
- ?? .ai/examples/src__ai_project__changelog.py
- ?? .ai/examples/src__ai_project__cli.py
- ?? .ai/examples/src__ai_project__constants.py
- ?? .ai/examples/src__ai_project__models.py
- ?? .ai/project.md
- ?? .gitignore
- ?? README.md
- ?? agents/AGENTS.md
- ?? agents/CLAUDE.md
- ?? agents/CODEX.md
- ?? agents/COPILOT.md
- ?? agents/CURSOR.md
- ?? ai-project.config
- ?? ai-project.prompt.md
- ?? docs/CHANGELOG.md
- ?? memory/architecture_history.md
- ?? memory/conventions.md
- ?? memory/decisions.md
- ?? memory/lessons.md
- ?? prompts/features/self-bootstrap.md
- ?? prompts/fix_bug.md
- ?? prompts/implement_feature.md
- ?? prompts/refactor.md
- ?? pyproject.toml
- ?? skills/api.md
- ?? skills/build.md
- ?? skills/debug.md
- ?? skills/deploy.md
- ?? skills/migration.md
- ?? skills/test.md
- ?? src/ai_project/__init__.py
- ?? src/ai_project/__main__.py
- ?? src/ai_project/analyzer/__init__.py
- ?? src/ai_project/analyzer/api_spec_extractor.py
- ?? src/ai_project/analyzer/architecture_detector.py
- ?? src/ai_project/analyzer/db_schema_extractor.py
- ?? src/ai_project/analyzer/examples_selector.py
- ?? src/ai_project/analyzer/project_analyzer.py
- ?? src/ai_project/analyzer/rules_extractor.py
- ?? src/ai_project/analyzer/stack_detector.py
- ?? src/ai_project/changelog.py
- ?? src/ai_project/cli.py
- ?? src/ai_project/commands/__init__.py

## skills\build.md

# Build

1. Run `python -m compileall .`
2. Run `python -m unittest discover -s tests`
3. Fix issues before proceeding

## skills\test.md

# Test

1. Run `python -m unittest discover -s tests`
2. Inspect failures and root causes
3. Update tests together with code fixes

## skills\debug.md

# Debug

1. Reproduce the issue with the smallest possible scenario.
2. Run `python -m unittest discover -s tests` or the closest existing verification command.
3. Inspect logs, stack traces, and failing code paths.
4. Add or update a regression test before applying the fix when feasible.
5. Re-run build and tests after the change.
6. Inspect module entrypoints, package imports, and runtime environment assumptions.
