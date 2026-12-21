# BKFlow Celery 服务启动指南

> **重要**：本文档记录了经过验证的 Celery Worker 和 Celery Beat 启动方式，请严格按照此文档执行，不要尝试其他方式。

## ✅ 验证日期

- **最后验证**: 2026-10-08
- **验证结果**: 所有服务启动成功，任务执行正常

## 📋 前置条件

### 必需服务
- ✅ MySQL 服务运行中 (端口 3306)
- ✅ Redis 服务运行中 (端口 6379)

### 配置要求
- ✅ `config/dev.py` 中 BROKER_URL 必须配置为 Redis：
  ```python
  BROKER_URL = "redis://localhost:6379/0"
  ```
  **不要使用 RabbitMQ**：`amqp://guest:guest@localhost:5672/`

## 🚀 快速启动（推荐）

### 方法一：使用测试脚本（已验证可用）

**启动 Celery Worker:**
```powershell
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd D:\program\project\BKFlow; .\scripts\test-celery-worker.ps1"
```

**启动 Celery Beat:**
```powershell
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd D:\program\project\BKFlow; .\scripts\test-celery-beat.ps1"
```

这两个命令会在新的 PowerShell 窗口中启动服务，您可以看到完整的日志输出。

### 方法二：手动启动（完整版）

**Celery Worker:**
```powershell
cd D:\program\project\BKFlow

# 加载环境变量
Get-Content .env | ForEach-Object {
    if ($_ -match '^([^=]+)=(.*)$' -and $matches[1] -notmatch '^#') {
        $key = $matches[1].Trim()
        $value = $matches[2].Trim()
        [System.Environment]::SetEnvironmentVariable($key, $value, 'Process')
    }
}

# 设置为 engine 模式
$env:BKFLOW_MODULE_TYPE = 'engine'
$env:DJANGO_SETTINGS_MODULE = 'config.dev'

# 启动 Worker
$queues = "celery,default,er_execute_default,er_schedule_default,pipeline,pipeline_additional_task,pipeline_priority,service_schedule,task_common_default,node_auto_retry_default"
celery -A config worker -Q $queues -l info -P gevent -c 100
```

**Celery Beat:**
```powershell
cd D:\program\project\BKFlow

# 加载环境变量
Get-Content .env | ForEach-Object {
    if ($_ -match '^([^=]+)=(.*)$' -and $matches[1] -notmatch '^#') {
        $key = $matches[1].Trim()
        $value = $matches[2].Trim()
        [System.Environment]::SetEnvironmentVariable($key, $value, 'Process')
    }
}

# 设置为 engine 模式
$env:BKFLOW_MODULE_TYPE = 'engine'
$env:DJANGO_SETTINGS_MODULE = 'config.dev'

# 启动 Beat
celery -A config beat -l info
```

## 🔑 关键配置说明

### Celery Worker 配置

**必须使用的参数：**
- `-A config` - 使用 config 模块（**不是** `blueapps.core.celery`）
- `-P gevent` - 使用 gevent 并发池（**不是** `eventlet` 或 `solo`）
- `-c 100` - 并发数 100（决策插件等复杂插件需要）
- `-Q <队列列表>` - 明确指定监听的队列

**监听的队列（10个）：**
```
celery
default
er_execute_default
er_schedule_default
pipeline
pipeline_additional_task
pipeline_priority
service_schedule
task_common_default
node_auto_retry_default
```

### Celery Beat 配置

**必须使用的参数：**
- `-A config` - 使用 config 模块（**不是** `blueapps.core.celery`）
- `-l info` - 日志级别

### 环境变量

**必需的环境变量：**
```powershell
$env:BKFLOW_MODULE_TYPE = 'engine'
$env:DJANGO_SETTINGS_MODULE = 'config.dev'
```

这些环境变量必须在启动 celery 命令之前设置。

## ✅ 验证启动是否成功

### 1. 检查进程

```powershell
Get-Process python | Where-Object { $_.Path -like "*bkflow_env*" }
```

**预期结果**：应该看到至少 2 个 Python 进程（Worker 和 Beat）

### 2. 检查 Worker 日志

Worker 窗口应显示：
```
-------------- celery@<hostname> v5.2.3 (dawn-chorus)
--- ***** ----- 
-- ******* ---- Windows-10-10.0.26200-SP0 2026-10-08 17:10:00
- *** --- * --- 
- ** ---------- [config]
- ** ---------- .> app:         proj:0x...
- ** ---------- .> transport:   redis://localhost:6379/0
- ** ---------- .> results:     disabled://
- *** --- * --- .> concurrency: 100 (gevent)
-- ******* ---- .> task events: ON
--- ***** ----- 
 -------------- [queues]
                .> celery           exchange=celery(direct) key=celery
                .> default          exchange=default(direct) key=default
                ...（共10个队列）
```

**关键检查点：**
- ✅ `transport: redis://localhost:6379/0` (使用 Redis)
- ✅ `concurrency: 100 (gevent)` (gevent 池，100并发)
- ✅ 显示 10 个队列
- ✅ 最后显示 `celery@<hostname> ready.`

### 3. 检查 Beat 日志

Beat 窗口应显示组件和变量模型加载，然后显示：
```
celery beat v5.2.3 (dawn-chorus) is starting.
```

## ⚠️ 常见错误和解决方案

### 错误 1：任务一直处于"正在执行"状态

**原因**：Celery Worker 没有启动或配置错误

**检查**：
1. Worker 窗口是否显示 `concurrency: 100 (gevent)`
2. Transport 是否为 `redis://localhost:6379/0`
3. 是否监听了所有必需的队列

### 错误 2：Worker 启动失败或立即退出

**可能原因**：
1. `config/dev.py` 中 BROKER_URL 配置错误（使用了 RabbitMQ）
2. Redis 服务没有运行
3. 使用了错误的 `-A` 参数

**解决方案**：
1. 检查 `config/dev.py` 第51行，确保使用 Redis
2. 启动 Redis: `Get-Service Redis | Start-Service`
3. 确保使用 `-A config`

### 错误 3：使用了错误的启动脚本

**不要使用以下脚本**（它们的配置是错误的）：
- ❌ `start-celery-worker-correct.ps1` (使用了 eventlet 和 blueapps.core.celery)
- ❌ `start-celery-worker-solo.ps1` (使用了 blueapps.core.celery)
- ❌ `start-celery-schedule-worker-solo.ps1` (使用了 blueapps.core.celery)
- ❌ `start-celery-execute-worker-solo.ps1` (使用了 blueapps.core.celery)

**只使用**：
- ✅ `test-celery-worker.ps1` (测试版，已验证)
- ✅ `test-celery-beat.ps1` (测试版，已验证)

## 📁 脚本文件位置

**测试脚本（推荐使用）：**
- `D:\program\project\BKFlow\scripts\test-celery-worker.ps1`
- `D:\program\project\BKFlow\scripts\test-celery-beat.ps1`

**原始脚本（存在语法问题，不推荐）：**
- `D:\program\project\BKFlow\scripts\start-celery-worker.ps1`
- `D:\program\project\BKFlow\scripts\start-celery-beat.ps1`

## 🔄 停止服务

### 停止所有 Celery 服务

```powershell
# 停止所有 bkflow_env 的 Python 进程
Get-Process python | Where-Object { $_.Path -like "*bkflow_env*" } | Stop-Process -Force
```

### 停止特定服务

找到进程 ID 后：
```powershell
Stop-Process -Id <进程ID> -Force
```

## 📝 启动顺序建议

完整的服务启动顺序：

1. **确认 MySQL 和 Redis 运行**
2. **启动 Interface** (8000)
3. **启动 Engine** (8001)
4. **启动 Celery Worker** ← 本文档
5. **启动 Celery Beat** ← 本文档
6. **启动 Frontend** (9007)

Interface 和 Engine 的启动参考：`D:\program\project\BKFlow\.claude\PROJECT_STARTUP.md`

## 🎯 为什么这些配置很重要

### 为什么必须用 gevent 而不是 eventlet？
- **eventlet 在 Windows 上无法正常处理任务**
- 任务会进入队列但不会被执行
- gevent 是文档验证过的正确方式

### 为什么必须用 -c 100？
- 决策插件等复杂插件需要并发处理
- solo 池（单线程）无法满足需求
- 100 是经过测试的最佳并发数

### 为什么必须用 -A config？
- `-A blueapps.core.celery` 会找不到正确的 Celery 应用配置
- 项目使用 `config` 模块作为 Celery 应用入口

### 为什么必须明确指定队列？
- 确保 Worker 监听所有必需的队列（包括 `celery` 队列）
- 避免任务被发送到未监听的队列

## 📚 相关文档

- [项目启动指南](PROJECT_STARTUP.md) - Interface、Engine、Frontend 启动
- [记忆索引](memory/MEMORY.md) - 项目记忆文件
- [技术文档](memory/bkflow-technical-guide.md) - 完整技术说明
- [Celery Worker 修复记录](memory/bkflow-celery-worker-fix.md) - 历史问题和修复

## 🔖 最后更新

- **日期**: 2026-10-08
- **验证者**: Claude (Kiro)
- **状态**: ✅ 全部验证通过

---

**重要提醒**：
1. 始终使用测试脚本（test-celery-*.ps1）启动
2. 确保 config/dev.py 使用 Redis 作为 BROKER_URL
3. 启动后检查日志，确认 transport 为 redis 且 concurrency 为 100 (gevent)
4. 如遇问题，优先查看本文档的"常见错误和解决方案"部分
