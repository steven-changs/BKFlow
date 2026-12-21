---
name: bkflow-startup-guide
description: BKFlow服务启动操作手册 - 完整的启动流程和常见问题解决方案
metadata:
  type: reference
  last_updated: 2026-10-09
---

# BKFlow 服务启动操作手册

> 本文档提供完整的项目启动流程，确保可以一次性成功启动所有服务。

**完整文档位置**：`D:\program\project\BKFlow\.claude\PROJECT_STARTUP.md`

---

## 🚀 快速启动（推荐使用 /startup Skill）

### 使用 Skill 启动（最简单）

```bash
# 查看服务状态
/startup status

# 启动所有服务（会打开 5 个独立窗口）
/startup all

# 启动单个服务
/startup celery-worker
/startup celery-beat
/startup engine
/startup frontend
/startup interface

# 停止服务
/startup stop celery-worker
/startup close              # 关闭所有服务
```

**优点：**
- ✅ 自动打开独立窗口
- ✅ 实时查看日志
- ✅ 自动按正确顺序启动
- ✅ 窗口保持打开，方便调试

---

## 📋 环境信息

- **操作系统**: Windows 11 Pro (10.0.26200)
- **Python 环境**: `D:\program\env\bkflow_env` (虚拟环境)
- **Node.js**: v24.14.1
- **数据库**: MySQL 8.0 (端口 3306)
- **Redis**: 端口 6379
- **项目路径**: `D:\program\project\BKFlow`

---

## 🎯 服务端口

| 服务 | 端口 | 用途 |
|------|------|------|
| Interface | 8000 | Django 后端 API 服务 |
| Engine | 8001 | 流程引擎服务 |
| Frontend | 9007 | Vue.js 前端开发服务器 |
| Celery Worker | - | 异步任务队列 |
| Celery Beat | - | 定时任务调度器 |

---

## 📝 启动顺序（推荐）

1. **Interface** (8000) - 后端 API
2. **Engine** (8001) - 流程引擎
3. **Celery Worker** - 任务执行
4. **Celery Beat** - 定时调度
5. **Frontend** (9007) - 前端界面

**使用 Skill：** `/startup all` 会自动按此顺序启动

---

## 🔧 启动脚本

### 方法 1: 使用 /startup Skill（推荐）

```bash
/startup all
```

### 方法 2: 手动启动脚本

```powershell
# 项目根目录下执行
.\scripts\start-interface.ps1
.\scripts\start-engine.ps1
.\scripts\test-celery-worker.ps1
.\scripts\test-celery-beat.ps1
.\scripts\start-frontend.ps1

# 一键启动所有（但不会打开独立窗口）
.\scripts\start-all.ps1
```

### 方法 3: 使用 Start-Process（在新窗口启动）

```powershell
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd D:\program\project\BKFlow; .\scripts\start-interface.ps1"
```

---

## ✅ 验证服务状态

### 使用 Skill（推荐）

```bash
/startup status
```

### 手动检查端口

```powershell
Get-NetTCPConnection -LocalPort 8000,8001,9007 -State Listen -ErrorAction SilentlyContinue | Select-Object LocalPort,State
```

**预期输出：**
```
LocalPort  State
---------  -----
     8000  Listen
     8001  Listen
     9007  Listen
```

---

## 🌐 访问服务

- **前端应用**: https://localhost:9007
- **后端 API**: http://localhost:8000/api/
- **Swagger 文档**: http://localhost:8000/swagger/

**注意：** 使用 `local_settings.py` 配置后，无需登录即可访问（自动使用 admin 用户）

---

## 🛑 停止服务

### 使用 Skill（推荐）

```bash
# 停止单个服务
/startup stop celery-worker

# 停止所有服务
/startup close
```

### 使用脚本

```powershell
.\scripts\stop-all.ps1
```

### 手动停止特定端口

```powershell
# 停止 Interface (8000)
Get-NetTCPConnection -LocalPort 8000 -State Listen -ErrorAction SilentlyContinue | Select-Object OwningProcess | ForEach-Object { Stop-Process -Id $_.OwningProcess -Force }

# 停止 Frontend (9007)
Get-NetTCPConnection -LocalPort 9007 -State Listen -ErrorAction SilentlyContinue | Select-Object OwningProcess | ForEach-Object { Stop-Process -Id $_.OwningProcess -Force }

# 停止 Engine (8001)
Get-NetTCPConnection -LocalPort 8001 -State Listen -ErrorAction SilentlyContinue | Select-Object OwningProcess | ForEach-Object { Stop-Process -Id $_.OwningProcess -Force }
```

---

## ⚙️ Celery 服务配置

### 关键配置

**Broker:** Redis (端口 6379)
```python
BROKER_URL = "redis://localhost:6379/0"
```

**不要使用 RabbitMQ：** `amqp://guest:guest@localhost:5672/`

### Celery Worker 配置

**必须使用 gevent 池：**
```powershell
celery -A config worker -Q <queues> -l info -P gevent -c 100
```

**不要使用：**
- `-P eventlet` ❌
- `-P solo` ❌
- `-P threads` ❌

### 队列列表

```
celery,default,er_execute_default,er_schedule_default,pipeline,
pipeline_additional_task,pipeline_priority,service_schedule,
task_common_default,node_auto_retry_default
```

---

## 🐛 常见问题

### 1. 端口被占用

**现象：**
```
Error: listen EADDRINUSE: address already in use ::1:9007
```

**解决：**
```bash
/startup stop frontend
/startup frontend
```

或手动：
```powershell
Get-NetTCPConnection -LocalPort 9007 -State Listen | Select-Object OwningProcess | ForEach-Object { Stop-Process -Id $_.OwningProcess -Force }
.\scripts\start-frontend.ps1
```

---

### 2. MySQL 连接失败 (Too many connections)

**现象：**
```
ERROR 1040 (HY000): Too many connections
```

**解决：**
```powershell
# 重启 MySQL 服务（需要管理员权限）
net stop MySQL80
net start MySQL80
```

**预防：**
- 项目已配置 `local_settings.py`，使用 FakeUser 避免数据库连接泄漏
- 中间件不再查询数据库，只使用内存对象

---

### 3. Celery Worker 启动失败

**现象：**
```
Error: eventlet installed but not gevent
```

**解决：**
- 确保使用 `.\scripts\test-celery-worker.ps1`
- 或手动指定 `-P gevent -c 100`

**验证：**
启动日志应显示：
```
celery@hostname v5.x.x (...)
pool: gevent
concurrency: 100
```

---

### 4. 前端服务检测不到

**现象：**
```bash
/startup status
# 输出：❌ frontend: Not running
# 但实际前端服务正在运行
```

**原因：** MCP 进程可能缓存了旧代码

**解决：**
1. 重启 Claude Code
2. 重新测试 `/startup status`

**相关文档：** [[mcp-frontend-detection-fix]]

---

### 5. 频繁的 302 重定向请求

**现象：**
```
INFO "GET /api/bk-login/.../userinfo/ HTTP/1.1" 302 0
（一秒好几次）
```

**解决：**
- 项目已通过 `local_settings.py` 禁用外部 API 调用
- 配置自动生效，无需手动操作

**验证：**
启动日志应显示：
```
[local_settings] 已禁用 get_user_timezone API 调用
```

---

## 📦 本地开发配置

### local_settings.py

项目根目录下的 `local_settings.py` 包含本地开发的关键配置：

**特性：**
- ✅ 禁用登录验证（使用 FakeUser）
- ✅ 禁用 CSRF 保护
- ✅ 禁用外部 API 调用（bk-login userinfo）
- ✅ 固定时区为 Asia/Shanghai
- ✅ 完全不查询数据库的中间件

**注意：**
- `local_settings.py` 不在版本控制中（已添加到 `.gitignore`）
- 仅用于本地开发，不要部署到生产环境

---

## 📊 正常启动日志

### Interface 服务

```
====================================
BKFlow Interface Service
====================================

[OK] Environment variables loaded
[OK] Module type: interface
[OK] Port: 8000

[local_settings] 本地开发配置已加载
[DisableLoginMiddleware] 已初始化 - 使用 FakeUser，不查询数据库
[local_settings] 已禁用 get_user_timezone API 调用

Starting development server at http://0.0.0.0:8000/
```

### Celery Worker

```
 -------------- celery@DESKTOP-xxx v5.x.x
--- ***** -----
-- ******* ---- Windows-xxx
- *** --- * ---
- ** ---------- [config]
- ** ---------- .> app:         config:0x...
- ** ---------- .> transport:   redis://localhost:6379/0
- ** ---------- .> results:     redis://localhost:6379/1
- *** --- * --- .> concurrency: 100 (gevent)
-- ******* ----
--- ***** -----
 -------------- [queues]
                .> celery
                .> default
                .> er_execute_default
                ...
```

---

## 🔗 相关文档

- **完整启动指南**: `.claude/PROJECT_STARTUP.md`
- **Celery 专项指南**: `.claude/CELERY_STARTUP.md`
- **技术文档**: [[bkflow-technical-guide]]
- **Celery Worker 修复**: [[bkflow-celery-worker-fix]]
- **MCP 前端检测修复**: [[mcp-frontend-detection-fix]]

---

## 📌 重要提示

### 使用 /startup Skill 的优势

1. **自动管理窗口** - 每个服务独立窗口，实时查看日志
2. **智能检测** - 准确识别服务运行状态
3. **一键操作** - 简单命令代替复杂的 PowerShell
4. **按序启动** - 自动按正确顺序启动服务
5. **错误提示** - 启动失败时清晰的错误信息

### 窗口管理

- ✅ 所有服务窗口**必须保持打开**
- ✅ 关闭窗口 = 停止服务
- ✅ 可以在窗口中查看实时日志
- ✅ Ctrl+C 可以优雅停止服务

---

**Why:** 启动流程需要标准化，避免每次重新摸索和试错。使用 Skill 可以大幅提升效率。

**How to apply:** 
- 新会话中直接使用 `/startup` 命令
- 遇到问题先查看本文档的常见问题部分
- 如果是新问题，解决后记录到相关文档
