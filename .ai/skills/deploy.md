# 部署

1. 运行 `python -m compileall .`。
2. 运行 `python -m unittest discover -s tests`。
3. 校验环境配置、密钥处理方式和目标运行时假设。
4. 条件允许时使用 `python -m ai_project` 做启动冒烟验证。
5. 在 `.ai/memory/decisions.md` 记录部署相关决策。
