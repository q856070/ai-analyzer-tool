# 部署

1. 运行 `python -m compileall .`。
2. 运行 `python -m unittest discover -s tests`。
3. 校验环境配置、密钥处理方式和目标运行时假设。
4. 条件允许时使用 `python -m ai_project` 做启动冒烟验证。
5. 在 `memory/decisions.md` 记录部署相关决策。

# Deploy

1. Run `python -m compileall .`.
2. Run `python -m unittest discover -s tests`.
3. Verify environment configuration, secrets handling, and target runtime assumptions.
4. Smoke-test startup with `python -m ai_project` when practical.
5. Record deployment-specific decisions in `memory/decisions.md`.
