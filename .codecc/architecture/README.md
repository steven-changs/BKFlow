# Architecture Documentation

> BKFlow 架构详细设计文档

---

## 📂 目录结构

```
architecture/
├── overview/          # 架构概览
├── modules/           # 模块设计
├── diagrams/          # 架构图表
├── adr/              # 架构决策记录 (Architecture Decision Records)
└── README.md         # 本文档
```

---

## 🎯 目录说明

### overview/ - 架构概览
**用途**: 存放系统整体架构文档

**建议文档**:
- `system-overview.md` - 系统总体架构
- `tech-stack.md` - 技术栈详解
- `deployment.md` - 部署架构
- `integration.md` - 外部系统集成

**当前状态**: 📝 待补充

### modules/ - 模块设计
**用途**: 每个核心模块的详细设计文档

**建议结构**:
```
modules/
├── interface/        # Interface 服务模块
├── engine/          # Engine 服务模块
├── frontend/        # Frontend 模块
├── celery/          # Celery Worker/Beat 模块
└── pipeline/        # bamboo-pipeline 集成
```

**每个模块包含**:
- `README.md` - 模块概述
- `design.md` - 设计文档
- `api.md` - 接口定义
- `sequence-diagrams.md` - 时序图

**当前状态**: 📝 待补充

### diagrams/ - 架构图表
**用途**: 存放各类架构图

**建议文档**:
- `system-architecture.svg/png` - 系统架构图
- `data-flow.svg/png` - 数据流图
- `deployment.svg/png` - 部署图
- `er-diagram.svg/png` - 实体关系图

**工具推荐**:
- [draw.io](https://app.diagrams.net/)
- [PlantUML](https://plantuml.com/)
- [Mermaid](https://mermaid.js.org/)

**当前状态**: 📝 待补充

### adr/ - 架构决策记录
**用途**: 记录重要的架构决策（详细版）

**格式**: ADR (Architecture Decision Record)

**文件命名**:
```
adr/
├── 001-use-redis-as-broker.md
├── 002-use-gevent-worker-pool.md
├── 003-disable-login-in-local.md
└── template.md
```

**与 _context/04-decisions.md 的区别**:
- `_context/04-decisions.md`: 简要记录，便于快速查阅
- `adr/`: 详细记录，包含背景、备选方案、详细分析

**当前状态**: 📝 待补充（可将 04-decisions.md 中的内容扩展到这里）

---

## 📝 文档编写指南

### ADR 模板

参考 `adr/template.md`:

```markdown
# ADR-XXX: [决策标题]

**状态**: 提议中 | 已接受 | 已弃用 | 已替代  
**日期**: YYYY-MM-DD  
**决策者**: [姓名/团队]  
**相关人员**: [相关方]

## 背景

[描述需要做决策的问题和上下文]

## 决策

[描述我们选择的方案]

## 备选方案

### 方案 A
[描述]
**优点**: ...
**缺点**: ...

### 方案 B
[描述]
**优点**: ...
**缺点**: ...

## 决策理由

[为什么选择这个方案而不是其他方案]

## 后果

### 正面影响
- ...

### 负面影响
- ...

### 风险
- ...

## 参考资料
- [链接1]
- [链接2]
```

### 模块设计文档模板

```markdown
# [模块名称] 设计文档

## 概述
[模块简介]

## 职责
[模块负责的功能]

## 架构

### 分层结构
[描述模块内部分层]

### 核心组件
[关键组件说明]

## 接口定义

### 对外接口
[API 端点或调用接口]

### 依赖接口
[依赖的其他模块接口]

## 数据模型
[核心数据结构]

## 流程设计

### 主要流程
[关键业务流程]

### 异常处理
[错误处理机制]

## 性能考虑
[性能优化点]

## 安全考虑
[安全相关设计]

## 测试策略
[如何测试这个模块]
```

---

## 🔗 与其他文档的关系

### 与 _context 的关系
```
_context/01-architecture.md (概要)
    ↓ 链接到
architecture/ (详细设计)
    ├── overview/
    ├── modules/
    └── diagrams/
```

### 推荐工作流

1. **架构设计阶段**
   - 在 `architecture/overview/` 编写整体设计
   - 在 `architecture/modules/` 编写模块设计
   - 在 `architecture/diagrams/` 绘制架构图
   - 记录 ADR 到 `architecture/adr/`

2. **实施阶段**
   - 更新 `_context/01-architecture.md` 概要
   - 代码实现
   - 补充模块设计文档

3. **维护阶段**
   - 架构变更时更新对应文档
   - 新增 ADR 记录重要决策
   - 定期审查和更新图表

---

## 📚 参考资源

### 架构文档资源
- [C4 Model](https://c4model.com/) - 架构图标准
- [Arc42](https://arc42.org/) - 架构文档模板
- [ADR](https://adr.github.io/) - 架构决策记录

### 绘图工具
- [draw.io](https://app.diagrams.net/) - 在线绘图
- [PlantUML](https://plantuml.com/) - 文本描述绘图
- [Mermaid](https://mermaid.js.org/) - Markdown 中的图表

---

## 🚀 快速开始

### 新建架构文档

```bash
# 1. 创建模块设计文档
mkdir -p architecture/modules/my-module
cp architecture/templates/module-design.md architecture/modules/my-module/README.md

# 2. 创建 ADR
cp architecture/adr/template.md architecture/adr/004-my-decision.md

# 3. 编辑文档
# ...

# 4. 更新 _context/01-architecture.md 概要
```

### 导出架构图

```bash
# 使用 PlantUML 导出
plantuml architecture/diagrams/*.puml

# 使用 Mermaid CLI 导出
mmdc -i architecture/diagrams/system.mmd -o architecture/diagrams/system.png
```

---

## 📊 当前状态

**已有内容**:
- ✅ `_context/01-architecture.md` - 架构概要
- ✅ 目录结构已创建

**待补充内容**:
- [ ] overview/ - 系统整体架构
- [ ] modules/ - 各模块详细设计
- [ ] diagrams/ - 架构图表
- [ ] adr/ - 详细 ADR（可从 _context/04-decisions.md 扩展）

**优先级**:
1. P1: 补充核心模块设计（Interface, Engine, Celery）
2. P2: 绘制系统架构图
3. P3: 扩展 ADR 详细文档

---

**快速导航**: [返回 .codecc](..) | [查看核心文档](../_context/)
