# .ai 目录使用指南

## 目录概述

`.ai/` 目录是 BKFlow 项目的 **AI 辅助开发知识库**，为 AI 编程助手（如 Claude Code、Cursor 等）提供项目上下文、开发规范、架构文档和自动化技能。

**核心理念**：
- **docs/** 告诉 AI "是什么" — 架构、设计、领域知识
- **rules/** 告诉 AI "怎么做" — 编码规范、工作流程、审查标准
- **skills/** 告诉 AI "自动化任务" — 可执行的工作流程
- **review/** 告诉 AI "如何审查" — 代码审查规则和知识

## 目录结构

```
.ai/
├── docs/                    # 项目文档和知识库
│   ├── README.md           # 文档索引（务必先读）
│   ├── knowledge-base.md   # 长期知识库（历史决策、调研、ADR）
│   ├── architecture/       # 系统架构文档
│   │   ├── overview.md     # 架构总览（模块关系、部署结构）
│   │   └── core-concepts.md # 核心概念（空间/模板/任务/节点等）
│   ├── guides/             # 开发指南
│   │   ├── dev-guide.md    # 本地开发环境搭建
│   │   ├── prototyping-workflow.md # 原型开发流程
│   │   └── statistics-operations.md # 统计操作手册
│   └── specs/              # 功能设计规范
│       ├── task-execution.md      # 任务执行协议
│       ├── plugin-system.md       # 插件系统设计
│       ├── decision-engine.md     # 决策引擎设计
│       ├── space-config.md        # 空间配置设计
│       ├── design-patterns.md     # 设计模式汇总
│       └── pipeline-tree-data-structure.md # Pipeline Tree 协议
│
├── rules/                   # 开发规范和工作流程
│   ├── bkflow-coding-convention.mdc    # 编码规范（Python/Django/前端）
│   ├── bkflow-review-standards.mdc     # 代码审查标准
│   ├── bkflow-permission.mdc           # 权限设计规范
│   ├── git-commit-convention.mdc       # Git 提交信息规范
│   ├── git-workflow.mdc                # Git 工作流程
│   ├── apigw-resource-sync.mdc         # API 网关资源同步规范
│   ├── docs-management.mdc             # 文档管理规范
│   └── knowledge-base.md               # 规范知识库
│
├── skills/                  # AI 可执行的自动化技能
│   ├── tapd-workitem-sync/            # TAPD 工作项同步
│   │   ├── SKILL.md                   # 技能定义和工作流程
│   │   └── reference.md               # TAPD API 参考
│   ├── api-doc-sync/                  # API 文档同步
│   │   ├── SKILL.md
│   │   └── reference.md
│   ├── prototype-wireframe/           # 原型线框图生成
│   │   ├── SKILL.md
│   │   └── reference/design-principles.md
│   └── tapd-test-request-generator/   # 测试申请单生成
│       └── SKILL.md
│
└── review/                  # 代码审查配置
    ├── README.md           # 审查系统说明
    ├── knowledge.md        # 审查知识库（项目特定规则）
    └── rules.md            # 审查规则（通用审查标准）
```

## 各子目录详解

### 1. docs/ — 项目文档和知识库

**用途**：为 AI 提供项目架构、设计思路、业务领域知识，帮助 AI 理解代码结构和设计意图。

**何时参考**：
- 修改核心架构代码时 → 阅读 `architecture/overview.md`
- 理解业务概念（空间、模板、任务、插件）→ 阅读 `architecture/core-concepts.md`
- 实现新功能前 → 查找 `specs/` 中相关设计文档
- 查找历史决策和调研 → 查询 `knowledge-base.md`

**文档格式**：每个 `.md` 文件包含 YAML frontmatter：
```yaml
---
name: task-execution
description: 任务执行协议，包括 pipeline_tree 数据结构和执行控制流程
---
```

**Claude Code 使用场景**：
```bash
# 场景1：修改任务执行逻辑前，先读取相关文档
Read .ai/docs/specs/task-execution.md

# 场景2：新增插件功能，理解插件系统设计
Read .ai/docs/specs/plugin-system.md

# 场景3：开发决策表功能
Read .ai/docs/specs/decision-engine.md
```

**重要文档索引**：见 `.ai/docs/README.md`

### 2. rules/ — 开发规范和工作流程

**用途**：定义项目的编码规范、代码审查标准、Git 工作流程等，确保 AI 生成的代码符合项目标准。

**核心规范**：

- **bkflow-coding-convention.mdc**
  - Python 代码风格（Black, Flake8）
  - Django/DRF 最佳实践
  - Model、Migration、Serializer 规范
  - 测试规范（pytest）
  - 前端 i18n 规范
  - **关键规则**：禁止手写或修改 migration 文件！

- **git-commit-convention.mdc**
  - 提交信息格式：`type(scope): description #issue`
  - 类型：feat/fix/refactor/docs/test/chore/style/perf

- **git-workflow.mdc**
  - 分支策略：feature/fix/refactor 等
  - PR 流程和审查要求

- **bkflow-review-standards.mdc**
  - 代码审查清单
  - 安全审查要点
  - 性能优化建议

**Claude Code 使用场景**：
```bash
# 场景1：AI 需要遵守的编码规范（alwaysApply: true）
# Claude Code 会自动加载 .mdc 文件中 alwaysApply 为 true 的规范

# 场景2：创建 Git commit 前查看提交规范
Read .ai/rules/git-commit-convention.mdc

# 场景3：代码审查前检查标准
Read .ai/rules/bkflow-review-standards.mdc
```

**规范格式**：`.mdc` 文件（Markdown with Context）包含 frontmatter：
```yaml
---
description: BKFlow 项目编码规范
alwaysApply: true  # AI 会始终遵守此规范
---
```

### 3. skills/ — AI 可执行的自动化技能

**用途**：定义 AI 可以自动执行的工作流程，如 TAPD 单据同步、API 文档生成、原型设计等。

**技能结构**：每个技能是一个子目录，包含：
- `SKILL.md` — 技能定义（触发条件、工作流程、输入输出）
- `reference.md` — API 文档或操作手册

**可用技能**：

1. **tapd-workitem-sync** — TAPD 工作项同步
   - **触发时机**：开发需求确认后、开始实现前
   - **功能**：检查 TAPD 是否有对应单据，无则自动创建
   - **输出**：TAPD 单据 ID

2. **api-doc-sync** — API 文档同步
   - **触发时机**：API 接口变更后
   - **功能**：同步 API 文档到 API Gateway

3. **prototype-wireframe** — 原型线框图生成
   - **触发时机**：产品需求讨论阶段
   - **功能**：根据需求描述生成 UI 原型

4. **tapd-test-request-generator** — 测试申请单生成
   - **触发时机**：功能开发完成，提测前
   - **功能**：生成 TAPD 测试申请单

**Claude Code 使用场景**：
```bash
# 场景1：开发前确保有 TAPD 单据
Skill tapd-workitem-sync

# 场景2：API 变更后同步文档
Skill api-doc-sync

# 场景3：需求讨论时生成原型
Skill prototype-wireframe
```

**技能定义格式**：
```yaml
---
name: tapd-workitem-sync
description: Use when development requirements are confirmed...
---
```

### 4. review/ — 代码审查配置

**用途**：为 GitHub Actions 的 AI Code Review 工作流提供审查规则和项目知识。

**文件说明**：

- **README.md** — 审查系统说明
- **knowledge.md** — 项目特定审查知识（架构约束、已知问题、特殊模式）
- **rules.md** — 通用审查规则（安全、性能、最佳实践）

**工作原理**：
1. PR 提交后，GitHub Actions 触发 `.github/workflows/code_review.yml`
2. 工作流读取 `.ai/review/knowledge.md` 和 `rules.md`
3. AI 模型（deepseek-v4-pro-ioa）根据规则审查代码
4. 审查结果发布到 PR 评论

**Claude Code 不直接使用此目录**，但可以参考其中的审查规则来提高代码质量。

## Claude Code 如何应用

### 初始化会话时

根据 `.claude/CLAUDE.md` 的要求，每次新会话开始时：
1. 读取 `.claude/memory/MEMORY.md` — 项目记忆索引
2. 读取 `.ai/docs/README.md` — 了解可用文档
3. 加载 `.ai/rules/*.mdc` 中 `alwaysApply: true` 的规范

### 开发过程中

**场景1：实现新功能**
```bash
# 1. 同步 TAPD 单据
Skill tapd-workitem-sync

# 2. 查阅相关设计文档
Read .ai/docs/specs/plugin-system.md

# 3. 遵守编码规范（自动加载）
# 规范：.ai/rules/bkflow-coding-convention.mdc

# 4. 实现代码
# ...

# 5. 提交代码（遵守 commit 规范）
Read .ai/rules/git-commit-convention.mdc
```

**场景2：修复 Bug**
```bash
# 1. 理解相关模块架构
Read .ai/docs/architecture/core-concepts.md

# 2. 查找历史上下文
Grep "相关关键词" .ai/docs/knowledge-base.md

# 3. 修复并测试
# ...

# 4. 代码审查（参考审查标准）
Read .ai/rules/bkflow-review-standards.mdc
```

**场景3：重构代码**
```bash
# 1. 查阅设计模式
Read .ai/docs/specs/design-patterns.md

# 2. 理解现有架构
Read .ai/docs/architecture/overview.md

# 3. 执行重构
# ...

# 4. 更新文档（如有架构变更）
# 根据 .ai/rules/docs-management.mdc 更新文档
```

### 代码审查时

**自动审查（GitHub Actions）**：
- PR 提交后自动触发
- AI 根据 `.ai/review/rules.md` 审查
- 结果自动发布到 PR

**手动审查**：
```bash
# 参考审查标准
Read .ai/rules/bkflow-review-standards.mdc
Read .ai/review/rules.md
```

## 开发测试中如何应用

### 1. 本地开发环境搭建

```bash
# 参考开发指南
Read .ai/docs/guides/dev-guide.md

# 按照文档搭建环境
# - 安装依赖
# - 配置数据库
# - 启动服务
```

### 2. 理解业务逻辑

```bash
# 理解核心概念
Read .ai/docs/architecture/core-concepts.md

# 理解任务执行流程
Read .ai/docs/specs/task-execution.md

# 理解插件系统
Read .ai/docs/specs/plugin-system.md
```

### 3. 编写测试

```bash
# 遵守测试规范
Read .ai/rules/bkflow-coding-convention.mdc
# 查看"测试规范"章节

# 编写 pytest 测试
# - 测试类：TestXxx
# - 测试方法：test_xxx
# - 每个方法有 docstring
```

### 4. 提交代码

```bash
# 遵守 commit 规范
Read .ai/rules/git-commit-convention.mdc

# 提交格式
git commit -m "feat(plugin): 新增插件加载机制 #123"
```

### 5. 发起 PR

```bash
# 遵守 Git 工作流程
Read .ai/rules/git-workflow.mdc

# PR 标题和描述规范
# - 标题：简洁概括变更
# - 描述：变更内容、测试情况、相关单据
```

## 维护和更新

### 更新文档

当项目架构或设计发生变化时，及时更新 `.ai/docs/` 中的相关文档：

```bash
# 更新架构文档
Edit .ai/docs/architecture/overview.md

# 更新设计文档
Edit .ai/docs/specs/plugin-system.md

# 更新知识库
Edit .ai/docs/knowledge-base.md
```

### 新增规范

当团队达成新的编码约定时，添加到 `.ai/rules/`：

```bash
# 新增规范文件
Write .ai/rules/new-convention.mdc
```

### 新增技能

开发新的自动化工作流时，添加到 `.ai/skills/`：

```bash
# 创建技能目录
mkdir .ai/skills/new-skill

# 编写技能定义
Write .ai/skills/new-skill/SKILL.md

# 编写参考文档
Write .ai/skills/new-skill/reference.md
```

### 更新审查规则

当需要调整代码审查标准时：

```bash
# 更新审查规则
Edit .ai/review/rules.md

# 更新项目知识
Edit .ai/review/knowledge.md
```

## 最佳实践

1. **文档先行**：实现新功能前，先查阅 `.ai/docs/specs/` 中的设计文档
2. **规范遵守**：AI 会自动加载 `alwaysApply: true` 的规范，但人工开发也应遵守
3. **技能优先**：重复性工作尽量定义为 skill，提高效率
4. **及时更新**：架构变更后及时更新文档，保持知识库同步
5. **知识沉淀**：重要决策和调研结果记录到 `knowledge-base.md`

## 相关资源

- `.claude/CLAUDE.md` — 项目全局配置和初始化指令
- `.claude/memory/` — 项目记忆系统（启动指南、技术文档、修复记录）
- `.github/workflows/` — CI/CD 工作流（包括 AI Code Review）
- `bin/` — 项目脚本（发布前检查、服务启动）

## 总结

`.ai/` 目录是 BKFlow 项目的 **AI 知识大脑**，它通过：
- **docs** 提供项目知识和设计思路
- **rules** 约束开发行为和代码质量
- **skills** 自动化重复性工作流程
- **review** 保障代码审查质量

无论是 Claude Code 还是人工开发，都应充分利用这个知识库，确保开发活动符合项目标准，减少返工和沟通成本。
