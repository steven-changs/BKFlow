# Celery Worker 服务本地部署指南

**模块**: Celery Worker (异步任务执行器)  
**端口**: 无（后台进程）  
**模块类型**: `BKFLOW_MODULE_TYPE=engine`  
**启动脚本**: `scripts/start-celery-worker.ps1`  
**Broker**: Redis (localhost:6379)

---

## 📋 问题列表

### 问题 1: Worker 启动后立即退出，无错误信息

**症状**：
```
====================================
BKFlow Celery Worker
====================================

[OK] Loading .env file
[OK] Module type: engine
[OK] Broker: redis://localhost:6379/0

Starting Celery Worker...
Pool: gevent | Concurrency: 100
Queues: celery,default,er_execute_default,...

[NOTICE] Celery Worker exited with code:

Press any key to close this window...
```

**关键观察**：
- ✅ 环境变量加载成功
- ✅ Broker 配置正确
- ❌ **没有显示 Celery 启动横幅**
- ❌ **没有显示任何错误信息**
- ❌ **进程立即退出**

**根本原因**：

**PowerShell 输出重定向问题**

原启动脚本 `test-celery-worker.ps1` 使用了错误的命令格式：
```powershell
# ❌ 错误的方式
D:\program\env\bkflow_env_py311\Scripts\celery.exe -A config worker -Q $queues -l info -P gevent -c 100 2>&1 | Out-Host
```

**问题分析**：
1. 使用完整路径调用 `celery.exe` 可能影响输出行为
2. `2>&1 | Out-Host` 输出重定向组合导致 Celery 的启动信息被吞掉
3. 用户看不到实际的错误或成功信息
4. 给人造成"进程立即退出"的假象

**解决方案**：

创建新的启动脚本 `start-celery-worker.ps1`：

```powershell
# ✅ 正确的方式
celery -A config worker -Q $queues -l info -P gevent -c 100
```

**关键改进**：
1. ✅ 使用 `celery` 命令而不是完整路径 `celery.exe`
2. ✅ 移除 `2>&1 | Out-Host` 输出重定向
3. ✅ 让 Celery 直接输出到控制台

**验证方法**：

使用新脚本启动后，应该看到完整的 Celery 启动横幅：
```
 -------------- celery@hostname v5.3.6 (emerald-rush)
--- ***** ----- 
-- ******* ---- Windows-10-10.0.26200-SP0
- *** --- * --- 
- ** ---------- [config]
- ** ---------- .> app:         proj:0x...
- ** ---------- .> transport:   redis://localhost:6379/0
- ** ---------- .> results:     redis://localhost:6379/1
- *** --- * --- .> concurrency: 100 (gevent)
-- ******* ---- .> task events: OFF
--- ***** ----- 
 -------------- [queues]
                .> celery
                .> default
                .> er_execute_default
                ...

[tasks]
  . bkflow.task.celery.tasks.auto_retry_node
  . pipeline.engine.tasks.dispatch
  ... (49 个任务)

[INFO/MainProcess] Connected to redis://localhost:6379/0
[INFO/MainProcess] mingle: searching for neighbors
[INFO/MainProcess] mingle: all alone
[INFO/MainProcess] celery@hostname ready.
```

**最后一行 `celery@hostname ready.` 表示启动成功**

---

### 问题 2: 必须使用 gevent 池，不能使用 eventlet

**症状**：
使用 `eventlet` 池时，Worker 启动正常，但任务无法执行，队列中任务一直积累。

**根本原因**：
- `eventlet` 在 Windows 上无法正常工作
- 特别是处理复杂插件（如决策插件）时需要并发支持
- 文档明确要求使用 `gevent -c 100`

**解决方案**：

**必须使用 gevent 池和 100 并发**：
```powershell
celery -A config worker -Q $queues -l info -P gevent -c 100
```

**不要使用**：
- ❌ `-P eventlet` - 在 Windows 上无法正常处理任务
- ❌ `-P solo` - 单进程，无并发
- ❌ `-P threads` - 线程池，性能不如 gevent
- ❌ `-P prefork` - 进程池，Windows 上有限制

**验证方法**：

启动日志应显示：
```
- *** --- * --- .> concurrency: 100 (gevent)
```

---

### 问题 3: 队列配置必须完整

**症状**：
如果只监听部分队列，某些任务不会被执行。

**必需的队列列表**：
```
celery,default,er_execute_default,er_schedule_default,pipeline,pipeline_additional_task,pipeline_priority,service_schedule,task_common_default,node_auto_retry_default
```

**解决方案**：

启动脚本中已包含完整队列列表：
```powershell
$queues = "celery,default,er_execute_default,er_schedule_default,pipeline,pipeline_additional_task,pipeline_priority,service_schedule,task_common_default,node_auto_retry_default"

celery -A config worker -Q $queues -l info -P gevent -c 100
```

**验证方法**：

启动日志应显示所有队列：
```
[queues]
  .> celery           exchange=celery(direct) key=celery
  .> default          exchange=default(direct) key=default
  .> er_execute_default
  .> er_schedule_default
  .> pipeline
  .> pipeline_additional_task
  .> pipeline_priority
  .> service_schedule
  .> task_common_default
  .> node_auto_retry_default
```

---

### 问题 4: Django 初始化失败（环境变量问题）

**症状**：
与 Engine 服务相同，如果环境变量未正确加载，Django 无法初始化。

**解决方案**：
确保使用启动脚本，脚本会自动加载 `.env` 文件。

详见问题1的解决方案。

---

## 🚀 启动步骤

### 方式 1: 使用启动脚本在新窗口（推荐）

```powershell
# 在项目根目录执行
cd D:\program\project\BAK1\BKFlow

# 在新窗口启动
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd D:\program\project\BAK1\BKFlow; .\scripts\start-celery-worker.ps1"
```

**优点**：
- 独立窗口，实时查看日志
- 不会被其他输出干扰
- 窗口关闭 = 服务停止

### 方式 2: 直接执行脚本

```powershell
cd D:\program\project\BAK1\BKFlow
.\scripts\start-celery-worker.ps1
```

---

## ✅ 验证服务状态

### 检查进程是否运行

```powershell
Get-Process -Name celery -ErrorAction SilentlyContinue | Select-Object Id, ProcessName, StartTime
```

预期输出：
```
   Id ProcessName StartTime          
   -- ----------- ---------          
12345 celery      2026/10/20 18:00:00
```

### 检查 Redis 连接

```powershell
# 测试 Redis 是否可访问
python -c "import redis; r = redis.Redis(host='localhost', port=6379, db=0); print('Redis ping:', r.ping())"
```

预期输出：
```
Redis ping: True
```

### 检查启动日志

完整的启动成功日志示例：
```
====================================
BKFlow Celery Worker
====================================

[OK] Loading .env file
[OK] Module type: engine
[OK] Broker: redis://localhost:6379/0

Starting Celery Worker...
Pool: gevent | Concurrency: 100
Queues: celery,default,er_execute_default,er_schedule_default,pipeline,pipeline_additional_task,pipeline_priority,service_schedule,task_common_default,node_auto_retry_default

[local_settings] 本地开发配置已加载
[local_settings] 已禁用 get_user_timezone API 调用
[local_settings] 中间件配置函数已定义，等待 config/dev.py 调用
update bk_approve component model
update debug_plugin component model
... (更新组件模型)
update component models finish
update bk_user_selector variable model
... (更新变量模型)
update variable models finish
 
 -------------- celery@hostname v5.3.6 (emerald-rush)
--- ***** ----- 
-- ******* ---- Windows-10-10.0.26200-SP0 2026-10-20 18:00:00
- *** --- * --- 
- ** ---------- [config]
- ** ---------- .> app:         proj:0x11604e00f90
- ** ---------- .> transport:   redis://localhost:6379/0
- ** ---------- .> results:     redis://localhost:6379/1
- *** --- * --- .> concurrency: 100 (gevent)
-- ******* ---- .> task events: OFF
--- ***** ----- 
 -------------- [queues]
                .> celery
                .> default
                .> er_execute_default
                .> er_schedule_default
                .> pipeline
                .> pipeline_additional_task
                .> pipeline_priority
                .> service_schedule
                .> task_common_default
                .> node_auto_retry_default

[tasks]
  . bkflow.contrib.diagnostics.tasks.cleanup_diagnostics
  . bkflow.contrib.diagnostics.tasks.run_stuck_recovery
  . bkflow.contrib.diagnostics.tasks.scan_stuck_callbacks
  . bkflow.contrib.diagnostics.tasks.scan_stuck_diagnostics
  . bkflow.contrib.diagnostics.tasks.scan_stuck_signatures
  . bkflow.contrib.expired_cleaner.tasks.clean_task
  . bkflow.statistics.tasks.summary_tasks.clean_expired_statistics_task
  . bkflow.statistics.tasks.summary_tasks.generate_daily_summary_task
  . bkflow.statistics.tasks.summary_tasks.generate_plugin_summary_task
  . bkflow.statistics.tasks.task_tasks.task_archive_statistics_task
  . bkflow.statistics.tasks.task_tasks.task_backfill_statistics_task
  . bkflow.statistics.tasks.task_tasks.task_created_statistics_task
  . bkflow.statistics.tasks.template_tasks.template_post_save_statistics_task
  . bkflow.task.celery.tasks.auto_retry_node
  . bkflow.task.celery.tasks.bkflow_periodic_task_start
  . bkflow.task.celery.tasks.cancel_open_plugin_runs
  . bkflow.task.celery.tasks.clean_expired_open_plugin_callback_refs
  . bkflow.task.celery.tasks.dispatch_timeout_nodes
  . bkflow.task.celery.tasks.execute_node_timeout_strategy
  . bkflow.task.celery.tasks.send_task_message
  . bkflow.task.signals.handlers.task_callback
  . blueapps.core.celery.celery.debug_task
  . celery.accumulate
  . celery.backend_cleanup
  . celery.chain
  . celery.chord
  . celery.chord_unlock
  . celery.chunks
  . celery.group
  . celery.map
  . celery.starmap
  . pipeline.contrib.periodic_task.tasks.bamboo_engine_periodic_task_start
  . pipeline.contrib.periodic_task.tasks.periodic_task_start
  . pipeline.engine.tasks.batch_wake_up
  . pipeline.engine.tasks.dispatch
  . pipeline.engine.tasks.expired_tasks_clean
  . pipeline.engine.tasks.heal_zombie_process
  . pipeline.engine.tasks.node_timeout_check
  . pipeline.engine.tasks.process_unfreeze
  . pipeline.engine.tasks.process_wake_up
  . pipeline.engine.tasks.service_schedule
  . pipeline.engine.tasks.start
  . pipeline.engine.tasks.wake_from_schedule
  . pipeline.engine.tasks.wake_up
  . pipeline.eri.celery.tasks.clean_expired_log
  . pipeline.eri.celery.tasks.execute
  . pipeline.eri.celery.tasks.schedule
  . pipeline.log.tasks.clean_expired_log

[2026-10-20 18:00:01,289: DEBUG/MainProcess] recreated blocker with handle 20
[2026-10-20 18:00:01,290: DEBUG/MainProcess] recreated blocker with handle 24
[2026-10-20 18:00:01,555: DEBUG/MainProcess] recreated blocker with handle 28
[2026-10-20 18:00:01,555: INFO/SpawnPoolWorker-1] child process 23408 calling self.run()
[2026-10-20 18:00:01,567: INFO/MainProcess] Connected to redis://localhost:6379/0
[2026-10-20 18:00:01,589: INFO/MainProcess] mingle: searching for neighbors
[2026-10-20 18:00:02,604: INFO/MainProcess] mingle: all alone
[2026-10-20 18:00:02,617: INFO/MainProcess] celery@hostname ready.
```

**关键检查点**：
- ✅ 显示 Celery 启动横幅
- ✅ `concurrency: 100 (gevent)`
- ✅ 显示所有10个队列
- ✅ 显示49个注册任务
- ✅ `Connected to redis://localhost:6379/0`
- ✅ **`celery@hostname ready.`** ← 最重要的标志

---

## 🐛 常见问题排查

### 问题: Worker 启动后立即退出，无错误信息

**原因**: 使用了旧的 `test-celery-worker.ps1` 脚本

**解决方案**: 使用新的 `start-celery-worker.ps1` 脚本

### 问题: 任务不执行，队列中任务积累

**可能原因**：
1. 使用了 `eventlet` 池
2. 队列配置不完整
3. Worker 未监听对应的队列

**排查步骤**：

1. 检查池类型：
```
.> concurrency: 100 (gevent)  ← 必须是 gevent
```

2. 检查队列列表：
```
[queues]
  .> celery
  .> default
  ... (应该有10个队列)
```

3. 检查任务是否注册：
```powershell
python -c "
import os
os.environ['DJANGO_SETTINGS_MODULE'] = 'config.dev'
os.environ['BKFLOW_MODULE_TYPE'] = 'engine'
import django
django.setup()
from config import celery_app
print('Registered tasks:')
for task_name in sorted(celery_app.tasks.keys()):
    if not task_name.startswith('celery.'):
        print(f'  - {task_name}')
"
```

### 问题: Redis 连接失败

**症状**：
```
[ERROR/MainProcess] consumer: Cannot connect to redis://localhost:6379/0
```

**解决方案**：

1. 检查 Redis 是否运行：
```powershell
Get-Process redis-server -ErrorAction SilentlyContinue
```

2. 如果未运行，启动 Redis
3. 测试连接：
```powershell
python -c "import redis; r = redis.Redis(); print(r.ping())"
```

### 问题: 环境变量未加载

**症状**: 与 Engine 服务相同的 Django 初始化错误

**解决方案**: 使用启动脚本，不要手动运行 `celery` 命令

---

## 📁 相关文件

### 核心配置文件

| 文件 | 作用 | 关键配置 |
|------|------|----------|
| `config/__init__.py` | Celery app 定义 | 从 `blueapps.core.celery` 导入 |
| `blueapps/core/celery/celery.py` | Celery 初始化 | `autodiscover_tasks()` |
| `config/dev.py` | Django 配置 | `BROKER_URL = "redis://localhost:6379/0"` |
| `.env` | 环境变量 | Broker 配置 |

### 启动脚本

| 脚本 | 位置 | 说明 | 推荐 |
|------|------|------|------|
| `start-celery-worker.ps1` | `scripts/` | 新脚本，修复了输出问题 | ✅ 推荐 |
| `test-celery-worker.ps1` | `scripts/` | 旧脚本，有输出重定向问题 | ❌ 不推荐 |

---

## 📝 启动脚本完整内容

参见：`本地部署/scripts/start-celery-worker.ps1`

---

## 🔗 参考文档

- `owner/需求/7、python升级到3.11/总结/celery-worker 问题处理.md` - 完整的问题诊断和解决过程
- `.claude/CELERY_WORKER_SOLUTION.md` - 详细解决方案
- `.claude/memory/celery-worker-startup-fix.md` - 启动脚本修复记录
- `.claude/memory/bkflow-celery-worker-fix.md` - 之前的 eventlet→gevent 修复

---

## ⚠️ 注意事项

1. **必须使用新的启动脚本** `start-celery-worker.ps1`
2. **必须使用 gevent 池和 100 并发**：`-P gevent -c 100`
3. **必须监听所有队列**：10个队列缺一不可
4. **依赖 Redis**：确保 Redis 服务运行在 localhost:6379
5. **依赖 Engine 配置**：`BKFLOW_MODULE_TYPE=engine`
6. **建议在独立窗口运行**：便于实时查看日志和调试

---

## 💡 调试技巧

### 使用 debug 日志级别

```powershell
celery -A config worker -Q celery -l debug -c 1
```

### 使用简化配置测试

```powershell
# 只监听一个队列，并发为1
celery -A config worker -Q celery -l info -c 1
```

### 查看已注册的任务

```powershell
celery -A config inspect registered
```

### 查看活动的 Worker

```powershell
celery -A config inspect active
```

---

**最后更新**: 2026-10-20  
**Python 版本**: 3.11.15  
**Celery 版本**: 5.3.6  
**依赖**: Redis, gevent
