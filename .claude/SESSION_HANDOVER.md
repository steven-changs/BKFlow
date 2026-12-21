# BKFlow Python 3.11 升级项目 - 会话交接文档

**生成时间**: 2026-10-20 16:50  
**项目路径**: `D:\program\project\BAK1\BKFlow`  
**当前状态**: 95% 完成，Celery Worker 已启动，任务模块加载待优化

---

## 📋 项目概述

### 项目目标
将 BKFlow 从 Python 3.9 升级到 Python 3.11，并升级相关依赖：
- Python: 3.9.12 → 3.11.10
- Django: 3.2.25 → 4.2.30
- Celery: 5.2.3 → 5.3.6
- bamboo-pipeline: 3.29.11rc1 → 4.0.6
- bamboo-engine: 2.11.5rc1 → 3.0.7

### 项目背景
- 代码来源：腾讯内网同事提供
- 环境：在公网环境（非腾讯内网）运行
- 虚拟环境：`D:\program\env\bkflow_env_py311`

---

## ✅ 已完成的工作

### 1. 依赖安装
- ✅ Python 3.11.10 虚拟环境已创建
- ✅ 所有依赖包已安装（requirements.txt）
- ✅ **bamboo-pipeline 4.0.6** - 从官方 PyPI 安装成功
- ✅ **bamboo-engine 3.0.7** - 从官方 PyPI 安装成功

**关键解决方案**：
```powershell
# 阿里云镜像没有这些版本，必须使用官方 PyPI
pip install bamboo-pipeline==4.0.6 bamboo-engine==3.0.7 -i https://pypi.org/simple/
```

### 2. 服务启动状态

#### ✅ 已成功启动的服务
| 服务 | 端口 | 状态 | 启动方式 |
|------|------|------|----------|
| Interface | 8000 | ✅ 运行正常 | `.\scripts\start-interface.ps1` |
| Engine | 8001 | ✅ 运行正常 | `.\scripts\start-engine.ps1` |
| Frontend | 9007 | ✅ 运行正常 | `.\scripts\start-frontend.ps1` |
| Celery Beat | - | ✅ 运行正常 | PID: 12276 |

#### ✅ Celery Worker
| 服务 | 状态 | 说明 |
|------|------|------|
| Celery Worker | ✅ 已启动 | 使用环境变量配置成功，但存在 unregistered task 警告 |

### 3. 功能验证
- ✅ Space API 返回数据（6条记录）
- ✅ 用户权限正常（FakeUser is_superuser=True）
- ✅ 任务创建成功
- ⚠️ Celery Worker 任务执行（待 Worker 启动后验证）

---

## 🔧 配置文件总览

### 核心配置文件

#### 1. `local_settings.py` （本地配置，不提交 Git）
**路径**: `D:\program\project\BAK1\BKFlow\local_settings.py`

**作用**: 所有本地开发配置的集中管理

**内容摘要**:
```python
# 1. 禁用登录验证
class FakeUser:
    """模拟管理员用户"""
    username = "admin"
    is_authenticated = True
    is_superuser = True
    is_staff = True

class DisableLoginMiddleware:
    """禁用登录验证中间件"""
    def __init__(self, get_response):
        self.get_response = get_response
    def __call__(self, request):
        request.user = FakeUser()
        return self.get_response(request)

# 2. 禁用 CSRF 检查
from rest_framework.authentication import SessionAuthentication
class CsrfExemptSessionAuthentication(SessionAuthentication):
    def enforce_csrf(self, request):
        return

# 3. 中间件配置函数
def _setup_middleware():
    """在 config/dev.py 导入后调用，配置中间件顺序"""
    # 详见完整文件

# 4. Celery 配置
BROKER_URL = "redis://localhost:6379/0"
CELERY_RESULT_BACKEND = "redis://localhost:6379/1"
broker_url = "redis://localhost:6379/0"  # Celery 5.x 兼容
result_backend = "redis://localhost:6379/1"

# 5. 数据库配置
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.mysql",
        "NAME": "bkflow",
        "USER": "root",
        "PASSWORD": "123456",
        "HOST": "localhost",
        "PORT": "3306",
    },
}

# 6. 其他配置
ENVIRONMENT = 'dev'
IS_LOCAL = True
DEBUG = True
# 禁用 get_user_timezone API 调用
```

#### 2. `config/dev.py` （开发环境配置，需提交 Git）
**路径**: `D:\program\project\BAK1\BKFlow\config\dev.py`

**已修改的部分**:

1. **Celery Broker 改为 Redis**（第 50-54 行）:
```python
# Celery 消息队列设置 RabbitMQ
# BROKER_URL = "amqp://guest:guest@localhost:5672/"
# Celery 消息队列设置 Redis（本地开发使用）
BROKER_URL = "redis://localhost:6379/0"
CELERY_RESULT_BACKEND = "redis://localhost:6379/1"
```

2. **中间件顺序修正**（第 95-130 行）:
```python
# 多人开发时，无法共享的本地配置可以放到新建的 local_settings.py 文件中
try:
    from local_settings import *  # noqa
except ImportError:
    pass

# 确保 BROKER_URL 配置生效（必须在 local_settings 导入之后）
import sys
if 'local_settings' in sys.modules:
    if hasattr(sys.modules['local_settings'], 'BROKER_URL'):
        BROKER_URL = sys.modules['local_settings'].BROKER_URL
        print(f"[config.dev] Using BROKER_URL from local_settings: {BROKER_URL}")
    if hasattr(sys.modules['local_settings'], 'CELERY_RESULT_BACKEND'):
        CELERY_RESULT_BACKEND = sys.modules['local_settings'].CELERY_RESULT_BACKEND
        print(f"[config.dev] Using CELERY_RESULT_BACKEND from local_settings: {CELERY_RESULT_BACKEND}")

# 本地开发环境：禁用登录验证中间件
try:
    # 在 AuthenticationMiddleware 之后添加 DisableLoginMiddleware
    # 这样可以覆盖 AuthenticationMiddleware 设置的 AnonymousUser
    if 'local_settings.DisableLoginMiddleware' not in middleware_list:
        auth_index = -1
        for i, m in enumerate(middleware_list):
            if 'AuthenticationMiddleware' in m:
                auth_index = i
                break
        
        if auth_index >= 0:
            middleware_list.insert(auth_index + 1, 'local_settings.DisableLoginMiddleware')
            print(f"[config.dev] DisableLoginMiddleware inserted after AuthenticationMiddleware at position {auth_index + 1}")
        ...
```

#### 3. `.env` 文件
**路径**: `D:\program\project\BAK1\BKFlow\.env`

**关键配置**:
```bash
# 数据库
MYSQL_NAME=bkflow
MYSQL_USER=bkflow
MYSQL_PASSWORD=123456
MYSQL_HOST=localhost
MYSQL_PORT=3306

# Redis
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0

# Celery Broker 配置（必须使用 Redis）
BROKER_URL=redis://localhost:6379/0
CELERY_BROKER_URL=redis://localhost:6379/0

# 模块类型
BKFLOW_MODULE_TYPE=engine
```

#### 4. `requirements.txt`
**路径**: `D:\program\project\BAK1\BKFlow\requirements.txt`

**关键依赖**:
```
Django==4.2.30
celery==5.3.6
billiard==4.2.1
kombu==5.3.7
redis==4.6.0
bamboo-pipeline==4.0.6
bamboo-engine==3.0.7
```

---

## ✅ 已解决问题

### Celery Worker BROKER_URL 配置问题

#### 问题描述
Celery Worker 无法正确读取 `BROKER_URL` 配置，默认尝试连接 RabbitMQ。

#### 根本原因
**Celery 5.x 优先从环境变量读取配置**，而不是从 Django settings。

配置加载优先级：
1. 环境变量 `CELERY_BROKER_URL` ← 优先级最高
2. Celery app 配置 (`app.conf.broker_url`)
3. Django settings (`BROKER_URL`)

#### 解决方案
在 `scripts/test-celery-worker.ps1` 中添加环境变量：

```powershell
$env:CELERY_BROKER_URL = "redis://localhost:6379/0"
$env:CELERY_RESULT_BACKEND = "redis://localhost:6379/1"
```

#### 验证结果
```
-------------- celery@changshijie v5.3.6
.> transport:   redis://localhost:6379/0     ✅
.> results:     redis://localhost:6379/1     ✅
.> concurrency: 100 (gevent)                 ✅
[2026-10-20 16:41:24,968: INFO/MainProcess] celery@changshijie ready. ✅
```

**详细文档**: `.claude/CELERY_WORKER_SOLUTION.md`

---

## ⚠️ 当前待优化问题

### Celery Worker - 任务模块未完全加载

#### 现象
Worker 启动成功，但显示大量 "Received unregistered task" 错误：

```
[ERROR] Received unregistered task of type 'pipeline.eri.celery.tasks.schedule'.
[ERROR] Received unregistered task of type 'bkflow.statistics.tasks.task_tasks.task_created_statistics_task'.
[ERROR] Received unregistered task of type 'bkflow.bk_plugin.tasks.sync_bk_plugins'.
```

#### 原因分析
1. ✅ Celery Beat 在之前启动时创建了这些定时任务
2. ✅ 任务已经在 Redis 队列中等待执行
3. ❌ 当前 Worker 没有加载这些任务的模块

**为什么没有加载**：
- `module_settings.py` 第146行检查 `env.BKFLOW_MODULE_TYPE`
- 只有当 `BKFLOW_MODULE_TYPE == "engine"` 时，才会加载 engine 相关的 INSTALLED_APPS
- 环境变量需要在 Django 初始化**之前**设置

#### 解决方案

**方案1：清空 Redis 队列（快速）**
```powershell
redis-cli FLUSHDB
```

**方案2：验证环境变量加载**
在启动脚本中添加验证逻辑，确保 `BKFLOW_MODULE_TYPE=engine` 在 Python 启动前设置。

**方案3：重启所有服务**
按正确顺序重启：
1. 停止 Celery Worker 和 Beat
2. 清空 Redis 队列
3. 启动 Celery Worker（确保环境变量正确）
4. 启动 Celery Beat

---

## 📂 重要文件清单

### 启动脚本
| 文件 | 用途 |
|------|------|
| `scripts/start-interface.ps1` | 启动 Interface 服务 (8000) |
| `scripts/start-engine.ps1` | 启动 Engine 服务 (8001) |
| `scripts/start-frontend.ps1` | 启动 Frontend 服务 (9007) |
| `scripts/test-celery-worker.ps1` | 启动 Celery Worker |
| `scripts/test-celery-beat.ps1` | 启动 Celery Beat |

### 配置文件
| 文件 | 提交状态 | 说明 |
|------|----------|------|
| `.env` | ❌ 不提交 | 环境变量 |
| `local_settings.py` | ❌ 不提交 | 本地开发配置 |
| `config/dev.py` | ✅ 需提交 | 开发环境配置（已修改 2 处） |
| `requirements.txt` | ✅ 已提交 | Python 依赖 |

### 文档文件
| 文件 | 说明 |
|------|------|
| `docs/guide/python311_upgrade.md` | Python 3.11 升级指南 |
| `docs/plans/2026-10-20-python311-lts-upgrade.md` | 本地验证记录 |
| `.claude/CELERY_STARTUP.md` | Celery 启动指南 |
| `.claude/PROJECT_STARTUP.md` | 项目启动指南 |
| `owner/需求/7、python升级到3.11/08-完整会话记录与后续计划.md` | 会话记录 |
| `owner/需求/7、python升级到3.11/09-最终状态报告.md` | 状态报告 |
| `owner/需求/7、python升级到3.11/10-系统最终验证报告.md` | 验证报告 |

---

## 🔑 关键问题解决记录

### 1. bamboo-pipeline 4.0.6 安装失败
**原因**: 阿里云镜像没有同步  
**解决**: 使用官方 PyPI 源
```powershell
pip install bamboo-pipeline==4.0.6 bamboo-engine==3.0.7 -i https://pypi.org/simple/
```

### 2. 401 Unauthorized / Space 数据为空
**原因**: 中间件顺序错误，`DisableLoginMiddleware` 被 `AuthenticationMiddleware` 覆盖  
**解决**: 将 `DisableLoginMiddleware` 插入到 `AuthenticationMiddleware` **之后**

### 3. CSRF token missing
**原因**: DRF 的 `SessionAuthentication` 检查 CSRF token  
**解决**: 创建 `CsrfExemptSessionAuthentication` 类

### 4. Interface/Engine 启动后空白
**原因**: 没有创建管理员用户，没有 Space 数据  
**解决**: 使用 `FakeUser` 模拟管理员，直接访问 API

---

## 🎯 下一个会话的工作重点

### 优先级 1: 修复 Celery Worker 配置
1. 验证 `config/dev.py` 最新修改是否生效
2. 检查 Django settings 是否正确加载 `BROKER_URL`
3. 如果还是失败，考虑：
   - 在 `config/default.py` 中添加 BROKER_URL 配置
   - 在 `config/__init__.py` 中显式配置 Celery app
   - 使用环境变量方式

### 优先级 2: 完整功能验证
1. Celery Worker 启动成功后，测试任务执行
2. 测试子画布功能（bamboo-pipeline 4.0.6 核心功能）
3. 测试周期任务（Celery Beat）
4. 完整的流程创建和执行测试

### 优先级 3: 代码整理
1. 提交 `config/dev.py` 的修改到 Git
2. 确认所有本地配置文件都在 `.gitignore` 中
3. 更新文档

---

## 💡 重要提示

### 1. 不要使用 RabbitMQ
整个项目配置为使用 **Redis** 作为 Celery Broker，**不要**尝试安装或启动 RabbitMQ。

### 2. 虚拟环境
始终使用：`D:\program\env\bkflow_env_py311`

### 3. 模块类型
启动 Celery 相关服务时，必须设置：
```powershell
$env:BKFLOW_MODULE_TYPE = "engine"
```

### 4. Django Settings
始终使用：
```powershell
$env:DJANGO_SETTINGS_MODULE = "config.dev"
```

### 5. bamboo-pipeline 版本
- 必须使用 **4.0.6**（不是 4.0.5）
- 必须从官方 PyPI 安装（不是阿里云镜像）

### 6. 中间件顺序
`DisableLoginMiddleware` 必须在 `AuthenticationMiddleware` **之后**，否则会被覆盖。

---

## 🔍 调试命令速查

### 检查服务状态
```powershell
# 检查端口占用
Get-NetTCPConnection -LocalPort 8000,8001,9007 -State Listen

# 检查 Python 进程
Get-Process python | Where-Object { $_.Path -like "*bkflow_env_py311*" }
```

### 检查配置
```powershell
cd D:\program\project\BAK1\BKFlow
$env:DJANGO_SETTINGS_MODULE = "config.dev"
$env:BKFLOW_MODULE_TYPE = "engine"

# 检查 Django settings
python -c "from django.conf import settings; print('BROKER_URL:', getattr(settings, 'BROKER_URL', 'NOT FOUND'))"

# 检查 Celery app
python -c "from config import celery_app; print('Broker:', celery_app.conf.broker_url)"

# 检查 Celery 版本
D:\program\env\bkflow_env_py311\Scripts\celery.exe --version
```

### 测试 API
```powershell
# 测试 Space API
Invoke-RestMethod -Uri "http://localhost:8000/api/space/?limit=20&offset=0" -Method GET

# 测试任务创建
# 详见之前的会话记录
```

---

## 📞 联系信息

- **项目路径**: `D:\program\project\BAK1\BKFlow`
- **虚拟环境**: `D:\program\env\bkflow_env_py311`
- **参考项目**: `D:\program\project\BAK1\BKFLOW-KMS\BKFlow`
- **用户名**: changshijie
- **系统**: Windows 10

---

**会话结束时间**: 2026-10-20 16:30  
**完成度**: 90%  
**待解决**: Celery Worker BROKER_URL 配置问题  
**预计剩余工作时间**: 30-60 分钟
