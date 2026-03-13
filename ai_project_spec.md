# AI Project Analyzer Tool 开发需求文档

## 1. 文档目的

本文档用于沉淀一套可持续提交给 Agent 的开发需求，目标是建设一个可对任意项目执行初始化、分析、规范生成、需求迭代和知识更新的工具体系。

该工具的核心定位不是生成一套空模板，而是：

- 先分析现有项目
- 再生成适配项目真实情况的 AI 规范文件
- 再基于需求文档驱动后续开发
- 再把新的代码变化反向更新回规则、memory 和架构文档

最终目标：

```text
项目代码
  -> 项目分析
  -> 生成 AI 可读规范
  -> 多 Agent 协作开发
  -> 需求文档持续迭代
  -> 自动更新项目知识与规则
```

## 2. 产品目标

构建一个通用工具 `ai-project`，支持新项目和老项目快速进入 AI Coding Ready 状态，并兼容多个 Agent。

目标包括：

- 支持老项目一键分析并生成初始规范
- 支持新项目一键初始化 AI 工作目录
- 支持多个 Agent 共用同一套项目规范
- 支持 memory、skills、rules、examples、prompts 的统一管理
- 支持通过需求文档驱动后续实现
- 支持基于代码变化持续学习并更新规范

## 3. 适用场景

- 对已有项目接入 Codex、Claude、Cursor、Copilot 等 AI 工具
- 新项目搭建统一的 AI 开发基础设施
- 团队希望把项目知识沉淀为可被 Agent 读取的长期上下文
- 希望逐步从“AI 辅助编码”演进到“AI 自动实现 + 人工 Review”

## 4. 总体范围

本期范围包含：

- CLI 工具
- 项目分析器
- 文档生成器
- 多 Agent 适配
- memory / skills / prompts 管理
- 需求驱动迭代机制
- 基于变更的持续学习机制

本期不强制包含：

- 真正的全自动代码实现 Agent
- PR 自动提交到远程仓库
- 在线服务端和 SaaS 平台
- 完整 IDE 插件

## 5. 核心设计原则

- 先分析，后生成，避免空模板
- 统一规范源，避免多 Agent 配置分叉
- 文档是长期上下文，不依赖单轮聊天
- 需求文档驱动迭代，而不是口头描述驱动
- 规则、memory、examples 要能随项目演化而更新
- 产物必须适合被 Agent 直接读取

## 6. 系统架构

系统由四个核心模块组成：

```text
AI Project System
│
├─ Analyzer
│   分析项目结构、技术栈、架构、规范、数据库、示例代码
│
├─ Generator
│   生成 .ai / agents / memory / skills / prompts 等文件
│
├─ Learning Engine
│   根据 git diff 或代码变化更新 memory / rules / architecture
│
└─ CLI
    对外提供 init / analyze / feature / decision / rule / learn / prompt
```

## 7. 目标目录结构

执行初始化或分析后，项目中应具备如下结构：

```text
project-root/
├─ src/
├─ tests/
├─ .ai/
│  ├─ project.md
│  ├─ architecture.md
│  ├─ coding_rules.md
│  ├─ database.md
│  ├─ api_spec.md
│  └─ examples/
├─ agents/
│  ├─ AGENTS.md
│  ├─ CLAUDE.md
│  ├─ CODEX.md
│  ├─ CURSOR.md
│  └─ COPILOT.md
├─ memory/
│  ├─ decisions.md
│  ├─ conventions.md
│  ├─ lessons.md
│  └─ architecture_history.md
├─ skills/
│  ├─ build.md
│  ├─ test.md
│  ├─ debug.md
│  ├─ migration.md
│  └─ deploy.md
├─ prompts/
│  ├─ implement_feature.md
│  ├─ fix_bug.md
│  ├─ refactor.md
│  └─ features/
└─ ai-project.config
```

## 8. 功能需求

### 8.1 项目初始化

命令：

```bash
ai-project init
```

要求：

- 初始化标准目录结构
- 生成最小可用的配置文件
- 若目录或文件已存在，不覆盖用户已有内容
- 支持选择技术栈模板，如 `dotnet`、`node`、`python`、`go`

### 8.2 项目分析

命令：

```bash
ai-project analyze
```

要求：

- 自动扫描项目文件和目录
- 识别技术栈
- 推断项目架构模式
- 提取命名规范和代码约定
- 提取数据库结构信息
- 提取具有代表性的示例代码
- 生成结构化 AI 文档，而非空文件

### 8.3 技术栈识别

至少支持通过以下文件识别：

- `*.csproj` -> .NET
- `package.json` -> Node.js
- `requirements.txt` / `pyproject.toml` -> Python
- `pom.xml` -> Java
- `go.mod` -> Go

输出到：

- `.ai/project.md`

内容至少包含：

- 语言
- 框架
- ORM 或数据库访问方式
- 数据库类型
- 缓存组件
- 构建与测试方式

### 8.4 架构识别

通过目录命名、依赖关系和代码模式识别架构，例如：

- Controller -> Service -> Repository
- MVC
- Clean Architecture
- Modular Monolith
- Minimal API

输出到：

- `.ai/architecture.md`

内容至少包含：

- 架构类型
- 主要层级
- 各层职责
- 关键模块说明

### 8.5 编码规则提取

通过统计项目中的命名模式、返回值模式、目录分层方式、异步使用情况等生成规则。

输出到：

- `.ai/coding_rules.md`

内容至少包含：

- 类命名后缀规范
- DTO / Entity / Service / Repository 规范
- 接口返回值规范
- 异步规范
- 分页、日志、异常处理等通用约束

### 8.6 数据库结构提取

支持从以下来源提取：

- migration 文件
- SQL 脚本
- ORM 实体标注
- 配置文件中的数据库连接与方言信息

输出到：

- `.ai/database.md`

内容至少包含：

- 表名
- 主要字段
- 主键
- 关联关系
- 逻辑删除/审计字段约定

### 8.7 示例代码提取

从真实项目中选择典型代码复制或摘要到：

- `.ai/examples/`

示例类型至少包括：

- Entity
- Service
- Controller 或 API
- Repository 或 Data Access

要求：

- 示例优先选择规范、完整、代表性强的文件
- 避免复制明显过大、过旧、临时代码

### 8.8 多 Agent 兼容

工具必须兼容以下 Agent：

- Codex
- Claude Code
- Cursor
- Copilot

要求：

- `agents/AGENTS.md` 作为统一规范源
- 其他 Agent 文件尽量指向或复用 `AGENTS.md`
- 避免出现多个文件规则不一致

### 8.9 Memory 系统

目录：

- `memory/decisions.md`
- `memory/conventions.md`
- `memory/lessons.md`
- `memory/architecture_history.md`

要求：

- 支持记录架构决策
- 支持记录项目约定
- 支持记录迭代经验和坑点
- 支持记录架构演进历史

### 8.10 Skills 系统

目录：

- `skills/build.md`
- `skills/test.md`
- `skills/debug.md`
- `skills/migration.md`
- `skills/deploy.md`

要求：

- 根据技术栈生成默认技能说明
- 技能内容偏向“任务执行流程”
- 应适合 Agent 读取并按步骤执行

### 8.11 需求驱动开发

命令：

```bash
ai-project feature <name>
```

要求：

- 在 `prompts/features/` 下生成需求文档
- 需求文档包含背景、目标、范围、约束、验收标准
- 能作为后续 Agent 实现的直接输入

### 8.12 决策与规则更新

命令：

```bash
ai-project decision <name>
ai-project rule <name>
```

要求：

- 记录新决策
- 更新项目规则
- 保留时间、原因、影响范围

### 8.13 持续学习

命令：

```bash
ai-project learn
```

要求：

- 基于 `git diff`、新增模块、结构变化识别项目演进
- 自动更新 `memory`、`.ai/architecture.md`、`.ai/coding_rules.md`
- 对于无法自动确认的内容，输出待确认项

### 8.14 Prompt 聚合

命令：

```bash
ai-project prompt
```

要求：

- 聚合 `AGENTS.md`、`.ai/*`、`memory/*`、`skills/*` 和指定需求文档
- 生成适合提交给 Agent 的上下文包或文档

## 9. CLI 命令清单

最低支持以下命令：

```text
ai-project init
ai-project analyze
ai-project feature
ai-project decision
ai-project rule
ai-project learn
ai-project prompt
```

建议后续扩展：

```text
ai-project sync
ai-project review
ai-project examples
```

## 10. 建议模块划分

```text
ai-project/
├─ analyzer/
│  ├─ stack_detector.py
│  ├─ architecture_detector.py
│  ├─ rules_extractor.py
│  ├─ db_schema_extractor.py
│  └─ examples_selector.py
├─ generator/
│  ├─ ai_docs_generator.py
│  ├─ agent_generator.py
│  ├─ memory_generator.py
│  └─ skills_generator.py
├─ commands/
│  ├─ init.py
│  ├─ analyze.py
│  ├─ feature.py
│  ├─ decision.py
│  ├─ rule.py
│  ├─ learn.py
│  └─ prompt.py
├─ templates/
└─ cli.py
```

## 11. Agent 工作流

目标工作流如下：

```text
需求文档
  -> Agent 规划
  -> Agent 实现
  -> Agent 运行测试
  -> Agent 输出变更
  -> Human Review
  -> learn 更新长期知识
```

未来可扩展为多 Agent 模式：

```text
Manager Agent
  -> Developer Agent
  -> Reviewer Agent
  -> QA Agent
```

## 12. 非功能需求

- 支持 Windows 优先，兼容 macOS / Linux
- 对大项目具备可接受的扫描性能
- 分析过程应可重复执行
- 已存在文件默认不覆盖，除非显式指定
- 生成文档应稳定、可读、适合版本控制
- 分析规则应支持扩展，不耦合某一种语言

## 13. 实现优先级

### P0

- `init`
- `analyze`
- 生成 `.ai/*`
- 生成 `agents/AGENTS.md`
- 生成 `memory/*`
- 生成 `skills/*`

### P1

- `feature`
- `decision`
- `rule`
- `prompt`
- 示例代码自动提取

### P2

- `learn`
- 基于 `git diff` 的规则增量更新
- 多 Agent 协作流程支持

## 14. 验收标准

满足以下标准即视为本期可用：

- 对一个已有项目执行 `ai-project analyze` 后，能生成非空且有实际内容的 `.ai/project.md`
- 能根据项目真实目录生成 `.ai/architecture.md`
- 能根据项目代码模式生成 `.ai/coding_rules.md`
- 能生成统一的 `agents/AGENTS.md`
- 能生成可读的 `memory` 和 `skills` 初始文件
- 能通过 `ai-project feature <name>` 生成需求文档
- 能通过 `ai-project prompt` 生成提交给 Agent 的上下文输入

## 15. 未来演进方向

- 接入 tree-sitter、ctags、ripgrep 提高分析精度
- 接入 LLM 对规则和架构做二次归纳
- 支持按语言加载不同 analyzer 插件
- 支持自动创建任务计划与 PR 描述
- 支持团队级模板和组织级规范继承

## 16. 结论

本项目不是单纯的模板生成器，而是一个面向长期演进的 AI 项目初始化与分析工具。

它要解决的核心问题是：

- 让 AI 真正理解项目
- 让不同 Agent 共享同一套上下文
- 让需求、规范、知识和代码形成闭环

最终实现：

```text
Human: 定义需求、做关键决策、完成最终评审
AI: 理解项目、实现代码、更新文档、持续学习
```

## 17. 来源说明

本文档依据以下聊天内容整理而成，并已重构为开发需求格式：

- 主题：老项目接入 Codex 配置与 AI Coding 体系建设
- 分享链接：[ChatGPT Share](https://chatgpt.com/share/69b0249c-d3dc-800b-9fe0-2e8ad59ddfed)

原聊天内容中的核心结论已被归纳为：

- 产品目标
- 系统范围
- 模块设计
- 功能需求
- 工作流
- 验收标准

后续可直接把本文档提交给 Agent，继续推进实现。
