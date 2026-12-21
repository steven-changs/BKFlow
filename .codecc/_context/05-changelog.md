# BKFlow 变更记录

> 记录项目的重要变更、版本历史和影响

---

## 2024-12 - 知识管理体系初始化

**类型**: 项目管理  
**影响范围**: 文档结构

### 新增 (Added)
- ✅ 创建 `.codecc/_context/` 目录结构
- ✅ 10 个核心上下文文档
  - 00-manifest.md - 项目元信息
  - 01-architecture.md - 系统架构
  - 02-domain.md - 业务领域模型
  - 03-requirements.md - 需求追踪
  - 04-decisions.md - 技术决策日志
  - 05-changelog.md - 变更记录
  - 06-apis.md - API 文档
  - 07-database.md - 数据库设计
  - 08-scripts.md - 常用命令
  - 09-issues.md - 问题和待办事项
  - 10-conventions.md - 编码规范
- ✅ 创建 `.codecc/sessions/` 会话记录目录
- ✅ 创建 `.codecc/requirements/` 需求文档目录

### 目的 (Why)
- 建立标准化的知识管理体系
- 支持 `/context-load` 和 `/session-archive` 技能
- 整合现有文档到统一索引层

### 影响 (Impact)
- ✅ 现有文档结构保持不变（`.claude/`, `owner/`）
- ✅ 新增索引层指向详细文档
- ✅ 支持跨会话的上下文加载

---

## 2024-11 - Python 3.11 升级（进行中）

**类型**: 技术升级  
**影响范围**: 全局  
**状态**: 🔄 95% 完成

### 修改 (Changed)
- ✅ Python 3.9.12 → 3.11.10
- ✅ Django 3.2.25 → 4.2.30
- ✅ Celery 5.2.3 → 5.3.6
- ✅ bamboo-pipeline 3.29.11rc1 → 4.0.6
- ✅ blueapps 升级到 4.16.rc3
- ✅ billiard 4.2.1 (保持)
- ✅ kombu 5.3.7 (保持)
- ✅ Django REST Framework 3.15.2
- ✅ django-celery-beat 2.7.0

### 修复 (Fixed)
- ✅ Django choices 字段兼容性问题
- ✅ Celery Worker 在 Python 3.11 下的启动问题
- ✅ 依赖包版本冲突

### 文件清单
```
requirements.txt           # 依赖版本升级
config/dev.py             # Celery Broker 改为 Redis
scripts/*.ps1             # 启动脚本更新
bkflow/*/models.py        # choices 字段修复
```

### 目的 (Why)
- Python 3.9 将于 2025-10 停止维护
- 升级到 LTS 版本确保长期支持
- 性能提升 10-25%
- 新特性支持（类型提示、性能优化等）

### 影响 (Impact)
- ⚠️ 需要完整功能验证测试
- ⚠️ 部分依赖包 API 有变化
- ⚠️ 本地开发和生产环境都需要更新 Python 版本

### 相关文档
- `owner/需求/7、python升级到3.11/`
- `.claude/issue/django-compatibility/`

---

## 2024-10 - 本地开发环境优化

**类型**: 开发体验优化  
**影响范围**: 本地开发环境

### 新增 (Added)
- ✅ `local_settings.py` - 本地开发配置
- ✅ `DisableLoginMiddleware` - 禁用登录验证
- ✅ `FakeUser` - 模拟用户对象

### 修改 (Changed)
- ✅ 中间件顺序调整
- ✅ 禁用 CSRF 保护（仅本地）
- ✅ 禁用外部 API 调用（bk-login userinfo）
- ✅ 固定时区为 Asia/Shanghai

### 修复 (Fixed)
- ✅ MySQL "Too many connections" 错误
- ✅ 频繁的 302 重定向请求
- ✅ 数据库连接泄漏

### 目的 (Why)
- 避免数据库连接泄漏
- 无需外部登录服务依赖
- 提升本地开发效率

### 影响 (Impact)
- ✅ 本地启动速度提升
- ✅ 无需配置外部服务
- ⚠️ `local_settings.py` 不提交 Git
- ⚠️ 仅用于本地开发

### 相关文档
- `owner/问题处理/本地开发环境频繁API调用和数据库连接问题.md`
- `.claude/issue/login-auth/`

---

## 2024-10 - 环境变量管理优化

**类型**: 配置管理优化  
**影响范围**: 启动脚本

### 新增 (Added)
- ✅ `.env.common` - 通用环境变量
- ✅ `.env.interface` - Interface 服务配置
- ✅ `.env.engine` - Engine 服务配置
- ✅ `.env.celery_worker` - Celery Worker 配置
- ✅ `.env.celery_beat` - Celery Beat 配置

### 修改 (Changed)
- ✅ 启动脚本改为从 .env 文件加载配置
- ✅ 移除硬编码的环境变量

### 目的 (Why)
- 集中管理环境变量
- 易于修改和维护
- 符合 12-factor app 原则

### 影响 (Impact)
- ✅ 启动脚本更简洁
- ✅ 配置更改无需修改脚本
- ⚠️ .env 文件不提交 Git

### 相关文档
- `.claude/issue/environment/环境变量解析完整方案.md`

---

## 2024-09 - Celery Worker 配置修复

**类型**: Bug 修复  
**影响范围**: Celery Worker

### 修复 (Fixed)
- ✅ Broker 从 RabbitMQ 改为 Redis
- ✅ Worker 池从 eventlet 改为 gevent
- ✅ 添加并发数配置 `-c 100`
- ✅ 添加队列配置 `-Q celery,default,pipeline,...`

### 修改 (Changed)
```python
# config/dev.py
- BROKER_URL = "amqp://guest:guest@localhost:5672/"
+ BROKER_URL = "redis://localhost:6379/0"
```

```powershell
# scripts/start-celery-worker.ps1
- celery -A blueapps.core.celery worker -l info -P eventlet
+ celery -A config worker -Q celery,default,... -l info -P gevent -c 100
```

### 目的 (Why)
- eventlet 在 Windows 上无法正常工作
- RabbitMQ 连接不稳定
- 文档验证的配置是 gevent + Redis

### 影响 (Impact)
- ✅ 任务执行正常
- ✅ Worker 稳定性提升
- ✅ 支持高并发（100）

### 相关文档
- `.claude/memory/bkflow-celery-worker-fix.md`
- `.claude/issue/celery/`

---

## 2024-09 - 启动脚本标准化

**类型**: 工具优化  
**影响范围**: 启动流程

### 新增 (Added)
- ✅ `scripts/start-interface.ps1`
- ✅ `scripts/start-engine.ps1`
- ✅ `scripts/start-frontend.ps1`
- ✅ `scripts/test-celery-worker.ps1`
- ✅ `scripts/test-celery-beat.ps1`
- ✅ `scripts/start-all.ps1`
- ✅ `scripts/stop-all.ps1`

### 目的 (Why)
- 标准化启动流程
- 避免手动设置环境变量
- 提升开发效率

### 影响 (Impact)
- ✅ 一键启动所有服务
- ✅ 环境变量自动加载
- ✅ 错误提示更清晰

---

## 变更记录模板

```markdown
## YYYY-MM - 变更标题

**类型**: 功能增强 / Bug 修复 / 技术升级 / 配置变更 / 文档更新  
**影响范围**: 全局 / 模块名称  
**状态**: ✅ 已完成 / 🔄 进行中 / ⏸️ 暂停

### 新增 (Added)
- ✅ 新功能1
- ✅ 新功能2

### 修改 (Changed)
- ✅ 修改内容1
- ✅ 修改内容2

### 修复 (Fixed)
- ✅ 修复问题1
- ✅ 修复问题2

### 移除 (Removed)
- ✅ 移除内容1

### 废弃 (Deprecated)
- ⚠️ 即将废弃的功能

### 文件清单
```
file1.py              # 说明
file2.py              # 说明
```

### 目的 (Why)
说明为什么要做这个变更

### 影响 (Impact)
- ✅ 正面影响
- ⚠️ 需要注意的点
- ❌ 负面影响（如有）

### 相关文档
- 文档链接1
- 文档链接2
```

---

## 📊 版本历史

| 版本 | 日期 | 重要变更 |
|------|------|----------|
| V1.11.13 | 2024-11 | Python 3.11 升级 (进行中) |
| V1.11.12 | 2024-10 | 本地开发优化 |
| V1.11.11 | 2024-09 | Celery Worker 修复 |

---

## 🔗 相关文档

- [需求追踪](./03-requirements.md) - 了解需求背景
- [技术决策日志](./04-decisions.md) - 了解决策原因
- [问题和待办](./09-issues.md) - 当前问题列表

---

**导航**: [←技术决策](./04-decisions.md) | [API文档→](./06-apis.md)
