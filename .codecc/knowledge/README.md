# Knowledge Base

> BKFlow 知识积累和经验沉淀

---

## 📂 目录结构

```
knowledge/
├── lessons/          # 经验教训
├── patterns/         # 设计模式和最佳实践
├── resources/        # 参考资料和学习资源
└── README.md         # 本文档
```

---

## 🎯 目录说明

### lessons/ - 经验教训
**用途**: 记录开发过程中的经验教训和踩过的坑

**文档格式**:
```
lessons/
├── 001-celery-eventlet-windows-issue.md
├── 002-django-choices-migration.md
├── 003-mysql-connection-leak.md
└── template.md
```

**模板结构**:
```markdown
# Lesson: [标题]

**日期**: YYYY-MM-DD  
**标签**: #celery #windows #bug  
**相关人员**: [姓名]

## 问题描述
[遇到了什么问题]

## 根本原因
[为什么会出现这个问题]

## 解决方案
[最终如何解决]

## 经验教训
[学到了什么，如何避免]

## 相关资料
- [链接或文档]
```

**当前状态**: 📝 待补充

---

### patterns/ - 设计模式和最佳实践
**用途**: 记录项目中使用的设计模式和最佳实践

**建议文档**:
```
patterns/
├── django-model-design.md          # Django Model 设计模式
├── celery-task-patterns.md         # Celery 任务模式
├── api-error-handling.md           # API 错误处理模式
├── database-query-optimization.md  # 数据库查询优化
└── frontend-component-patterns.md  # 前端组件模式
```

**文档结构**:
```markdown
# [模式名称]

## 适用场景
[什么情况下使用这个模式]

## 问题
[要解决什么问题]

## 解决方案
[模式的核心思想]

## 代码示例

### 不好的做法
```python
# Bad
...
```

### 推荐的做法
```python
# Good
...
```

## 优点
- ...

## 缺点
- ...

## 在项目中的应用
[具体在哪里使用了这个模式]

## 参考资料
- [链接]
```

**当前状态**: 📝 待补充

---

### resources/ - 参考资料
**用途**: 收集和整理有用的学习资源

**建议分类**:
```
resources/
├── django/
│   ├── official-docs.md
│   └── tutorials.md
├── celery/
│   ├── best-practices.md
│   └── troubleshooting.md
├── vue/
│   ├── component-library.md
│   └── state-management.md
├── tools/
│   ├── git.md
│   └── docker.md
└── books.md
```

**文档格式**:
```markdown
# [主题] 资源

## 官方文档
- [链接] - 描述

## 教程
- [链接] - 描述

## 博客文章
- [链接] - 描述

## 视频
- [链接] - 描述

## 书籍
- [书名] - 作者 - 描述
```

**当前状态**: 📝 待补充

---

## 🔄 与其他文档的关系

### 知识流转
```
开发过程中遇到问题
    ↓
记录到 .claude/issue/ (问题详情)
    ↓
解决后更新 _context/09-issues.md (问题状态)
    ↓
提炼经验教训到 knowledge/lessons/
    ↓
如发现通用模式，记录到 knowledge/patterns/
```

### 文档关联
```
knowledge/
    ├── lessons/ ────→ 引用自 _context/09-issues.md
    ├── patterns/ ───→ 应用到 _context/10-conventions.md
    └── resources/ ──→ 补充 _context/01-architecture.md 技术选型
```

---

## 📝 推荐工作流

### 记录经验教训
1. **问题发生时**
   - 在 `.claude/issue/` 记录问题详情
   - 在 `_context/09-issues.md` 跟踪状态

2. **问题解决后**
   - 更新 `_context/09-issues.md` 标记为已解决
   - 在 `knowledge/lessons/` 创建经验教训文档
   - 使用 `/session-archive` 归档会话

3. **定期回顾**
   - 每月回顾 lessons/
   - 识别重复出现的模式
   - 提炼到 patterns/

### 积累设计模式
1. **发现模式时**
   - 代码 review 时识别好的实践
   - 在 `knowledge/patterns/` 创建文档

2. **应用模式**
   - 在新代码中应用
   - 在 code review 时推荐

3. **更新规范**
   - 将成熟的模式写入 `_context/10-conventions.md`

### 整理学习资源
1. **发现资源时**
   - 添加到 `knowledge/resources/` 对应分类

2. **学习新技术时**
   - 参考 resources/
   - 学习后补充笔记

3. **技术选型时**
   - 查阅 resources/ 中的资料
   - 记录决策到 `_context/04-decisions.md`

---

## 💡 内容建议

### 优先补充的经验教训
基于 BKFlow 现有问题，建议优先记录：

1. **Celery Worker 配置问题**
   - eventlet vs gevent 在 Windows 上的问题
   - Broker URL 配置错误的排查
   - 文件：`lessons/001-celery-worker-windows.md`

2. **Django 升级兼容性**
   - choices 字段语法变更
   - 中间件顺序问题
   - 文件：`lessons/002-django-4-migration.md`

3. **本地开发环境优化**
   - MySQL 连接泄漏
   - 频繁 API 调用优化
   - 文件：`lessons/003-local-dev-optimization.md`

### 推荐的设计模式
基于 BKFlow 架构，建议记录：

1. **Django 最佳实践**
   - Model 设计模式
   - ORM 查询优化
   - API 设计模式
   - 文件：`patterns/django-best-practices.md`

2. **Celery 任务模式**
   - 异步任务设计
   - 错误处理和重试
   - 任务监控
   - 文件：`patterns/celery-task-patterns.md`

3. **前后端协作模式**
   - API 版本管理
   - 错误码规范
   - 数据格式约定
   - 文件：`patterns/api-collaboration.md`

---

## 🔍 使用场景

### 场景 1: 遇到类似问题
```
1. 搜索 knowledge/lessons/ 是否有类似问题
2. 查看解决方案和经验教训
3. 应用到当前问题
4. 如是新问题，记录新的 lesson
```

### 场景 2: 代码 Review
```
1. 发现好的实践 → 记录到 patterns/
2. 发现反模式 → 在 lessons/ 中说明为什么不好
3. 推荐改进方案
```

### 场景 3: 技术选型
```
1. 查阅 resources/ 相关资料
2. 参考 patterns/ 中的最佳实践
3. 查看 lessons/ 中的历史问题
4. 做出决策并记录 ADR
```

---

## 📊 当前状态

**已有基础**:
- ✅ `.claude/issue/` - 9个问题文档（可提炼为 lessons）
- ✅ `.claude/memory/` - 12个记忆文件（包含经验）
- ✅ 目录结构已创建

**待补充内容**:
- [ ] lessons/ - 从已解决的问题中提炼
- [ ] patterns/ - 记录项目中的设计模式
- [ ] resources/ - 整理学习资源

**建议优先级**:
1. P1: 从最近解决的 5 个问题中提炼 lessons
2. P2: 记录 Django 和 Celery 的最佳实践到 patterns
3. P3: 逐步补充 resources

---

## 🚀 快速开始

### 创建经验教训

```bash
# 1. 创建新的 lesson
cd .codecc/knowledge/lessons
cp template.md 004-my-lesson.md

# 2. 编辑 lesson
# 填写问题、原因、解决方案、经验教训

# 3. 标记为已记录
# 在 _context/09-issues.md 中添加链接到这个 lesson
```

### 记录设计模式

```bash
# 1. 创建模式文档
cd .codecc/knowledge/patterns
touch django-model-design.md

# 2. 编写模式文档
# 场景、问题、解决方案、示例代码

# 3. 应用到项目
# 在代码中实践，在 code review 中推荐
```

---

## 💡 最佳实践

### ✅ 应该做
- 问题解决后及时记录 lesson
- 用实际代码示例说明模式
- 定期回顾和更新
- 分享给团队成员

### ❌ 不应该做
- 记录过于琐碎的问题
- 复制粘贴大段代码而不解释
- 让文档过时
- 只记录不应用

---

**快速导航**: [返回 .codecc](..) | [查看核心文档](../_context/) | [查看问题列表](../_context/09-issues.md)
