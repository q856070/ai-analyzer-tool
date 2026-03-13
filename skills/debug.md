# 调试

1. 用尽可能小的场景稳定复现问题。
2. 运行 `python -m unittest discover -s tests` 或最接近的验证命令。
3. 检查日志、堆栈和失败路径。
4. 条件允许时，先补回归测试再修复。
5. 修改后重新运行构建和测试。
6. 重点检查模块入口、包导入关系和运行环境假设。

# Debug

1. Reproduce the issue with the smallest possible scenario.
2. Run `python -m unittest discover -s tests` or the closest existing verification command.
3. Inspect logs, stack traces, and failing code paths.
4. Add or update a regression test before applying the fix when feasible.
5. Re-run build and tests after the change.
6. Inspect module entrypoints, package imports, and runtime environment assumptions.
