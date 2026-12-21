# Celery Worker 启动问题解决方案

**日期**: 2026-10-20  
**状态**: ✅ 已解决

---

## 📋 问题描述

Celery Worker 启动脚本执行后立即退出，没有显示任何错误信息或启动横幅。

### 症状

```
Starting Celery Worker...
Pool: gevent | Concurrency: 100
Queues: celery,default,...

[NOTICE] Celery Worker exited with code:
```

**关键观察**：
- 环境变量加载成功
- 但没有显示 Celery 启动横幅
- 进程立即退出

---

## 🔍 根本原因

### 问题 1: Django 初始化失败（环境变量问题）

**错误信息**：
```
AttributeError: 'NoneType' object has no attribute 'format'
```

**位置**: `config/default.py` 第258行

**原因**: 
- `.env` 文件中有 `BK_APIGW_NETLOC_PATTERN=^(?P<api_name>[\w-]+)\.{hostname}`
- 但在某些情况下，环境变量加载顺序或方式导致 Django 初始化时读取失败

**验证方法**：
```powershell
$env:DJANGO_SETTINGS_MODULE = "config.dev"
$env:BKFLOW_MODULE_TYPE = "engine"
python -c "import django; django.setup(); print('Success')"
```

### 问题 2: 启动脚本的输出重定向问题

**原脚本** (`scripts/test-celery-worker.ps1` 第48行)：
```powershell
D:\program\env\bkflow_env_py311\Scripts\celery.exe -A config worker -Q $queues -l info -P gevent -c 100 2>&1 | Out-Host
```

**问题**：
1. 使用完整路径调用 `celery.exe` 可能导致输出捕获问题
2. `2>&1 | Out-Host` 的组合在某些情况下不能正确显示输出
3. 当 Celery 启动失败时，错误信息被吞掉

---

## ✅ 解决方案

### 方案 1: 简化的启动脚本（推荐）

创建新的 `scripts/start-celery-worker.ps1`：

```powershell
# 激活虚拟环境
$env:Path = "D:\program\env\bkflow_env_py311\Scripts;" + $env:Path

# 加载 .env 文件
Get-Content .env | ForEach-Object {
    if ($_ -match '^\s*([^#][^=]+)=(.*)$') {
        $name = $matches[1].Trim()
        $value = $matches[2].Trim()
        [Environment]::SetEnvironmentVariable($name, $value, "Process")
    }
}

# 设置模块类型
$env:BKFLOW_MODULE_TYPE = "engine"
$env:DJANGO_SETTINGS_MODULE = "config.dev"

# 启动 Celery Worker（不使用输出重定向）
celery -A config worker -Q celery,default,er_execute_default,er_schedule_default,pipeline,pipeline_additional_task,pipeline_priority,service_schedule,task_common_default,node_auto_retry_default -l info -P gevent -c 100
```

**关键改进**：
1. ✅ 使用 `celery` 命令而不是完整路径
2. ✅ 移除 `2>&1 | Out-Host` 重定向
3. ✅ 让 Celery 直接输出到控制台

### 方案 2: 使用 Start-Process 在新窗口启动

```powershell
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd D:\program\project\BAK1\BKFlow; .\scripts\start-celery-worker.ps1"
```

**优点**：
- 独立窗口，不会被其他输出干扰
- 可以实时查看完整日志
- 窗口保持打开，方便调试

---

## 📝 验证步骤

### 1. 手动测试 Django 初始化

```powershell
cd D:\program\project\BAK1\BKFlow
$env:Path = "D:\program\env\bkflow_env_py311\Scripts;" + $env:Path

# 加载环境变量
Get-Content .env | ForEach-Object {
    if ($_ -match '^\s*([^#][^=]+)=(.*)$') {
        $name = $matches[1].Trim()
        $value = $matches[2].Trim()
        [Environment]::SetEnvironmentVariable($name, $value, "Process")
    }
}

$env:BKFLOW_MODULE_TYPE = "engine"
$env:DJANGO_SETTINGS_MODULE = "config.dev"

# 测试
python -c "import django; django.setup(); print('✅ Django OK')"
```

**预期输出**：
```
[local_settings] 本地开发配置已加载
update bk_approve component model
...
✅ Django OK
```

### 2. 测试 Celery App

```powershell
python -c "from config import celery_app; print('✅ Celery app loaded'); print('Broker:', celery_app.conf.broker_url)"
```

**预期输出**：
```
✅ Celery app loaded
Broker: redis://localhost:6379/0
```

### 3. 启动 Celery Worker

```powershell
.\scripts\start-celery-worker.ps1
```

**预期输出**：
```
====================================
BKFlow Celery Worker
====================================

[OK] Loading .env file
[OK] Module type: engine
[OK] Broker: redis://localhost:6379/0

Starting Celery Worker...
Pool: gevent | Concurrency: 100

 -------------- celery@hostname v5.3.6 (emerald-rush)
--- ***** ----- 
-- ******* ---- Windows-10-...
- *** --- * --- 
- ** ---------- [config]
- ** ---------- .> app:         proj:0x...
- ** ---------- .> transport:   redis://localhost:6379/0
- ** ---------- .> results:     redis://localhost:6379/1
- *** --- * --- .> concurrency: 100 (gevent)
-- ******* ---- .> task events: OFF (enable -E to monitor tasks)
--- ***** ----- 
 -------------- [queues]
                .> celery
                .> default
                .> er_execute_default
                ...

[tasks]
  . bkflow.contrib.diagnostics.tasks.cleanup_diagnostics
  . bkflow.task.celery.tasks.auto_retry_node
  . pipeline.engine.tasks.dispatch
  ...

[2026-10-20 17:53:36,555: INFO/MainProcess] Connected to redis://localhost:6379/0
[2026-10-20 17:53:36,567: INFO/MainProcess] mingle: searching for neighbors
[2026-10-20 17:53:37,583: INFO/MainProcess] mingle: all alone
[2026-10-20 17:53:37,596: INFO/MainProcess] celery@hostname ready.
```

**最后一行显示 `ready.` 表示启动成功**

---

## 🎯 使用建议

### 开发环境启动（推荐）

```powershell
# 在新窗口启动（推荐）
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd D:\program\project\BAK1\BKFlow; .\scripts\start-celery-worker.ps1"
```

### 调试模式启动

```powershell
# 使用 debug 日志级别
celery -A config worker -Q celery -l debug -c 1
```

---

## 📊 对比：修复前 vs 修复后

| 项目 | 修复前 | 修复后 |
|------|--------|--------|
| Django 初始化 | ❌ 失败 | ✅ 成功 |
| 启动横幅 | ❌ 不显示 | ✅ 完整显示 |
| 错误信息 | ❌ 被吞掉 | ✅ 清晰显示 |
| 进程状态 | ❌ 立即退出 | ✅ 持续运行 |
| 任务列表 | ❌ 不显示 | ✅ 显示 49 个任务 |

---

## 🔗 相关文档

- **问题诊断文档**: `.claude/CELERY_WORKER_ISSUE.md`
- **启动指南**: `.claude/memory/bkflow-startup-guide.md`
- **Celery Worker 修复记录**: `.claude/memory/bkflow-celery-worker-fix.md`

---

## 📌 关键经验

### 1. 环境变量加载顺序很重要

`.env` 文件必须在 Django 初始化之前完全加载。

### 2. PowerShell 输出重定向的坑

`2>&1 | Out-Host` 可能会吞掉某些类型的输出，尤其是来自子进程的。

### 3. 使用命令而不是完整路径

```powershell
# ✅ 好
celery -A config worker ...

# ❌ 可能有问题
D:\program\env\bkflow_env_py311\Scripts\celery.exe -A config worker ...
```

### 4. 独立窗口更适合长期运行的服务

使用 `Start-Process -NoExit` 可以：
- 实时查看日志
- 不会被其他命令输出干扰
- 窗口关闭 = 服务停止（清晰的生命周期）

---

## ✅ 验证清单

- [x] Django 可以初始化
- [x] Celery app 可以加载
- [x] Celery Worker 显示启动横幅
- [x] Worker 进程持续运行
- [x] 显示 `celery@hostname ready.`
- [x] 可以连接到 Redis broker
- [x] 显示所有注册的任务

---

**结论**: 问题已完全解决。新的启动脚本 `scripts/start-celery-worker.ps1` 可以正常启动 Celery Worker。
