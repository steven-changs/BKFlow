# Celery Worker 启动失败问题 - 完整说明

**日期**: 2026-10-20  
**状态**: ❌ 未解决  
**优先级**: 高

---

## 📋 问题描述

Celery Worker 启动后立即退出，没有显示任何错误日志或启动信息。

### 症状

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


[NOTICE] Celery Worker exited with code:

Press any key to close this window...
```

**关键观察**：
1. ✅ `.env` 文件加载成功
2. ✅ `BKFLOW_MODULE_TYPE=engine` 设置正确
3. ✅ `CELERY_BROKER_URL=redis://localhost:6379/0` 配置正确
4. ❌ 没有显示 Celery 启动横幅（banner）
5. ❌ 没有显示任何错误信息
6. ❌ 进程立即退出

---

## 🔧 环境信息

### Python 环境
```
Python: 3.11.10
虚拟环境: D:\program\env\bkflow_env_py311
```

### 关键依赖版本
```
Django==4.2.30
Celery==5.3.6
billiard==4.2.1
kombu==5.3.7
gevent==3.0.0 (或类似版本)
redis==4.6.0
bamboo-pipeline==4.0.6
bamboo-engine==3.0.7
blueapps==4.17.3
```

### 环境变量
```powershell
$env:DJANGO_SETTINGS_MODULE = "config.dev"
$env:BKFLOW_MODULE_TYPE = "engine"
$env:CELERY_BROKER_URL = "redis://localhost:6379/0"
$env:CELERY_RESULT_BACKEND = "redis://localhost:6379/1"
```

### 启动命令
```powershell
celery.exe -A config worker -Q celery,default,er_execute_default,er_schedule_default,pipeline,pipeline_additional_task,pipeline_priority,service_schedule,task_common_default,node_auto_retry_default -l info -P gevent -c 100
```

---

## 🔍 已尝试的诊断步骤

### 1. 验证 Celery 命令可用
```bash
celery --version
# 输出: 5.3.6 (emerald-rush)
```
✅ 命令可用

### 2. 验证 Celery app 配置
```bash
python -c "from config import celery_app; print('Broker:', celery_app.conf.broker_url)"
# 输出: Broker: redis://localhost:6379/0
```
✅ Celery app 配置正确

### 3. 验证 Django 设置加载
```bash
python -c "import django; django.setup(); print('Django loaded')"
```
❌ 可能存在问题（待验证）

### 4. 测试简化的 Celery Worker
```bash
celery -A config worker --help
```
✅ 帮助命令正常

---

## 🚨 可能的原因

### 1. Django 初始化失败（最可能）
当 Celery Worker 启动时，会尝试加载 Django 设置。如果 Django 初始化失败，Celery 会静默退出。

**验证方法**：
```bash
export DJANGO_SETTINGS_MODULE=config.dev
export BKFLOW_MODULE_TYPE=engine
python -c "import django; django.setup(); print('Success')"
```

**相关文件**：
- `config/__init__.py` - Celery app 定义
- `config/dev.py` - Django 设置
- `module_settings.py` - 模块特定设置
- `local_settings.py` - 本地开发设置

### 2. 模块导入错误
Celery 的 `autodiscover_tasks` 可能尝试导入不存在或有错误的任务模块。

**相关代码** (`blueapps/core/celery/celery.py` 第38行)：
```python
app.autodiscover_tasks(lambda: settings.INSTALLED_APPS)
```

**验证方法**：
```python
import django
django.setup()
from django.conf import settings
print(settings.INSTALLED_APPS)
```

### 3. INSTALLED_APPS 配置问题
当 `BKFLOW_MODULE_TYPE=engine` 时，`module_settings.py` 会动态添加 `pipeline.eri` 等应用。

**关键代码** (`module_settings.py` 第146-247行)：
```python
if env.BKFLOW_MODULE_TYPE == BKFLOWModuleType.engine.value:
    INSTALLED_APPS += (
        "pipeline.eri",
        "pipeline.engine",
        "bkflow.task",
        # ... 更多应用
    )
```

**潜在问题**：
- 应用未注册导致模型加载失败
- 循环导入问题
- 缺少必需的数据库表

### 4. gevent 兼容性问题
使用 `-P gevent -c 100` 可能存在兼容性问题。

**验证方法**：尝试使用默认的 prefork 池
```bash
celery -A config worker -Q celery -l info -c 4
```

### 5. 依赖版本冲突
```
blueapps 4.17.3 requires Django<6.0.0,>=5.1.0, but you have django 4.2.30
```

虽然这是一个警告，但可能导致运行时错误。

---

## 🔧 建议的调试步骤

### 步骤 1: 验证 Django 初始化
```bash
cd D:\program\project\BAK1\BKFlow
$env:DJANGO_SETTINGS_MODULE = "config.dev"
$env:BKFLOW_MODULE_TYPE = "engine"

python -c "import django; django.setup(); from django.conf import settings; print('INSTALLED_APPS count:', len(settings.INSTALLED_APPS))"
```

**预期输出**：应该显示 INSTALLED_APPS 数量（约 30-40 个）  
**如果失败**：会显示具体的错误信息

### 步骤 2: 验证 Celery app 初始化
```bash
python -c "import os; os.environ['DJANGO_SETTINGS_MODULE']='config.dev'; os.environ['BKFLOW_MODULE_TYPE']='engine'; from config import celery_app; print('Celery app:', celery_app); print('Broker:', celery_app.conf.broker_url)"
```

**预期输出**：
```
Celery app: <Celery proj at ...>
Broker: redis://localhost:6379/0
```

### 步骤 3: 测试简化的 Worker
```bash
# 使用最简配置启动
celery -A config worker -Q celery -l debug -c 1
```

**使用 debug 级别** 可以看到更详细的日志。

### 步骤 4: 检查 Redis 连接
```bash
# 测试 Redis 是否可访问
python -c "import redis; r = redis.Redis(host='localhost', port=6379, db=0); print(r.ping())"
```

**预期输出**：`True`

### 步骤 5: 检查任务自动发现
```bash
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

**预期输出**：应该列出项目中的所有任务

### 步骤 6: 使用 Python 直接启动
创建测试脚本 `test_celery_worker.py`：
```python
import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.dev')
os.environ.setdefault('BKFLOW_MODULE_TYPE', 'engine')
os.environ.setdefault('CELERY_BROKER_URL', 'redis://localhost:6379/0')

from config import celery_app

if __name__ == '__main__':
    celery_app.worker_main([
        'worker',
        '--loglevel=info',
        '--pool=gevent',
        '--concurrency=2',
        '--queues=celery'
    ])
```

运行：
```bash
python test_celery_worker.py
```

---

## 📁 关键文件位置

```
D:\program\project\BAK1\BKFlow\
├── config/
│   ├── __init__.py              # Celery app 在这里导入
│   ├── dev.py                   # Django 开发配置
│   └── celery.py                # 实际的 celery.py (如果存在)
├── module_settings.py           # 模块特定设置（engine/interface）
├── local_settings.py            # 本地开发设置
├── env.py                       # 环境变量加载
├── .env                         # 环境变量文件
└── scripts/
    └── test-celery-worker.ps1   # 启动脚本

虚拟环境：
D:\program\env\bkflow_env_py311\
└── Lib\site-packages\
    ├── celery/                  # Celery 5.3.6
    ├── django/                  # Django 4.2.30
    ├── blueapps/
    │   └── core\celery\celery.py  # blueapps 的 Celery 初始化
    └── pipeline/
        └── eri\                 # Pipeline ERI 应用
```

---

## 🔗 相关文档

1. **Celery Worker 配置解决方案**: `.claude/CELERY_WORKER_SOLUTION.md`
2. **会话交接文档**: `.claude/SESSION_HANDOVER.md`
3. **Python 3.11 升级文档**: `docs/guide/python311_upgrade.md`
4. **启动脚本**: `scripts/test-celery-worker.ps1`

---

## 💡 临时解决方案

如果无法立即解决，可以考虑：

1. **使用 Celery Beat 代替**（如果只需要定时任务）
2. **使用其他池类型**：尝试 `solo`、`threads` 或 `prefork`
3. **降低并发数**：从 `-c 100` 降到 `-c 4`
4. **分析日志文件**（如果有）

---

## 📝 下一步行动

1. 执行上述调试步骤 1-6
2. 收集错误信息
3. 检查 `pipeline.eri.models` 的兼容性问题
4. 考虑 Django 5.x 升级（如果 blueapps 4.17.4 支持）

---

## 🔄 更新记录

- **2026-10-20 17:30**: 创建文档，记录当前状态和诊断步骤
