# BKFlow 需求追踪

## 🎯 当前进行中的需求

### REQ-001: Python 3.11 升级项目
**优先级**: P0  
**状态**: 🔄 进行中 (95% 完成)  
**预计完成**: 2024-12

**描述**: 将项目从 Python 3.9 升级到 3.11，Django 从 3.2 升级到 4.2

**改动内容**:
- ✅ Python 3.9.12 → 3.11.10
- ✅ Django 3.2.25 → 4.2.30
- ✅ Celery 5.2.3 → 5.3.6
- ✅ bamboo-pipeline 3.29.11rc1 → 4.0.6
- ✅ blueapps 升级到 4.16.rc3
- ✅ 所有依赖包兼容性测试
- 🔄 完整功能验证测试

**关键文件**:
- `requirements.txt` - 依赖版本升级
- `config/dev.py` - Celery Broker 改为 Redis
- `scripts/` - 启动脚本更新

**相关分支**: `feature/flow-anti-stuck-3.11`

**详细文档**: `owner/需求/7、python升级到3.11/`

**Why**: Python 3.9 将于 2025 年 10 月停止维护，升级到 3.11 LTS 版本确保长期支持

**Impact**: 
- 需要测试所有功能兼容性
- 部分依赖包 API 有变化
- 性能提升约 10-25%

**相关问题**: [Celery Worker BROKER_URL 配置问题](./09-issues.md#celery-worker-broker_url)

---

### REQ-002: KMS 密钥管理集成
**优先级**: P1  
**状态**: ⏸️ 等待中 (等待 PaaS 框架完成)  
**预计开始**: 待 PaaS 团队通知

**描述**: 接入蓝鲸 KMS 服务，使用加密方式管理敏感配置

**目标**:
- ✅ 理解 KMS 原理和架构
- ✅ 整理敏感变量清单
- ⏸️ 等待 blueapps SDK 的 KMS 工具函数
- ⏸️ 等待 PaaS 平台的 KMS 集成方案
- ⏸️ 代码改造和测试

**敏感变量清单**:
```
数据库配置:
- MYSQL_PASSWORD
- MYSQL_ROOT_PASSWORD

Redis 配置:
- REDIS_PASSWORD

第三方服务:
- BK_APP_SECRET
- JWT_SECRET_KEY
- ENCRYPTION_KEY

外部 API:
- THIRD_PARTY_API_KEY
- WEBHOOK_SECRET
```

**改造计划**:
1. 更新 blueapps SDK 到支持 KMS 的版本
2. 在应用启动时调用 `init_kms_credentials()`
3. 正常使用环境变量（SDK 自动解密）
4. 提供凭证清单给运维团队
5. 测试验证

**详细文档**: 
- `owner/需求/8、KMS/`
- `.claude/memory/blueking-paas-saas-architecture.md`
- `.claude/issue/kms/`

**Why**: 
- 安全合规要求：敏感配置不能明文存储
- Web 界面配置不安全，可被有权限的人看到
- KMS 加密后明文永不落盘

**Impact**:
- 生产环境部署方式变化
- 本地开发不受影响（继续使用 local_settings.py）
- 需要运维团队配合录入凭证

**阻塞因素**:
- 等待 PaaS 团队发布 blueapps SDK 的 KMS 支持
- 等待 PaaS 平台完成 S-mart 包的 KMS 集成
- 负责人：江凯龙（会发 PR 通知）

---

### REQ-003: 流程防卡死优化
**优先级**: P1  
**状态**: 🔄 进行中  
**分支**: `feature/flow-anti-stuck-3.11`

**描述**: 优化流程执行，防止任务卡在"正在执行"状态

**已知原因**:
- Celery Worker 未启动或崩溃
- Worker 配置错误（使用 eventlet 而非 gevent）
- 队列配置错误（未监听正确队列）
- 节点执行超时无重试机制

**优化方向**:
- ✅ 修复 Celery Worker 配置
- 🔄 添加节点超时检测
- 🔄 自动重试机制
- 🔄 任务健康检查

**相关文档**:
- `.claude/memory/bkflow-celery-worker-fix.md`
- `.claude/issue/celery/`

---

## ✅ 已完成的需求

### REQ-DONE-001: 记住用户所选的项目
**完成时间**: 2024-10  
**描述**: 用户偏好记忆，记住上次访问的空间

**实现**:
- 使用浏览器 localStorage 存储
- 页面加载时自动恢复
- API: `GET /api/space/user-preference/`

**详细文档**: `owner/需求/1、记住用户所选的项目/`

---

### REQ-DONE-002: 支持收藏项目
**完成时间**: 2024-10  
**描述**: 用户可以收藏常用空间，快速访问

**实现**:
- API: `GET /api/space/user-preference/favorites/`
- 前端收藏列表组件
- 数据库表: `space_userfavorite`

**详细文档**: `owner/需求/2、支持收藏项目/`

---

### REQ-DONE-003: Django 5.x 兼容性修复
**完成时间**: 2024-11  
**描述**: 修复 Django 升级后的 choices 字段兼容性问题

**问题**: 
```python
# Django 3.x 语法（已弃用）
status = models.CharField(choices=STATUS_CHOICES.items())

# Django 4.x+ 要求
status = models.CharField(choices=STATUS_CHOICES.choices)
```

**详细文档**: `.claude/issue/django-compatibility/DJANGO5_SET_CHOICES_FIX.md`

---

### REQ-DONE-004: 本地开发环境优化
**完成时间**: 2024-10  
**描述**: 解决本地开发的频繁 API 调用和数据库连接问题

**实现**:
- 创建 `local_settings.py`
- 禁用登录验证（FakeUser）
- 禁用外部 API 调用
- 中间件不查询数据库

**Why**: 
- 避免 MySQL "Too many connections" 错误
- 减少外部 API 调用延迟
- 提升本地开发体验

**详细文档**: `owner/问题处理/本地开发环境频繁API调用和数据库连接问题.md`

---

## 📋 待规划的需求

### 功能增强
- [ ] 流程模板版本管理
- [ ] 流程执行历史对比
- [ ] 更丰富的插件生态
- [ ] 流程性能分析
- [ ] 批量任务执行

### 技术优化
- [ ] API 响应性能优化
- [ ] 前端打包体积优化
- [ ] 数据库查询优化
- [ ] 缓存策略优化

### 运维增强
- [ ] 健康检查接口
- [ ] 监控告警集成
- [ ] 日志聚合和分析
- [ ] 自动化部署流程

---

## 📊 需求统计

**总需求数**: 7  
**进行中**: 3  
**已完成**: 4  
**待规划**: 11

**按优先级**:
- P0 (关键): 1
- P1 (重要): 2
- P2 (一般): 0

---

## 🔗 相关文档

- [技术决策日志](./04-decisions.md) - 了解技术选型背景
- [变更记录](./05-changelog.md) - 查看版本历史
- [问题和待办](./09-issues.md) - 当前技术问题

**详细需求文档位置**: `owner/需求/`

---

**导航**: [←领域模型](./02-domain.md) | [技术决策→](./04-decisions.md)
