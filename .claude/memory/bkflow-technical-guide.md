---
name: bkflow-technical-guide
description: BKFlow项目环境继承信息 - 技术文档，包含配置、问题排查、原理说明
metadata:
  type: reference
---

# BKFlow 项目环境继承信息

**文档位置**：`D:\program\project\BKFlow\owner\会话继承.txt`

这是 BKFlow 项目的完整技术文档，包含环境配置、启动方式、问题排查、任务执行原理等详细信息。

## 核心配置信息

**项目路径**：`D:\program\project\BKFlow`  
**虚拟环境**：`D:\program\env\bkflow_env`  
**Python 版本**：3.11.15

**数据库配置**：
- 类型：MySQL
- 数据库名：bkflow
- 用户名：bkflow
- 密码：bkflow123

**Redis 配置**：
- 主机：localhost:6379
- 数据库：0

## 关键技术要点

### 1. Celery Worker 配置（重要！）

**正确配置**（文档第353行）：
```powershell
celery -A config worker -l info -P gevent -c 100
```

**关键参数**：
- `-A config` - 使用 config 模块（不是 blueapps.core.celery）
- `-P gevent` - 使用 gevent 并发池（不是 eventlet）
- `-c 100` - 并发数100（必需，支持复杂插件如决策插件）

**Why**：
- eventlet 在 Windows 上无法正常处理任务
- gevent 是文档验证过的正确方式
- 并发数100对决策插件等复杂插件是必需的

### 2. BROKER_URL 配置

**位置**：`config/dev.py` 第51-53行

**正确配置**：
```python
BROKER_URL = "redis://localhost:6379/0"
```

### 3. 环境变量设置

**关键环境变量**：
- `BKFLOW_MODULE_TYPE=engine` - Engine、Celery Worker、Celery Beat 必需
- `DJANGO_SETTINGS_MODULE=config.dev` - 所有服务必需
- `BKFLOW_CELERY_BROKER_URL=redis://localhost:6379/0` - 确保使用 Redis

### 4. 多模块系统

BKFlow 是多模块系统：
- **Interface 模块**：前端 API，需要 `BKFLOW_MODULE_TYPE=interface`
- **Engine 模块**：流程引擎和 Celery，需要 `BKFLOW_MODULE_TYPE=engine`

## 常见问题

### 问题1：任务一直处于"正在执行"状态

**原因**：Celery Worker 没有启动或配置错误  
**检查**：
- Worker 窗口显示 "Module Type: engine"
- 显示队列列表（celery, default, er_execute_default 等）
- broker 配置为 redis://localhost:6379/0

### 问题2：决策插件执行失败

**原因**：使用了 solo 池（单线程）或缺少 `-c 100` 参数  
**解决**：必须使用 `gevent -c 100` 配置

### 问题3：Celery 报错找不到应用

**原因**：使用了错误的应用路径（-A bkflow 或 -A blueapps.core.celery）  
**解决**：必须使用 `-A config`

## 必需服务清单

| 服务 | 端口 | 模块类型 | 必需性 |
|------|------|----------|--------|
| MySQL | 3306 | - | ✓ 必需 |
| Redis | 6379 | - | ✓ 必需 |
| Interface | 8000 | interface | ✓ 必需 |
| Engine | 8001 | engine | ✓ 必需 |
| Celery Worker | - | engine | ✓ 必需 |
| Celery Beat | - | engine | ✓ 必需 |
| Frontend | 9007 | - | ✓ 必需 |

## 任务执行原理

1. 前端发起任务 → Interface (8000)
2. Interface → Engine (8001)
3. Engine → bamboo_engine_api.run_pipeline()
4. Bamboo Engine → Celery 队列
5. **Celery Worker 从队列取出并执行** ← 关键
6. 更新状态 → 继续下一节点

## 重要文件位置

- 启动脚本：`scripts/start-*.ps1`
- 回调服务：`tools/callback/callback_receiver_simple.py`
- 配置文件：`config/dev.py`、`.env`

相关：[[bkflow-startup-guide]]、[[bkflow-celery-worker-fix]]
