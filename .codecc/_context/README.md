# .codecc Context Documentation

> 核心上下文文档 - 项目知识库的索引层

---

## 📖 什么是 _context 目录？

这是 BKFlow 项目的**核心知识索引层**，包含11个精简的核心文档。每个文档都是一个入口点，通过链接指向详细文档，避免重复维护。

**设计理念**:
- **索引层**: 提供概览和快速导航
- **链接层**: 指向详细文档（`.claude/`, `owner/`, 代码）
- **最小维护**: 避免内容重复，通过链接保持同步

---

## 🎯 阅读顺序建议

### 首次接触项目（15分钟快速了解）
1. [00-manifest.md](./00-manifest.md) - 项目基本信息和技术栈 (3分钟)
2. [01-architecture.md](./01-architecture.md) - 系统架构概览 (5分钟)
3. [08-scripts.md](./08-scripts.md) - 如何启动服务 (3分钟)
4. [09-issues.md](./09-issues.md) - 当前已知问题 (4分钟)

### 功能开发（深入了解）
1. [02-domain.md](./02-domain.md) - 业务领域模型
2. [03-requirements.md](./03-requirements.md) - 当前需求状态
3. [06-apis.md](./06-apis.md) - API 接口文档
4. [07-database.md](./07-database.md) - 数据库设计
5. [10-conventions.md](./10-conventions.md) - 编码规范

### 问题排查（故障诊断）
1. [09-issues.md](./09-issues.md) - 已知问题列表
2. [04-decisions.md](./04-decisions.md) - 技术决策背景
3. [05-changelog.md](./05-changelog.md) - 变更历史
4. 详细文档：`.claude/issue/` 下的问题文档

---

## 📚 文档清单

| 文档 | 用途 | 更新频率 | 大小 |
|------|------|----------|------|
| [00-manifest.md](./00-manifest.md) | 项目元信息和导航 | 重大变更时 | ~5KB |
| [01-architecture.md](./01-architecture.md) | 系统架构 | 架构变更时 | ~12KB |
| [02-domain.md](./02-domain.md) | 业务领域模型 | 业务模型变化时 | ~7KB |
| [03-requirements.md](./03-requirements.md) | 需求追踪 | 每个需求变更 | ~6KB |
| [04-decisions.md](./04-decisions.md) | 技术决策日志 | 重大技术决策时 | ~9KB |
| [05-changelog.md](./05-changelog.md) | 变更记录 | 每次重要变更 | ~7KB |
| [06-apis.md](./06-apis.md) | API 文档概览 | API 变更时 | ~8KB |
| [07-database.md](./07-database.md) | 数据库设计 | 数据模型变更时 | ~10KB |
| [08-scripts.md](./08-scripts.md) | 常用命令和脚本 | 脚本变更时 | ~9KB |
| [09-issues.md](./09-issues.md) | 问题和待办事项 | 问题状态变化时 | ~6KB |
| [10-conventions.md](./10-conventions.md) | 编码规范 | 规范变更时 | ~13KB |

**总计**: 11 个文档，约 92KB

---

## 🔍 使用场景

### 场景 1: 新成员加入
```
1. 阅读 00-manifest.md 了解项目概况
2. 阅读 01-architecture.md 理解系统架构
3. 阅读 08-scripts.md 启动本地环境
4. 阅读 10-conventions.md 学习编码规范
```

### 场景 2: 开发新功能
```
1. 阅读 03-requirements.md 确认需求状态
2. 阅读 02-domain.md 理解业务模型
3. 阅读 06-apis.md 和 07-database.md 了解现有接口和数据结构
4. 开发完成后更新 05-changelog.md
```

### 场景 3: 问题排查
```
1. 查看 09-issues.md 是否是已知问题
2. 查看 04-decisions.md 了解相关技术决策
3. 查看 .claude/issue/ 下的详细问题文档
4. 解决后更新 09-issues.md
```

### 场景 4: 技术决策
```
1. 在 04-decisions.md 中记录新的 ADR (Architecture Decision Record)
2. 更新相关的架构文档（01-architecture.md）
3. 如影响 API 或数据库，同步更新 06-apis.md 或 07-database.md
```

---

## 🗂️ 原始文档索引

### .claude/ 目录（详细文档）
```
.claude/
├── memory/                    # 项目记忆文件（12个）
│   ├── MEMORY.md             # 记忆索引
│   ├── bkflow-startup-guide.md
│   ├── bkflow-technical-guide.md
│   ├── bkflow-celery-worker-fix.md
│   ├── blueking-paas-saas-architecture.md
│   └── ...
├── issue/                     # 问题详细文档（9+个）
│   ├── celery/
│   ├── django-compatibility/
│   ├── kms/
│   ├── login-auth/
│   └── environment/
├── skills/                    # 项目级技能（17个）
├── PROJECT_STARTUP.md         # 项目启动指南
└── SESSION_HANDOVER.md        # 会话交接文档
```

### owner/ 目录（需求和问题）
```
owner/
├── 需求/                      # 需求详细文档（27个目录）
│   ├── 1、记住用户所选的项目/
│   ├── 2、支持收藏项目/
│   ├── 7、python升级到3.11/
│   └── 8、KMS/
└── 问题处理/                  # 问题处理记录
```

### .codecc/ 其他目录
```
.codecc/
├── architecture/              # 架构详细设计（待补充）
├── sessions/                  # 会话记录（自动生成）
├── knowledge/                 # 知识积累
├── scripts/                   # 自动化脚本
├── assets/                    # 资源文件
└── backup/                    # 备份文件
```

---

## 🔄 文档维护指南

### 更新时机

**每次会话结束时** (使用 `/session-archive`):
- 自动更新 05-changelog.md
- 自动更新 09-issues.md
- 创建会话记录到 sessions/

**功能开发完成时**:
- 更新 03-requirements.md 需求状态
- 更新 05-changelog.md 记录变更
- 如有 API 变更，更新 06-apis.md

**技术决策时**:
- 在 04-decisions.md 添加新的 ADR
- 如影响架构，更新 01-architecture.md

**问题解决时**:
- 更新 09-issues.md 标记问题为已解决
- 如有经验教训，添加到 ../knowledge/lessons/

### 更新原则

1. **_context 文档只记录概要**
   - 保持简洁，每个文档不超过 15KB
   - 使用链接指向详细文档
   - 避免重复内容

2. **详细内容放在原始位置**
   - 问题详情 → `.claude/issue/`
   - 需求详情 → `owner/需求/` 或 `.codecc/requirements/`
   - 会话记录 → `.codecc/sessions/`

3. **链接而非复制**
   - 使用相对路径链接
   - 保持文档同步
   - 减少维护负担

---

## 🤖 AI 技能集成

### 可用技能

#### /context-load
**功能**: 加载项目上下文到会话

**使用时机**:
- 新会话开始
- 切换到不同的开发任务
- 需要完整项目背景

**加载内容**:
- 11 个核心 _context 文档
- 项目元信息、架构、领域模型
- 当前需求、问题、技术决策

#### /session-archive
**功能**: 归档会话成果，更新项目文档

**使用时机**:
- 完成一个开发任务
- 解决一个技术问题
- 需要记录重要决策

**归档内容**:
- 创建会话记录（sessions/YYYY-MM/DD-主题.md）
- 更新相关 _context 文档
- 记录变更和决策

---

## 📏 文档规范

### Markdown 格式
- 使用 ATX 样式标题（`#` 而非下划线）
- 代码块指定语言
- 使用相对路径链接
- 表格对齐

### Frontmatter（可选）
```yaml
---
last_updated: 2024-12-02
status: active
sources:
  - .claude/memory/bkflow-technical-guide.md
  - owner/需求/7、python升级到3.11/
---
```

### 链接规范
```markdown
# 链接到 _context 内部文档
[系统架构](./01-architecture.md)

# 链接到详细文档
[启动指南](../.claude/memory/bkflow-startup-guide.md)

# 链接到需求文档
[Python 升级详情](../../owner/需求/7、python升级到3.11/)

# 链接到问题文档
[Celery 问题](../.claude/issue/celery/CELERY_WORKER_SOLUTION.md)
```

---

## 🔗 相关资源

### 全局技能位置
- `~/.claude/skills/context-load/` - 上下文加载技能
- `~/.claude/skills/session-archive/` - 会话归档技能

### 参考项目
- `D:\program\project\sops-bak\bk-sops\.codecc\` - 参考架构

### 官方文档
- [Markdown Guide](https://www.markdownguide.org/)
- [Architecture Decision Records](https://adr.github.io/)

---

## 💡 最佳实践

### ✅ 应该做
- 保持 _context 文档简洁
- 使用链接指向详细文档
- 定期使用 `/session-archive` 更新
- 新增重要决策时更新 ADR

### ❌ 不应该做
- 在 _context 中复制详细内容
- 让文档过时（超过 1 个月未更新）
- 删除详细文档（只在 _context 做索引）
- 硬编码绝对路径

---

## 📊 文档统计

**_context 文档**: 11 个  
**详细文档**: 48+ 个  
**总覆盖**: 59+ 个文档  
**最后更新**: 2024-12

---

**快速导航**: [返回项目根目录](../../) | [查看初始化报告](../INITIALIZATION_REPORT.md)
