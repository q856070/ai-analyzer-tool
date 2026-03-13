# 迁移

1. 修改持久化行为前先查看 `.ai/database.md` 和当前 Schema 来源。
2. 如果涉及 Schema 变更，在 `memory/decisions.md` 记录兼容性风险。
3. 默认保持现有数据访问风格，不要直接引入新的 ORM。
4. 生成迁移或 SQL 前先确认数据库方言假设。
5. 发生 Schema 相关变更后更新 `.ai/database.md` 和相关示例。

# Migration

1. Inspect `.ai/database.md` and current schema sources before changing persistence behavior.
2. Record backward-compatibility risks in `memory/decisions.md` when schema changes are required.
3. Preserve the existing data access style instead of introducing a new ORM by default.
4. Validate database dialect assumptions before generating migrations or SQL.
5. Update `.ai/database.md` and relevant examples after schema-affecting changes.
