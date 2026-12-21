# Requirements Documentation

> BKFlow 需求原始文档目录

---

## 📂 目录结构

```
requirements/
├── features/         # 功能需求
├── bugs/            # 缺陷修复
├── questions/       # 技术问题
├── research/        # 技术调研
└── README.md        # 本文档
```

---

## 🎯 目录说明

### features/ - 功能需求
**用途**: 存放功能需求的详细文档

**文档结构**:
```
features/
├── FEAT-001-user-preference/
│   ├── requirement.md       # 需求描述
│   ├── design.md           # 设计方案
│   ├── implementation.md   # 实施记录
│   └── test-cases.md       # 测试用例
└── FEAT-002-kms-integration/
    └── ...
```

**命名规范**: `FEAT-XXX-简短描述`

**当前状态**: 📝 待补充（可从 `owner/需求/` 迁移）

### bugs/ - 缺陷修复
**用途**: 记录 Bug 修复过程

**文档结构**:
```
bugs/
├── BUG-001-celery-broker/
│   ├── issue.md           # 问题描述
│   ├── investigation.md   # 问题调查
│   ├── solution.md        # 解决方案
│   └── verification.md    # 验证测试
└── ...
```

**命名规范**: `BUG-XXX-简短描述`

**当前状态**: 📝 待补充（可从 `.claude/issue/` 整理）

### questions/ - 技术问题
**用途**: 记录技术问题和答案

**文档结构**:
```
questions/
├── Q001-why-use-redis-over-rabbitmq.md
├── Q002-how-to-debug-celery-tasks.md
└── ...
```

**格式**:
```markdown
# Q-XXX: [问题标题]

## 问题
[具体问题描述]

## 回答
[解答]

## 参考资料
- [链接1]
- [链接2]

## 相关讨论
- [会话记录或 issue 链接]
```

**当前状态**: 📝 待补充

### research/ - 技术调研
**用途**: 技术选型和调研报告

**文档结构**:
```
research/
├── python-3.11-migration/
│   ├── overview.md        # 调研概述
│   ├── compatibility.md   # 兼容性分析
│   ├── performance.md     # 性能对比
│   └── conclusion.md      # 结论建议
└── kms-integration/
    └── ...
```

**当前状态**: 📝 待补充

---

## 📝 文档编写指南

### 功能需求模板

**requirement.md**:
```markdown
# FEAT-XXX: [功能名称]

## 需求背景
[为什么要做这个功能]

## 目标用户
[谁会使用这个功能]

## 功能描述
[详细的功能说明]

## 验收标准
- [ ] 标准1
- [ ] 标准2

## 非功能性需求
- 性能要求
- 安全要求
- 可用性要求

## 优先级
P0 / P1 / P2 / P3

## 预估工作量
[天数]

## 相关资源
- 设计稿
- 原型图
- 参考文档
```

### Bug 修复模板

**issue.md**:
```markdown
# BUG-XXX: [Bug 标题]

## 问题描述
[详细描述问题]

## 复现步骤
1. 步骤1
2. 步骤2
3. 出现问题

## 预期行为
[应该怎样]

## 实际行为
[实际发生了什么]

## 环境信息
- 操作系统: 
- Python 版本:
- 相关依赖版本:

## 影响范围
- 影响的功能
- 影响的用户

## 优先级
P0 / P1 / P2 / P3
```

---

## 🔄 与其他文档的关系

### 关系图
```
_context/03-requirements.md (需求概要)
    ↓ 链接到
requirements/ (需求详细文档)
    ├── features/
    ├── bugs/
    ├── questions/
    └── research/
    ↓ 引用
owner/需求/ (历史需求文档)
.claude/issue/ (问题详细文档)
```

### 工作流

#### 新功能开发
1. 在 `requirements/features/` 创建需求文档
2. 编写 requirement.md, design.md
3. 开发实施
4. 记录 implementation.md
5. 更新 `_context/03-requirements.md` 状态

#### Bug 修复
1. 在 `requirements/bugs/` 创建 Bug 目录
2. 记录 issue.md, investigation.md
3. 实施修复
4. 记录 solution.md, verification.md
5. 更新 `_context/09-issues.md` 状态

#### 技术调研
1. 在 `requirements/research/` 创建调研目录
2. 编写调研报告
3. 做出技术决策
4. 在 `_context/04-decisions.md` 记录 ADR

---

## 🗂️ 与现有文档的整合

### owner/需求/ 目录
**位置**: `../../owner/需求/`

**内容**: 历史需求文档（27个目录）

**整合策略**:
- **保留**: `owner/需求/` 目录保持不变
- **索引**: 在 `_context/03-requirements.md` 中建立链接
- **新需求**: 新的需求文档创建在 `requirements/features/`

### .claude/issue/ 目录
**位置**: `../.claude/issue/`

**内容**: 问题详细文档（9个）

**整合策略**:
- **保留**: `.claude/issue/` 目录保持不变
- **索引**: 在 `_context/09-issues.md` 中建立链接
- **新问题**: 新的问题可以选择性地在 `requirements/bugs/` 创建

---

## 📊 当前状态

**已有内容**:
- ✅ 目录结构已创建
- ✅ `_context/03-requirements.md` - 需求概要

**现有详细文档**:
- ✅ `owner/需求/` - 27个历史需求目录
- ✅ `.claude/issue/` - 9个问题文档

**待补充内容**:
- [ ] features/ - 新功能需求文档
- [ ] bugs/ - Bug 修复记录
- [ ] questions/ - 技术问答
- [ ] research/ - 技术调研报告

**建议优先级**:
1. P1: 将当前进行中的需求（Python 3.11 升级、KMS 集成）补充到 features/
2. P2: 将最近解决的问题整理到 bugs/
3. P3: 逐步补充技术问答和调研报告

---

## 🚀 快速开始

### 创建新需求文档

```bash
# 1. 创建功能需求
mkdir -p requirements/features/FEAT-003-my-feature
cd requirements/features/FEAT-003-my-feature
touch requirement.md design.md implementation.md test-cases.md

# 2. 编辑需求文档
# ...

# 3. 更新 _context/03-requirements.md
# 添加需求到进行中列表
```

### 创建 Bug 记录

```bash
# 1. 创建 Bug 目录
mkdir -p requirements/bugs/BUG-001-issue-name
cd requirements/bugs/BUG-001-issue-name
touch issue.md investigation.md solution.md verification.md

# 2. 记录问题和解决过程
# ...

# 3. 更新 _context/09-issues.md
# 标记问题为已解决
```

---

## 💡 最佳实践

### ✅ 应该做
- 每个需求/Bug 独立目录
- 使用统一的命名规范
- 记录完整的过程（背景、方案、实施、验证）
- 及时更新状态到 _context

### ❌ 不应该做
- 在多个地方重复记录同一个需求
- 遗漏关键信息（如影响范围、优先级）
- 只记录结果不记录过程
- 让文档过时

---

**快速导航**: [返回 .codecc](..) | [查看核心文档](../_context/) | [查看历史需求](../../owner/需求/)
