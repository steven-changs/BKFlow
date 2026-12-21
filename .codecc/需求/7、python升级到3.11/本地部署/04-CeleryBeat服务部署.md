# Celery Beat 服务本地部署指南

**模块**: Celery Beat (定时任务调度器)  
**端口**: 无（后台进程）  
**模块类型**: `BKFLOW_MODULE_TYPE=engine`  
**启动脚本**: `scripts/test-celery-beat.ps1`  
**Broker**: Redis (localhost:6379)

---

## 📋 问题列表

### 问题 1: 环境变量未加载导致启动失败

**症状**：
与 Celery Worker 类似，如果环境变量未正确加载，Django 无法初始化，Beat 服务无法启动。

**根本原因**：
- 直接运行 `celery -A config beat` 时，`.env` 文件未被加载
- 缺少必需的环境变量

**解决方案**：
使用启动脚本 `test-celery-beat.ps1`，它会自动加载 `.env` 文件。

---

### 问题 2: 与 Celery Worker 的关系

**重要提示**：
- Celery Beat **只负责调度**，不执行任务
- Beat 将定时任务发送到队列
- **必须同时运行 Celery Worker** 来实际执行任务

**工作流程**：
```
Celery Beat → 到时间 → 发送任务到队列 → Celery Worker 执行任务
```

**验证方法**：

1. 先启动 Celery Worker
2. 再启动 Celery Beat
3. 检查 Worker 日志，应该看到 Beat 发送的任务被执行

---

### 问题 3: 调度数据库文件冲突

**症状**：
如果多个 Celery Beat 实例同时运行，会导致调度数据库文件冲突。

**解决方案**：
- **同一时间只能运行一个 Celery Beat 实例**
- 如果需要重启，先停止旧实例

**检查是否有多个实例**：
```powershell
Get-Process | Where-Object { $_.CommandLine -like "*celery*beat*" }
```

---

## 🚀 启动步骤

### 方式 1: 使用启动脚本在新窗口（推荐）

```powershell
# 在项目根目录执行
cd D:\program\project\BAK1\BKFlow

# 在新窗口启动
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd D:\program\project\BAK1\BKFlow; .\scripts\test-celery-beat.ps1"
```

### 方式 2: 直接执行脚本

```powershell
cd D:\program\project\BAK1\BKFlow
.\scripts\test-celery-beat.ps1
```

---

## ✅ 验证服务状态

### 检查进程是否运行

```powershell
Get-Process | Where-Object { $_.ProcessName -like "*celery*" -or $_.CommandLine -like "*beat*" } | Select-Object Id, ProcessName, StartTime
```

### 检查启动日志

启动成功后应看到：
```
====================================
BKFlow Celery Beat
====================================

[OK] Loading .env file
[OK] Module type: engine
[OK] Broker: redis://localhost:6379/0

Starting Celery Beat...

[local_settings] 本地开发配置已加载
[local_settings] 已禁用 get_user_timezone API 调用
update component models
update variable models finish

celery beat v5.3.6 (emerald-rush) is starting.
__    -    ... partition0-
LocalTime -> 2026-10-20 18:00:00
Configuration ->
    . broker -> redis://localhost:6379/0
    . loader -> celery.loaders.app.AppLoader
    . scheduler -> celery.beat.PersistentScheduler
    . db -> celerybeat-schedule
    . logfile -> [stderr]@%INFO
    . maxinterval -> 5.00 minutes (300s)
```

**关键检查点**：
- ✅ `broker -> redis://localhost:6379/0`
- ✅ `scheduler -> celery.beat.PersistentScheduler`
- ✅ 没有报错信息

### 观察调度日志

Beat 运行后，会定期输出调度信息：
```
[INFO/MainProcess] Scheduler: Sending due task bkflow.task.celery.tasks.dispatch_timeout_nodes
[INFO/MainProcess] Scheduler: Sending due task pipeline.engine.tasks.node_timeout_check
```

---

## 🐛 常见问题排查

### 问题: Beat 启动失败 - 环境变量未加载

**解决方案**：使用启动脚本，参考 Engine 和 Celery Worker 的环境变量问题。

### 问题: 调度任务但没有执行

**原因**: Celery Worker 未运行

**解决方案**：
1. 检查 Celery Worker 是否运行
2. 检查 Worker 是否监听了对应的队列

```powershell
# 检查 Worker 进程
Get-Process -Name celery -ErrorAction SilentlyContinue
```

### 问题: 数据库锁定错误

**症状**：
```
[ERROR/MainProcess] beat: DatabaseError: database is locked
```

**原因**: 多个 Beat 实例同时运行

**解决方案**：
```powershell
# 停止所有 Beat 进程
Get-Process | Where-Object { $_.CommandLine -like "*celery*beat*" } | Stop-Process -Force

# 删除调度数据库文件（可选）
Remove-Item celerybeat-schedule -ErrorAction SilentlyContinue

# 重新启动单个 Beat 实例
.\scripts\test-celery-beat.ps1
```

---

## 📁 相关文件

### 核心配置文件

| 文件 | 作用 | 关键配置 |
|------|------|----------|
| `config/__init__.py` | Celery app 定义 | Beat 调度配置 |
| `config/dev.py` | Django 配置 | `BROKER_URL` |
| `celerybeat-schedule` | 调度数据库 | Beat 自动生成 |

### 启动脚本

| 脚本 | 位置 | 说明 |
|------|------|------|
| `test-celery-beat.ps1` | `scripts/` | Beat 服务启动脚本 |

---

## 📝 启动脚本完整内容

参见：`本地部署/scripts/test-celery-beat.ps1`

---

## 🔗 参考文档

- `.claude/memory/bkflow-startup-guide.md` - 服务启动操作手册
- `本地部署/03-CeleryWorker服务部署.md` - Celery Worker 部署（Beat 依赖 Worker）

---

## ⚠️ 注意事项

1. **必须先启动 Celery Worker**：Beat 只调度，Worker 执行
2. **同时只能运行一个 Beat 实例**：避免调度冲突
3. **依赖 Redis**：确保 Redis 服务运行
4. **`celerybeat-schedule` 文件**：不要手动编辑，由 Beat 自动管理
5. **定时任务配置**：在代码中通过 `@periodic_task` 或 `beat_schedule` 配置

---

## 🔄 与其他服务的关系

### Beat 依赖的服务

- **Redis**: Broker（必需）
- **Celery Worker**: 执行任务（必需）
- **Engine**: 提供任务定义（必需）

### 建议启动顺序

1. Interface (8000)
2. Engine (8001)
3. **Celery Worker** ← 先启动
4. **Celery Beat** ← 后启动
5. Frontend (9007)

---

## 💡 调试技巧

### 查看注册的定时任务

```powershell
python -c "
import os
os.environ['DJANGO_SETTINGS_MODULE'] = 'config.dev'
os.environ['BKFLOW_MODULE_TYPE'] = 'engine'
import django
django.setup()
from config import celery_app
print('Beat schedule:')
for name, task in celery_app.conf.beat_schedule.items():
    print(f'  - {name}: {task}')
"
```

### 使用 debug 日志级别

```powershell
celery -A config beat -l debug
```

### 手动触发定时任务测试

```powershell
python -c "
import os
os.environ['DJANGO_SETTINGS_MODULE'] = 'config.dev'
os.environ['BKFLOW_MODULE_TYPE'] = 'engine'
import django
django.setup()
from bkflow.task.celery.tasks import dispatch_timeout_nodes
result = dispatch_timeout_nodes.delay()
print('Task ID:', result.id)
"
```

---

**最后更新**: 2026-10-20  
**Python 版本**: 3.11.15  
**Celery 版本**: 5.3.6  
**依赖**: Redis, Celery Worker
