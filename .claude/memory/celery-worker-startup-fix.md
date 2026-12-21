---
name: celery-worker-startup-fix
description: Celery Worker 启动脚本的输出重定向问题修复 - 2026-10-20
metadata:
  type: feedback
---

# Celery Worker 启动脚本修复

**问题日期**：2026-10-20  
**解决日期**：2026-10-20

## 问题描述

`scripts/test-celery-worker.ps1` 脚本启动 Celery Worker 后立即退出，没有显示启动横幅或错误信息。

## 根本原因

### 1. Django 初始化正常

通过手动测试确认，Django 可以正常初始化：
```powershell
python -c "import django; django.setup(); print('Success')"
# 输出：✅ Django initialized successfully!
```

### 2. 脚本问题：输出重定向

**原脚本第48行**：
```powershell
D:\program\env\bkflow_env_py311\Scripts\celery.exe -A config worker -Q $queues -l info -P gevent -c 100 2>&1 | Out-Host
```

**问题**：
- 使用完整路径 `celery.exe` + `2>&1 | Out-Host` 组合导致输出被吞掉
- Celery 的启动信息没有正确显示在控制台
- 用户看不到实际的错误或成功信息

## 解决方案

### 创建新的启动脚本

`scripts/start-celery-worker.ps1`：

```powershell
# 关键改进
celery -A config worker -Q $queues -l info -P gevent -c 100
```

**改进点**：
1. ✅ 使用 `celery` 命令代替完整路径
2. ✅ 移除 `2>&1 | Out-Host` 输出重定向
3. ✅ 让 Celery 直接输出到控制台

### 推荐使用方式

```powershell
# 在新窗口启动（推荐）
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd D:\program\project\BAK1\BKFlow; .\scripts\start-celery-worker.ps1"
```

## 验证结果

启动成功后会显示：

```
====================================
BKFlow Celery Worker
====================================

[OK] Loading .env file
[OK] Module type: engine
[OK] Broker: redis://localhost:6379/0

 -------------- celery@hostname v5.3.6 (emerald-rush)
--- ***** ----- 
-- ******* ---- 
- ** ---------- .> transport:   redis://localhost:6379/0
- ** ---------- .> results:     redis://localhost:6379/1
- *** --- * --- .> concurrency: 100 (gevent)
 -------------- [queues]
                .> celery
                .> default
                ...

[tasks]
  . bkflow.task.celery.tasks.auto_retry_node
  . pipeline.engine.tasks.dispatch
  ...

[INFO/MainProcess] celery@hostname ready.
```

**最后一行显示 `ready.` 表示成功**

## Why 这很重要

- **可见性**：开发者需要看到 Celery 是否真的启动成功
- **调试**：错误信息必须能被看到，不能被吞掉
- **确认**：需要看到完整的任务列表和队列配置

## How to apply

1. **使用新脚本**：`.\scripts\start-celery-worker.ps1`
2. **在新窗口启动**：使用 `Start-Process` 命令
3. **验证启动**：确认看到 `celery@hostname ready.` 消息

## 教训

### PowerShell 输出重定向的坑

- `2>&1 | Out-Host` 在某些情况下会导致输出丢失
- 对于交互式控制台应用，最好让其直接输出
- 使用完整路径调用 exe 可能影响输出行为

### 调试建议

- 遇到"静默失败"时，先用最简配置测试
- 使用 `-l debug` 查看详细日志
- 在新窗口启动可以更清楚地看到问题

相关：[[bkflow-celery-worker-fix]]、[[bkflow-startup-guide]]、[[bkflow-technical-guide]]
