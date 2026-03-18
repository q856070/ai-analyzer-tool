# 迁移

1. 修改持久化行为前先查看 `.ai/database.md` 和当前 Schema 来源。
2. 如果涉及 Schema 变更，在 `.ai/memory/decisions.md` 记录兼容性风险。
3. 默认保持现有数据访问风格，不要直接引入新的 ORM。
4. 生成迁移或 SQL 前先确认数据库方言假设。
5. 发生 Schema 相关变更后更新 `.ai/database.md` 和相关示例。
