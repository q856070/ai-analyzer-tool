from __future__ import annotations

import argparse
from pathlib import Path

from ai_project.commands.analyze import run_analyze
from ai_project.commands.decision import run_decision
from ai_project.commands.feature import run_feature
from ai_project.commands.init import run_init
from ai_project.commands.learn import run_learn
from ai_project.commands.prompt import run_prompt
from ai_project.commands.rule import run_rule


def build_parser() -> argparse.ArgumentParser:
    """构建命令行解析器并注册全部子命令。"""

    parser = argparse.ArgumentParser(prog="ai-project", description="Project analyzer and AI context generator.")
    parser.add_argument("--path", default=".", help="Target project path")
    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser("init", help="Initialize AI project structure")
    subparsers.add_parser("analyze", help="Analyze project and generate AI docs")

    feature_parser = subparsers.add_parser("feature", help="Create a feature requirement document")
    feature_parser.add_argument("name")

    decision_parser = subparsers.add_parser("decision", help="Record an architecture or project decision")
    decision_parser.add_argument("name")
    decision_parser.add_argument("--reason", default="")
    decision_parser.add_argument("--impact", default="")

    rule_parser = subparsers.add_parser("rule", help="Append a coding rule entry")
    rule_parser.add_argument("name")
    rule_parser.add_argument("--content", default="")

    prompt_parser = subparsers.add_parser("prompt", help="Build an agent prompt bundle")
    prompt_parser.add_argument("--feature", default=None)
    prompt_parser.add_argument("--output", default=None)

    subparsers.add_parser("learn", help="Update lessons from current code changes")
    return parser


def main(argv: list[str] | None = None) -> int:
    """解析参数并把请求分发到对应命令处理器。"""

    parser = build_parser()
    args = parser.parse_args(argv)
    root = Path(args.path).resolve()

    # 统一在入口层做路径解析，保证各子命令收到的是绝对路径。
    if args.command == "init":
        _print_paths("Initialized", run_init(root))
        return 0
    if args.command == "analyze":
        _print_paths("Generated", run_analyze(root))
        return 0
    if args.command == "feature":
        print(f"Feature document: {run_feature(root, args.name)}")
        return 0
    if args.command == "decision":
        print(f"Decision updated: {run_decision(root, args.name, args.reason, args.impact)}")
        return 0
    if args.command == "rule":
        print(f"Rules updated: {run_rule(root, args.name, args.content)}")
        return 0
    if args.command == "prompt":
        print(f"Prompt bundle: {run_prompt(root, args.feature, args.output)}")
        return 0
    if args.command == "learn":
        print(f"Lessons updated: {run_learn(root)}")
        return 0

    parser.error(f"Unknown command: {args.command}")
    return 2


def _print_paths(label: str, paths: list[Path]) -> None:
    """使用统一格式打印本次命令创建或更新的路径。"""

    print(f"{label} {len(paths)} item(s):")
    for path in paths:
        print(f"- {path}")


if __name__ == "__main__":
    raise SystemExit(main())
