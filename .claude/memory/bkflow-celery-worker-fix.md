---
name: bkflow-celery-worker-fix
description: Celery Worker 启动脚本的关键修复 - eventlet 改为 gevent，添加队列配置
metadata:
  type: feedback
---

# Celery Worker 启动脚本修复记录

**问题日期**：2026-09-29

## 问题描述

启动脚本 `scripts/start-celery-worker.ps1` 中的配置与文档不一致，导致任务无法执行。

## 错误配置

**原脚本第33行**：
```powershell
celery -A blueapps.core.celery worker -l info -P eventlet
```

**三个错误**：
1. `-A blueapps.core.celery` → 应该是 `-A config`
2. `-P eventlet` → 应该是 `-P gevent`（eventlet 在 Windows 上无法正常工作）
3. 缺少 `-c 100` → 并发数100是必需的
4. 缺少 `-Q celery,...` → 没有明确指定监听的队列

## 正确配置

**修复后的配置**（参考文档第353行）：
```powershell
celery -A config worker -Q celery,default,er_execute_default,er_schedule_default,pipeline,pipeline_additional_task,pipeline_priority,service_schedule,task_common_default,node_auto_retry_default -l info -P gevent -c 100
```

## 修复内容

### 1. 修改 `config/dev.py`

将 BROKER_URL 从 RabbitMQ 改为 Redis：
```python
# BROKER_URL = "amqp://guest:guest@localhost:5672/"  # 注释掉
BROKER_URL = "redis://localhost:6379/0"              # 启用
```

### 2. 修改 `scripts/start-celery-worker.ps1`

添加：
- 加载 `.env` 文件
- 设置环境变量 `BKFLOW_MODULE_TYPE=engine`
- 设置环境变量 `DJANGO_SETTINGS_MODULE=config.dev`
- 修改 Celery 启动命令为正确配置

## 验证方法

启动后检查 Worker 窗口应显示：
```
.> transport:   redis://localhost:6379/0
.> concurrency: 100 (gevent)
[queues]
  .> celery
  .> default
  .> er_execute_default
  ...
```

最后一行显示：`celery@hostname ready.`

## Why 这很重要

- **eventlet** 在 Windows 上无法处理任务，队列中任务会一直积累
- **gevent -c 100** 支持100个并发，决策插件等复杂插件需要并发处理
- **明确指定队列** 确保 Worker 监听正确的队列（包括 celery 队列）

## 教训

**当文档明确说"已验证"时，文档就是标准答案**。应该：
1. 严格对照文档检查实际配置
2. 发现所有差异并逐一修正
3. 不要猜测或尝试其他方案

相关：[[bkflow-technical-guide]]、[[bkflow-startup-guide]]
