# Celery Worker 启动问题修复记录

**日期**: 2024-11-02  
**会话类型**: 问题排查与解决  
**主要问题**: Celery Worker 无法启动，流程任务无法执行

---

## 问题概述

用户报告 Celery Worker 启动失败，导致 BKFlow 流程引擎无法执行任务。经过排查发现多个相关问题需要解决。

---

## 问题1: Celery Worker 启动失败 - Python 版本冲突

### 错误现象
```
AttributeError: 'EntryPoints' object has no attribute 'get'
```

Worker 启动时调用了错误的 Python 版本：
```
File "C:\Users\12202\AppData\Local\Programs\Python\Python312\Scripts\celery.exe\__main__.py"
```

### 根本原因
- 系统 PATH 中 Python 3.12 优先级高于虚拟环境 Python 3.11
- 启动脚本使用了系统路径中的 `celery` 命令，而不是虚拟环境中的
- Python 3.12 的 `importlib.metadata.EntryPoints` API 发生了变更，导致 Celery 5.3.6 不兼容

### 解决方案

**方案1**: 修改 PowerShell 启动脚本
```powershell
# 原代码（错误）
celery -A config worker -l info -P gevent -c 100

# 修复后（使用完整路径）
& "D:\program\env\bkflow_env_py311\Scripts\celery.exe" -A config worker -l info -P gevent -c 100
```

**方案2**: 为 PyCharm 创建 Python 包装脚本

创建 `run_celery_worker.py`:
```python
import sys
import subprocess

celery_exe = r"D:\program\env\bkflow_env_py311\Scripts\celery.exe"
args = [celery_exe, "-A", "config", "worker", "-Q", "...", "-l", "info", "-P", "gevent", "-c", "100"]
sys.exit(subprocess.call(args))
```

**文件位置**:
- `scripts/start-celery-worker.ps1` - PowerShell 启动脚本
- `run_celery_worker.py` - Python 包装脚本（用于 PyCharm）

---

## 问题2: PyCharm 运行配置缺失

### 问题描述
用户希望通过 PyCharm 右上角的运行配置下拉菜单启动 5 个服务，但没有对应配置。

### 解决方案

创建了 9 个 PyCharm 运行配置（`.idea/runConfigurations/*.xml`）：

#### 原配置（硬编码环境变量）
1. `1. Interface (8000)` - Interface 服务
2. `2. Engine (8001)` - Engine 服务
3. `3. Celery Worker` - Celery Worker
4. `4. Celery Beat` - Celery Beat
5. `5. Frontend (9007)` - 前端服务

#### 新配置（基于 .env 文件）
6. `1-ENV. Interface (8000)`
7. `2-ENV. Engine (8001)`
8. `3-ENV. Celery Worker`
9. `4-ENV. Celery Beat`

---

## 问题3: 环境变量管理混乱

### 问题描述
- 原配置在 PyCharm XML 中硬编码了所有环境变量（60+ 个）
- 修改配置需要在 PyCharm 界面操作，不便于版本控制
- 团队成员无法共享统一配置

### 解决方案

创建了基于 `.env` 文件的配置系统：

#### 文件结构
```
.env.common           # 通用配置（所有服务共享）
.env.interface        # Interface 服务专用配置
.env.engine           # Engine 服务专用配置
.env.celery_worker    # Celery Worker 专用配置
.env.celery_beat      # Celery Beat 专用配置
```

#### 核心实现 - env_loader.py
```python
def load_service_env(service_name):
    """
    先加载 .env.common（通用配置）
    再加载 .env.{service_name}（服务特定配置）
    服务特定配置会覆盖通用配置
    """
    load_env_file(".env.common")
    load_env_file(f".env.{service_name}")
```

#### 启动脚本
- `run_interface_with_env.py`
- `run_engine_with_env.py`
- `run_celery_worker_with_env.py`
- `run_celery_beat_with_env.py`

---

## 问题4: Celery Worker 无法找到任务

### 错误现象
```
KeyError: 'pipeline.eri.celery.tasks.execute'
Received unregistered task of type 'pipeline.eri.celery.tasks.execute'
```

### 排查过程

1. **验证任务注册** - 创建 `check_celery_tasks.py` 检查脚本
   - 结果：任务已正确注册（16个 pipeline 任务）
   - 关键任务都存在：`pipeline.eri.celery.tasks.execute`, `schedule`, `start`, `dispatch`

2. **验证环境变量** - 创建 `test_worker_task_discovery.py`
   - 结果：环境变量正确加载
   - 任务可以被找到

3. **定位根本原因**
   - 用户运行的 Worker 不是使用新的 `.env` 配置启动的
   - 旧 Worker 在环境变量配置修复之前启动，导致任务未注册

### 解决方案
1. 停止旧的 Worker 进程
2. 使用新的 `3-ENV. Celery Worker` 配置启动
3. 验证任务列表中包含 `pipeline.eri.celery.tasks.execute`

---

## 问题5: Redis 队列中的历史任务错误

### 错误现象
Worker 日志中不断出现错误：
```
KeyError: 'bkflow.bk_plugin.tasks.sync_bk_plugins'
KeyError: 'bkflow.permission.tasks.delete_expired_token'
```

### 原因
- Celery Beat 在之前的运行中调度了定时任务
- 这些任务模块在当前代码中已被删除或重构
- Redis 队列中仍存在这些旧任务消息（3874 条）

### 解决方案

**清理命令**:
```bash
celery -A config purge -f
```

**清理结果**:
- 第一次清理：3874 条消息
- 第二次清理：162 条消息
- 清理后 Worker 不再报错

---

## 创建的文件清单

### 配置文件
- `.env.common` - 通用环境变量
- `.env.interface` - Interface 配置
- `.env.engine` - Engine 配置
- `.env.celery_worker` - Celery Worker 配置
- `.env.celery_beat` - Celery Beat 配置

### Python 脚本
- `env_loader.py` - 环境变量加载器
- `run_interface_with_env.py` - Interface 启动脚本
- `run_engine_with_env.py` - Engine 启动脚本
- `run_celery_worker_with_env.py` - Celery Worker 启动脚本
- `run_celery_beat_with_env.py` - Celery Beat 启动脚本
- `run_celery_worker.py` - Worker 包装脚本（原始版本）
- `run_celery_beat.py` - Beat 包装脚本（原始版本）
- `check_celery_tasks.py` - 任务注册检查脚本
- `test_worker_task_discovery.py` - 任务发现测试脚本

### PyCharm 配置
- `.idea/runConfigurations/1__Interface__8000_.xml`
- `.idea/runConfigurations/2__Engine__8001_.xml`
- `.idea/runConfigurations/3__Celery_Worker.xml`
- `.idea/runConfigurations/4__Celery_Beat.xml`
- `.idea/runConfigurations/5__Frontend__9007_.xml`
- `.idea/runConfigurations/1_ENV__Interface__8000_.xml`
- `.idea/runConfigurations/2_ENV__Engine__8001_.xml`
- `.idea/runConfigurations/3_ENV__Celery_Worker.xml`
- `.idea/runConfigurations/4_ENV__Celery_Beat.xml`

### PowerShell 脚本
- `scripts/start-celery-worker.ps1` - 优化的 Worker 启动脚本
- `scripts/diagnose-celery-worker.ps1` - Worker 诊断脚本

---

## 关键技术要点

### 1. Python 虚拟环境路径优先级
在 Windows 上，必须确保虚拟环境的 `Scripts` 目录在 PATH 最前面：
```powershell
$env:Path = "D:\program\env\bkflow_env_py311\Scripts;" + $env:Path
```

或者直接使用完整路径调用：
```powershell
& "D:\program\env\bkflow_env_py311\Scripts\celery.exe"
```

### 2. Celery 任务自动发现机制
```python
# blueapps.core.celery.celery.py
app.autodiscover_tasks(lambda: settings.INSTALLED_APPS)
```

任务注册依赖：
- Django 必须正确初始化（`django.setup()`）
- 所有环境变量必须在初始化前设置
- `INSTALLED_APPS` 必须包含任务模块

### 3. subprocess 环境变量继承
Python 的 `subprocess.call()` 会自动继承父进程的环境变量：
```python
import os
os.environ['KEY'] = 'value'
subprocess.call(['celery', 'worker'])  # 子进程会继承 KEY
```

### 4. Celery Worker 配置要点
```bash
celery -A config worker \
  -Q celery,default,er_execute_default,er_schedule_default,pipeline,... \
  -l info \
  -P gevent \           # 必须使用 gevent 池
  -c 100 \              # 并发数 100
  --without-gossip \    # 加快启动
  --without-mingle      # 加快启动
```

---

## 验证步骤

### 1. 验证 Worker 启动
```bash
# 检查进程
Get-Process python | Where-Object { $_.CommandLine -like "*celery*worker*" }
```

### 2. 验证任务注册
```python
from config import celery_app
print('pipeline.eri.celery.tasks.execute' in celery_app.tasks)  # 应该返回 True
```

### 3. 验证流程执行
1. 在前端创建测试流程
2. 点击执行
3. 观察 Worker 日志是否有任务执行记录
4. 确认流程状态变为"完成"

---

## 最佳实践建议

### 1. 使用 .env 方式启动服务
推荐使用 `-ENV` 配置（如 `3-ENV. Celery Worker`），优势：
- 配置集中管理，修改方便
- 可以提交到版本控制
- 团队成员共享统一配置

### 2. 定期清理 Celery 队列
```bash
celery -A config purge -f
```

### 3. 监控 Worker 健康状态
```bash
celery -A config inspect active_queues
celery -A config inspect stats
```

### 4. 调试任务注册问题
使用提供的检查脚本：
```bash
python check_celery_tasks.py
python test_worker_task_discovery.py
```

---

## 问题回顾总结

| 问题 | 根本原因 | 解决方案 |
|------|---------|---------|
| Worker 启动失败 | Python 版本冲突 | 使用虚拟环境的完整路径 |
| PyCharm 配置缺失 | 缺少运行配置 | 创建 9 个运行配置 |
| 环境变量管理混乱 | 硬编码在 XML 中 | 创建 .env 文件系统 |
| 任务未注册 | Worker 启动时环境变量错误 | 使用新的 .env 启动脚本 |
| 历史任务错误 | Redis 中有旧消息 | 清理队列（purge） |

---

## 最终状态

✅ **所有问题已解决**

- Celery Worker 正常运行
- 流程任务可以正常执行
- 5 个服务都可以通过 PyCharm 启动
- 配置系统基于 .env 文件，便于管理
- 历史遗留错误已清除

---

## 相关文档

- [BKFlow 项目启动文档](./PROJECT_STARTUP.md)
- [快速开始指南](./QUICK_START.md)
- [虚拟环境设置](./venv-setup-py3.11.10.md)
