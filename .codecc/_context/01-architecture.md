# BKFlow 系统架构

## 🏗️ 整体架构

BKFlow 是一个基于蓝鲸 PaaS 平台的 SaaS 应用，采用前后端分离、微服务架构设计。

### 架构层次

```
┌─────────────────────────────────────────────────────────┐
│                     用户浏览器                           │
│                  https://localhost:9007                 │
└─────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────┐
│                   Frontend (Vue.js)                     │
│                      端口: 9007                          │
│                                                         │
│  - Vue Router (路由)                                    │
│  - Vuex (状态管理)                                      │
│  - Axios (HTTP 客户端)                                  │
└─────────────────────────────────────────────────────────┘
                          ↓ HTTP/REST API
┌─────────────────────────────────────────────────────────┐
│              Interface Service (Django)                 │
│                      端口: 8000                          │
│                                                         │
│  - Django REST Framework                                │
│  - 业务逻辑层 (Space, Template, Task...)                │
│  - 权限和认证                                           │
│  - API 路由                                             │
└─────────────────────────────────────────────────────────┘
                          ↓
                    ┌─────┴─────┐
                    ↓           ↓
┌──────────────────────────┐  ┌──────────────────────────┐
│  Engine Service          │  │  MySQL Database          │
│  端口: 8001              │  │  端口: 3306              │
│                          │  │                          │
│  - bamboo-pipeline       │  │  - 业务数据              │
│  - 流程引擎核心          │  │  - 流程定义              │
│  - 节点执行协调          │  │  - 执行历史              │
└──────────────────────────┘  └──────────────────────────┘
            ↓
┌─────────────────────────────────────────────────────────┐
│                  Redis (消息队列 + 缓存)                 │
│                      端口: 6379                          │
│                                                         │
│  - Celery Broker (队列 0)                               │
│  - Celery Results (队列 1)                              │
│  - 应用缓存                                             │
└─────────────────────────────────────────────────────────┘
            ↓
┌─────────────────────────────────────────────────────────┐
│              Celery Worker (异步任务执行器)              │
│                                                         │
│  - 池类型: gevent                                       │
│  - 并发数: 100                                          │
│  - 队列: celery, default, pipeline, er_execute...       │
│  - 执行流程节点、插件、回调                              │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│              Celery Beat (定时任务调度器)                │
│                                                         │
│  - 周期性任务调度                                       │
│  - 定时检查和清理                                       │
└─────────────────────────────────────────────────────────┘
```

## 📦 核心模块

### 1. Interface 模块
**路径**: `bkflow/` (各个 Django app)  
**端口**: 8000  
**职责**:
- 提供 REST API 接口
- 用户认证和权限控制
- 业务逻辑处理
- 前端数据聚合

**关键 Django Apps**:
- `space/` - 空间管理
- `template/` - 流程模板管理
- `task/` - 任务管理
- `taskflow/` - 任务流程
- `audit/` - 审计日志
- `contribution/` - 扩展和插件
- `notice/` - 通知

**环境变量**: `BKFLOW_MODULE_TYPE=interface`

### 2. Engine 模块
**路径**: `bkflow/` + `bamboo-pipeline`  
**端口**: 8001  
**职责**:
- 流程引擎核心
- 流程编排和执行
- 节点状态管理
- 与 Celery Worker 协调

**核心组件**:
- **bamboo-pipeline 4.0.6**: 流程引擎框架
- **节点执行器**: 处理各种节点类型
- **状态机**: 管理流程和节点状态

**环境变量**: `BKFLOW_MODULE_TYPE=engine`

### 3. Celery Worker
**职责**:
- 异步任务执行
- 流程节点执行
- 插件调用（决策、审批、HTTP等）
- 长时间运行任务

**关键配置** ⚠️:
```python
# Broker: 必须使用 Redis
BROKER_URL = "redis://localhost:6379/0"

# 启动命令: 必须使用 gevent -c 100
celery -A config worker \
  -Q celery,default,pipeline,er_execute_default,... \
  -l info \
  -P gevent \
  -c 100
```

**监听的队列**:
- `celery` - 默认队列
- `default` - 通用任务
- `pipeline` - 流程任务
- `er_execute_default` - 节点执行
- `er_schedule_default` - 节点调度
- `pipeline_additional_task` - 额外任务
- `pipeline_priority` - 优先任务
- `service_schedule` - 服务调度
- `task_common_default` - 通用任务
- `node_auto_retry_default` - 节点重试

**为什么必须用 gevent**:
- eventlet 在 Windows 上无法正常工作
- gevent 支持高并发（100）
- 决策插件等需要并发处理

详见: [Celery Worker 修复记录](../.claude/memory/bkflow-celery-worker-fix.md)

### 4. Celery Beat
**职责**:
- 定时任务调度
- 周期性执行任务
- 任务超时检查
- 清理过期数据

**配置**: 使用 `django-celery-beat` 存储到数据库

### 5. Frontend 模块
**路径**: `frontend/`  
**端口**: 9007  
**职责**:
- Vue.js 前端应用
- 用户界面渲染
- 路由管理
- 状态管理

**技术栈**:
- Vue.js 2.x
- Vuex (状态管理)
- Vue Router (路由)
- Webpack (构建工具)

## 🔄 流程执行原理

### 任务执行流程

```
用户操作
  ↓
1. 前端发起任务 (POST /api/task/create/)
  ↓
2. Interface 接收请求
  ↓
3. Interface → Engine (HTTP 调用)
  ↓
4. Engine 调用 bamboo_engine_api.run_pipeline()
  ↓
5. Bamboo Engine 创建流程实例
  ↓
6. 将节点任务发送到 Celery 队列 (Redis)
  ↓
7. Celery Worker 从队列取出任务 ← 关键！
  ↓
8. Worker 执行节点逻辑
  ↓
9. 更新节点状态到数据库
  ↓
10. 继续下一节点或结束
  ↓
11. 前端轮询状态更新
```

**关键点**:
- Celery Worker 必须正常运行，否则任务会卡在"正在执行"状态
- Broker 必须是 Redis（不是 RabbitMQ）
- Worker 必须监听正确的队列

## 🗄️ 数据存储

### MySQL 数据库
**数据库名**: `bkflow`  
**用户**: `root` / `bkflow`

**核心表类别**:
- 空间和权限 (`space_*`)
- 流程模板 (`template_*`)
- 任务和执行 (`task_*`, `taskflow_*`)
- 流程引擎 (`bamboo_*`)
- 审计日志 (`audit_*`)
- Celery 任务 (`celery_*`)

详见: [数据库设计](./07-database.md)

### Redis
**端口**: 6379

**用途**:
- **数据库 0**: Celery Broker (消息队列)
- **数据库 1**: Celery Results (任务结果)
- **数据库 2+**: 应用缓存

## 🌐 部署架构

### 本地开发环境
```
Windows 11
├── MySQL 8.0 (本地安装)
├── Redis (本地安装)
└── BKFlow 服务 (虚拟环境)
    ├── Interface (8000)
    ├── Engine (8001)
    ├── Celery Worker
    ├── Celery Beat
    └── Frontend (9007)
```

**本地开发特性**:
- 使用 `local_settings.py` 配置
- 禁用登录验证（FakeUser）
- 禁用 CSRF 保护
- 自动使用 admin 用户

### 生产环境（蓝鲸 PaaS）
```
蓝鲸 PaaS 平台
├── K8s 集群
│   ├── BKFlow Pods
│   │   ├── web (Interface + Engine)
│   │   ├── worker (Celery Worker)
│   │   └── beat (Celery Beat)
│   └── Frontend (静态文件/CDN)
├── MySQL (PaaS 提供)
├── Redis (PaaS 提供)
└── KMS (密钥管理)
```

**部署方式**: S-mart 包 (Helm Chart)

详见: [蓝鲸 PaaS 架构](../.claude/memory/blueking-paas-saas-architecture.md)

## 🔐 安全和认证

### 本地开发
- **认证**: `local_settings.py` + `DisableLoginMiddleware`
- **用户**: FakeUser (admin)
- **CSRF**: 禁用
- **数据库连接**: 不查询数据库，使用内存对象

### 生产环境
- **认证**: 蓝鲸统一登录 (bk-login)
- **权限**: 基于空间的 RBAC
- **CSRF**: 启用
- **敏感配置**: KMS 加密存储

## 📊 监控和日志

### 应用日志
- **位置**: 各服务的控制台输出
- **级别**: INFO (开发), WARNING (生产)
- **格式**: Django 标准日志格式

### 性能监控
- **Celery 任务**: django-celery-results
- **数据库查询**: Django Debug Toolbar (开发环境)
- **API 响应**: (待补充)

## 🔧 配置管理

### 配置层次
```
1. config/default.py        # 默认配置
2. config/dev.py           # 开发环境（继承 default）
3. local_settings.py       # 本地开发覆盖（不提交 Git）
4. 环境变量               # 运行时覆盖
```

### 关键环境变量
- `BKFLOW_MODULE_TYPE` - 模块类型 (interface/engine)
- `DJANGO_SETTINGS_MODULE` - 设置模块 (config.dev)
- `BKPAAS_ENVIRONMENT` - 运行环境 (dev/stag/prod)
- `BK_KMS_PRIVATE_KEY` - KMS 私钥 (生产环境)

## 📚 相关文档

- [蓝鲸 PaaS 和 SaaS 架构解析](../.claude/memory/blueking-paas-saas-architecture.md)
- [技术文档](../.claude/memory/bkflow-technical-guide.md)
- [Celery Worker 修复记录](../.claude/memory/bkflow-celery-worker-fix.md)
- [常用命令和脚本](./08-scripts.md)

---

**导航**: [←元信息](./00-manifest.md) | [领域模型→](./02-domain.md)
