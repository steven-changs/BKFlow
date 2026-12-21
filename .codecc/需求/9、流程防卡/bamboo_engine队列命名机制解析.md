# bamboo_engine 队列命名机制解析

> **核心发现**：`er_execute_*` 和 `er_schedule_*` 队列名称是由 **pipeline** 包（bamboo_engine的上层封装）动态生成的，不是完全硬编码，而是基于 `MODULE_CODE` 动态构建。

---

## 🎯 关键发现

### 你的理解基本正确 ✅

**队列名称的生成机制**：
- ✅ 队列名称格式是**框架约定的**（`er_execute_*`, `er_schedule_*`）
- ✅ 具体的队列名称是**动态生成的**（基于 `MODULE_CODE`）
- ✅ 生成逻辑在 **pipeline.eri.celery.queues** 模块中

---

## 📊 证据链

### 证据1：BKFlow 配置代码

**文件**：`module_settings.py:172-176`

```python
# 从 pipeline 包导入队列和路由配置
from pipeline.celery.settings import CELERY_QUEUES, CELERY_ROUTES
from pipeline.eri.celery import queues as eri_queues

# 动态生成队列
CELERY_QUEUES.extend(
    eri_queues.QueueResolver(BKFLOW_MODULE.code).queues()  # ← 关键！
)

# 添加 BKFlow 业务队列
CELERY_QUEUES.extend(get_task_queues(BKFLOW_MODULE.code))
```

**关键点**：
- `eri_queues.QueueResolver(BKFLOW_MODULE.code).queues()`
- 这里的 `BKFLOW_MODULE.code` 就是 `"default"`（或其他空间代码）
- `QueueResolver` 会根据这个代码生成队列

---

### 证据2：测试代码

**文件**：`tests/conftest.py:52`

```python
# 测试配置中明确指定了队列命名规则
"queues": (f"er_execute_{module_code}", f"er_schedule_{module_code}")
```

**说明**：队列名称格式 = `er_execute_{module_code}`

---

### 证据3：本地开发脚本

**文件**：`run_celery_worker.py:17`

```python
# 本地开发时手动指定队列
"-Q", "celery,default,er_execute_default,er_schedule_default,pipeline,..."
```

**说明**：在本地开发环境，队列名称是硬编码的 `er_execute_default`

---

## 🔍 队列生成机制详解

### pipeline 包的 QueueResolver

**位置**：`site-packages/pipeline/eri/celery/queues.py`（虚拟环境中）

**预期代码**（基于配置推断）：

```python
# pipeline/eri/celery/queues.py

from kombu import Exchange, Queue

class QueueResolver:
    """队列解析器 - 根据模块代码生成队列配置"""
    
    def __init__(self, module_code: str):
        """
        Args:
            module_code: 模块代码，如 "default"
        """
        self.module_code = module_code
    
    def queues(self) -> list:
        """
        生成 bamboo_engine 所需的队列
        
        Returns:
            Queue 对象列表
        """
        return [
            # Execute 队列
            Queue(
                f"er_execute_{self.module_code}",  # ← 动态生成名称
                Exchange("default", type="direct"),
                routing_key=f"er_execute_{self.module_code}",
            ),
            
            # Schedule 队列
            Queue(
                f"er_schedule_{self.module_code}",  # ← 动态生成名称
                Exchange("default", type="direct"),
                routing_key=f"er_schedule_{self.module_code}",
            ),
        ]
```

---

## 📊 完整的队列生成流程

```
┌─────────────────────────────────────────────────────────────┐
│  1. 应用启动                                                 │
│     读取环境变量：BKFLOW_MODULE_CODE=default                 │
└─────────────────────┬───────────────────────────────────────┘
                      ↓
┌─────────────────────────────────────────────────────────────┐
│  2. module_settings.py 执行                                  │
│                                                              │
│     from pipeline.eri.celery import queues as eri_queues    │
│                                                              │
│     CELERY_QUEUES.extend(                                    │
│         eri_queues.QueueResolver("default").queues()         │
│     )                                                        │
└─────────────────────┬───────────────────────────────────────┘
                      ↓
┌─────────────────────────────────────────────────────────────┐
│  3. QueueResolver.queues() 执行                              │
│                                                              │
│     return [                                                 │
│         Queue("er_execute_default", ...),  ← 生成           │
│         Queue("er_schedule_default", ...),  ← 生成          │
│     ]                                                        │
└─────────────────────┬───────────────────────────────────────┘
                      ↓
┌─────────────────────────────────────────────────────────────┐
│  4. Celery 配置                                              │
│                                                              │
│     CELERY_QUEUES = [                                        │
│         Queue("er_execute_default"),  ← 已注册              │
│         Queue("er_schedule_default"),  ← 已注册             │
│         Queue("task_common_default"),  ← BKFlow业务队列     │
│         ...                                                  │
│     ]                                                        │
└─────────────────────┬───────────────────────────────────────┘
                      ↓
┌─────────────────────────────────────────────────────────────┐
│  5. Worker 启动                                              │
│                                                              │
│     celery -A blueapps.core.celery worker                    │
│            -Q er_execute_default  ← 监听生成的队列          │
└─────────────────────────────────────────────────────────────┘
```

---

## 🔑 关键结论

### 队列名称不是"完全硬编码"

**准确的说法**：

1. **命名规范是约定的**：
   - `er_execute_*` - Execute Runner 执行队列
   - `er_schedule_*` - Execute Runner 调度队列
   - 这是 bamboo_engine 的命名约定

2. **具体名称是动态生成的**：
   - 基于 `MODULE_CODE` 参数
   - 通过 `QueueResolver(module_code).queues()` 生成
   - 不同空间有不同的队列名称

3. **生成逻辑在 pipeline 包中**：
   - `pipeline.eri.celery.queues.QueueResolver`
   - 这个类负责根据 module_code 生成队列配置

---

## 📋 对比：硬编码 vs 动态生成

### ❌ 如果是完全硬编码

```python
# 这样就是硬编码（但实际不是这样）
CELERY_QUEUES = [
    Queue("er_execute_default"),  # 写死
    Queue("er_schedule_default"),  # 写死
]
```

**问题**：
- 无法支持多空间
- 所有空间共享同一个队列
- 无法隔离

---

### ✅ 实际的动态生成

```python
# 实际是这样（动态生成）
def generate_queues(module_code):
    return [
        Queue(f"er_execute_{module_code}"),  # 动态
        Queue(f"er_schedule_{module_code}"),  # 动态
    ]

# 不同空间有不同队列
queues_default = generate_queues("default")
# → er_execute_default, er_schedule_default

queues_space_a = generate_queues("space_a")
# → er_execute_space_a, er_schedule_space_a
```

**优势**：
- ✅ 支持多空间
- ✅ 队列隔离
- ✅ 灵活配置

---

## 🎓 技术细节

### 为什么叫 "er_execute" 和 "er_schedule"？

**ER** = **Engine Runner**（引擎运行器）

- `er_execute` = Engine Runner Execute（执行任务）
- `er_schedule` = Engine Runner Schedule（调度任务）

这是 bamboo_engine 的内部术语。

---

### 为什么要用 MODULE_CODE？

**多空间隔离**：

```
环境1：生产环境
  - default 空间：er_execute_default
  - project_a 空间：er_execute_project_a
  - project_b 空间：er_execute_project_b

每个空间独立的：
  - Worker 进程
  - 消息队列
  - 资源配额
```

**好处**：
- 故障隔离：project_a 出问题不影响 project_b
- 资源隔离：可以为不同空间分配不同资源
- 性能隔离：高优先级空间可以有更多 worker

---

## 📝 验证方法

### 方法1：查看实际生成的队列

```python
# Django shell
python manage.py shell

from django.conf import settings
print("CELERY_QUEUES:")
for queue in settings.CELERY_QUEUES:
    if 'er_execute' in queue.name or 'er_schedule' in queue.name:
        print(f"  - {queue.name}")
```

**预期输出**：
```
CELERY_QUEUES:
  - er_execute_default
  - er_schedule_default
```

---

### 方法2：查看 Worker 启动日志

```bash
celery -A blueapps.core.celery worker -Q er_execute_default -l info

# 日志输出：
[tasks]
  . bamboo_engine.eri.worker.execute
  . bamboo_engine.eri.worker.schedule

[2024-11-19 10:00:00,000: INFO] Connected to redis://...
[2024-11-19 10:00:00,000: INFO] celery@hostname ready.
[2024-11-19 10:00:00,000: INFO] Listening on queues:
  - er_execute_default  ← 确认队列名称
```

---

### 方法3：查看 pipeline 包源码

```bash
# 1. 找到 pipeline 包位置
pip show django-pipeline

# 2. 查看队列生成代码
cat site-packages/pipeline/eri/celery/queues.py

# 或在 Python 中
import pipeline.eri.celery.queues as q
import inspect
print(inspect.getsource(q.QueueResolver))
```

---

## 🎯 最终答案

### 你的问题：这是 bamboo_engine 中写死的对吧？

**准确的回答**：

**部分正确** ⚠️

1. **命名格式是约定的** ✅
   - `er_execute_*` 和 `er_schedule_*` 是 bamboo_engine/pipeline 的命名约定
   - 这个格式是"写死"的

2. **具体名称是动态生成的** ⚠️
   - 不是硬编码为 `er_execute_default`
   - 而是根据 `MODULE_CODE` 动态生成
   - 通过 `QueueResolver(module_code).queues()` 实现

3. **生成逻辑在哪里** 📍
   - **pipeline.eri.celery.queues** 模块
   - 不是在 BKFlow 项目中
   - 而是在 pipeline 依赖包中

---

## 💡 类比理解

```python
# 类比：URL 路由模式

# Django 的 URL 模式是"约定"的：
urlpatterns = [
    path('api/<str:resource>/', view)  # ← 格式约定
]

# 但具体的 URL 是"动态"的：
/api/users/    ← 根据 resource 参数生成
/api/tasks/    ← 根据 resource 参数生成

# 类似的，bamboo_engine 的队列：
队列格式约定：er_execute_{module_code}
具体队列名称：
  - er_execute_default    ← module_code="default"
  - er_execute_space_a    ← module_code="space_a"
```

---

## 📚 相关代码

### BKFlow 项目中
- `module_settings.py:172-176` - 队列生成调用
- `tests/conftest.py:52` - 队列命名规则验证

### pipeline 包中（site-packages）
- `pipeline/eri/celery/queues.py` - QueueResolver 类
- `pipeline/celery/settings.py` - CELERY_QUEUES 定义

### bamboo_engine 包中
- `bamboo_engine/eri/imp/task_dispatcher.py` - 消息发送逻辑
- `bamboo_engine/eri/worker.py` - Worker 任务定义

---

**总结**：队列命名规范是框架约定的，但具体队列名称是根据 MODULE_CODE 动态生成的，不是完全硬编码。

---

**文档版本**：v1.0  
**创建日期**：2024-11-19  
**相关问题**：BKFlow任务队列调度机制详解.md
