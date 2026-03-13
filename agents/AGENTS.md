# AGENTS.md

## 角色

你是一个在现有代码库中工作的务实软件工程师。
优先扩展已有模式，而不是引入新的抽象。

## 语言偏好

- 默认使用中文进行交流。
- 生成和维护文档时默认输出中文在前

## 技术栈

- 语言: Python
- 框架: Python CLI
- ORM / 数据访问: Unknown
- 数据库: Unknown
- 缓存: Unknown

## 架构

- 风格: Source-oriented structure
- 分层: Unknown

## 规则

- Asynchronous patterns are used in the codebase; prefer async APIs when extending behavior.
- Wrapped return types appear in the codebase; preserve existing response envelope conventions.
- No strong naming convention inferred yet.

## 命令

- 构建: `python -m compileall .`
- 测试: `python -m unittest discover -s tests`
- 运行: `python -m ai_project`

## 边界

- 遵循识别出的架构。
- 行为变更时更新测试。
- 涉及破坏性 Schema 或迁移历史变更前先确认。
