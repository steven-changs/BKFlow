# BKFlow 项目元信息

## 📋 项目基本信息

**项目名称**: BKFlow（蓝鲸流程管理平台）  
**版本**: V1.11.13  
**当前分支**: feature/flow-anti-stuck-3.11  
**主分支**: master  
**项目路径**: `D:\program\project\BAK1\BKFlow`

## 🛠️ 技术栈

### 后端
- **Python**: 3.11.10
- **Django**: 4.2.30
- **Celery**: 5.3.6
- **bamboo-pipeline**: 4.0.6 (流程引擎核心)
- **blueapps**: 4.16.rc3 (蓝鲸 PaaS SDK)
- **数据库**: MySQL 8.0
- **缓存/消息队列**: Redis 6.x

### 前端
- **Vue.js**: 2.x
- **Node.js**: v24.14.1
- **开发服务器端口**: 9007

### 运行环境
- **操作系统**: Windows 11 Pro (10.0.26200)
- **虚拟环境**: `D:\program\env\bkflow_env`

## 🏗️ 系统架构

BKFlow 是一个多模块微服务系统，包含 5 个核心服务：

| 服务 | 端口 | 模块类型 | 职责 |
|------|------|----------|------|
| **Interface** | 8000 | interface | Django 后端 API 服务 |
| **Engine** | 8001 | engine | 流程引擎服务 |
| **Frontend** | 9007 | - | Vue.js 前端开发服务器 |
| **Celery Worker** | - | engine | 异步任务队列 |
| **Celery Beat** | - | engine | 定时任务调度器 |

**依赖服务**:
- MySQL (3306)
- Redis (6379)

## 📂 核心文档导航

### 启动和运行
- [项目启动指南](../.claude/PROJECT_STARTUP.md) - 完整的服务启动流程
- [服务启动操作手册](../.claude/memory/bkflow-startup-guide.md) - 使用 /startup Skill 启动服务
- [常用命令和脚本](./08-scripts.md) - 启动脚本、数据库迁移等

### 架构和设计
- [系统架构](./01-architecture.md) - 完整的系统架构说明
- [业务领域模型](./02-domain.md) - 核心业务概念
- [技术决策日志](./04-decisions.md) - 重要的技术选型和决策
- [API 文档](./06-apis.md) - REST API 接口说明
- [数据库设计](./07-database.md) - 数据模型和表结构

### 开发和规范
- [编码规范](./10-conventions.md) - 代码风格和最佳实践
- [需求追踪](./03-requirements.md) - 功能需求和技术升级
- [变更记录](./05-changelog.md) - 版本历史和重要变更

### 问题和维护
- [问题和待办事项](./09-issues.md) - 当前问题、已解决问题和待办
- [技术文档](../.claude/memory/bkflow-technical-guide.md) - 配置、原理、问题排查

### 记忆和历史
- [项目记忆索引](../.claude/memory/MEMORY.md) - 所有项目记忆文件的索引
- [会话记录目录](../sessions/) - 历史会话和工作记录

## 🎯 快速入口

### 我要启动服务
```powershell
# 使用 Skill 启动（推荐）
/startup all

# 或手动启动
.\scripts\start-interface.ps1
.\scripts\start-engine.ps1
.\scripts\start-frontend.ps1
.\scripts\test-celery-worker.ps1
.\scripts\test-celery-beat.ps1
```

→ 详见 [服务启动操作手册](../.claude/memory/bkflow-startup-guide.md)

### 我要排查问题
1. 查看 [当前问题列表](./09-issues.md)
2. 查看 [技术文档](../.claude/memory/bkflow-technical-guide.md)
3. 查看对应问题的详细文档（`.claude/issue/` 目录）

### 我要了解某个功能
1. 查看 [业务领域模型](./02-domain.md) - 理解业务概念
2. 查看 [API 文档](./06-apis.md) - 了解接口
3. 阅读源代码 - `bkflow/` 目录下的对应模块

### 我要实施新需求
1. 查看 [需求追踪](./03-requirements.md) - 确认需求状态
2. 查看 [技术决策日志](./04-decisions.md) - 了解相关技术选型
3. 查看 [编码规范](./10-conventions.md) - 遵循代码规范
4. 实施后更新 [变更记录](./05-changelog.md)

## 📊 项目状态

### 当前主要工作
- ✅ Python 3.11 升级（95% 完成）
- ✅ Django 3.2 → 4.2 升级（已完成）
- ✅ bamboo-pipeline 4.0 升级（已完成）
- 🔄 KMS 密钥管理集成（等待 PaaS 框架）
- 🔄 流程防卡死优化（feature/flow-anti-stuck-3.11 分支）

### 关键配置
- **Celery Broker**: Redis (不是 RabbitMQ) ⚠️
- **Celery Worker 池**: gevent -c 100 (不是 eventlet) ⚠️
- **本地开发**: 使用 `local_settings.py` 禁用登录验证

## 🔗 外部资源

- **部署平台**: 蓝鲸 PaaS 开发者中心
- **部署格式**: S-mart 包
- **监控**: (待补充)
- **日志**: (待补充)

## 📝 文档维护

- **最后更新**: 2024-12 (初始化)
- **维护方式**: 每次会话结束使用 `/session-archive` 更新
- **文档位置**: `.codecc/_context/` (索引层) + `.claude/` (详细文档)

---

**导航**: [架构](./01-architecture.md) | [领域模型](./02-domain.md) | [需求](./03-requirements.md) | [决策](./04-decisions.md) | [变更](./05-changelog.md)
