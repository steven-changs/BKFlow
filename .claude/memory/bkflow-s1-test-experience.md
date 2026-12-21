---
name: bkflow-s1-test-experience
description: S1 执行丢失测试经验 - 消息队列、格式、本地环境限制
metadata:
  type: project
  date: 2026-10-16
---

# S1 执行丢失测试经验

**任务：** 验证 BKFlow 三期流程防卡检测功能 - S1 (execute_dispatch_lost)

**结果：** 未完成，但发现了关键技术问题和解决方案

---

## 🔍 关键发现

### 1. 消息队列位置

**问题：** 执行消息不在预期的 `er_execute_default` 队列中

**实际：** 消息在 `task` 队列中

**验证方法：**
```python
import redis
r = redis.Redis(host='localhost', port=6379, db=0)
r.llen('task')  # 查看队列长度
```

### 2. 消息格式

**问题：** 消息不是 JSON 格式，无法直接解析

**实际：** 消息使用 **Python pickle 序列化 + base64 编码**

**消息结构：**
```json
{
  "body": "gAJjX19idWlsdGluX18K...",  // pickle + base64
  "content-type": "application/x-python-serialize",
  "headers": {
    "task": "pipeline.engine.tasks.pipeline_engine_execute"
  }
}
```

**解析方法：**
```python
import pickle
import base64

body = pickle.loads(base64.b64decode(body_raw))
```

### 3. 本地环境架构限制

**官方环境：** Engine 和 Celery Worker 是独立进程，可单独停止 Worker

**本地环境：** 点击"继续"需要 Engine 处理请求

**正确做法：** 停止 **Celery Worker**，保持 **Engine 运行**

**错误做法：** 停止 Engine → 请求无法处理 → 节点状态不变

### 4. Celery 日志缺失

**问题：** Worker 和 Beat 执行任务时没有日志输出

**可能原因：**
- 日志级别设置
- 日志被重定向
- gevent 模式的日志问题

**建议：**
```powershell
celery -A config worker -Q ... -l debug --logfile=worker.log
```

---

## ✅ 正确的测试流程

1. 停止 **Celery Worker**（不是 Engine）
2. 在 UI 点击"继续"
3. 使用 v2 脚本删除消息（支持 pickle）
4. 启动 Celery Worker
5. 等待 6-7 分钟
6. 检查诊断案例

---

## 🔧 改进的工具

**删除消息脚本 v2：** `scripts/delete-execute-message-v2.py`

**改进：**
- ✅ 扫描所有队列（不只是预期队列）
- ✅ 支持 pickle 格式解析
- ✅ 过滤延迟消息（eta 字段）
- ✅ 详细的确认信息

---

## 📚 相关文档

- 完整总结：`scripts/s1-test-summary.md`
- 官方验证文档：`owner/需求/4、流程防卡/验证文档.md`
- 测试指南：`scripts/s1-test-guide.md`

---

## Why 这很重要

S1 是最常见的卡住类型之一，理解其测试方法对于：
1. 验证检测系统是否正常工作
2. 为其他类型（S2-S6）测试打下基础
3. 确保生产环境的可靠性

本地环境与官方环境的差异需要特别注意，不能简单套用官方测试方法。

---

## How to apply

**下次测试时：**
1. 使用 `delete-execute-message-v2.py` 脚本
2. 停止 Worker 而不是 Engine
3. 启用 debug 级别日志
4. 每步验证结果

**生产环境：**
- 需要独立的 Celery 进程管理
- 使用周期任务触发（独立队列）
- 配置详细的监控和日志

相关：[[bkflow-technical-guide]], [[bkflow-startup-guide]]
