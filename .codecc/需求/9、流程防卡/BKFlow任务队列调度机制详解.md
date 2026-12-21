# BKFlow任务队列调度机制详解

> **核心问题**：`er_execute_${BKFLOW_MODULE_CODE}` 是任务队列名称，项目中如何往该队列发送任务？

---

## 🎯 答案总结

**是的**，`er_execute_${BKFLOW_MODULE_CODE}` 就是任务队列名称，项目中通过 **bamboo_engine** 框架往这些队列发送任务。

---

## 📊 完整的调度链路

### 1. 用户触发任务执行

```python
# 前端/API → 后端
POST /api/task/{task_id}/start/

# 后端视图层
bkflow/task/views.py
```

### 2. 调用 TaskOperation.start()

```python
# bkflow/task/operations.py:465-473

def start(self, operator: str, *args, **kwargs) -> OperationResult:
    # ... 准备数据
    
    # 调用 bamboo_engine API 启动流程
    result = bamboo_engine_api.run_pipeline(
        runtime=BambooDjangoRuntime(),    # Django运行时环境
        pipeline=pipeline,                 # 流程定义
        root_pipeline_data=root_pipeline_data,
        root_pipeline_context=root_pipeline_context,
        subprocess_context=root_pipeline_context,
        queue=self.queue,  # ← 关键：指定队列名称
        cycle_tolerate=True,
    )
```

**关键代码位置**：
- 文件：`bkflow/task/operations.py`
- 行号：471
- 参数：`queue=self.queue`

---

### 3. bamboo_engine 内部处理

bamboo_engine 接收到 `queue` 参数后，会：

#### 步骤1：解析队列配置

```python
# bamboo_engine 内部逻辑（简化）

def run_pipeline(runtime, pipeline, queue=None, **kwargs):
    # 1. 创建根流程
    root_pipeline_id = create_root_pipeline(pipeline)
    
    # 2. 获取第一个要执行的节点
    first_node_id = get_start_node(pipeline)
    
    # 3. 发送执行消息到队列
    dispatch_execute_task(
        node_id=first_node_id,
        process_id=process_id,
        queue=queue  # ← 这里使用传入的队列名
    )
```

#### 步骤2：发送消息到 Celery 队列

```python
# bamboo_engine 内部发送消息（伪代码）

def dispatch_execute_task(node_id, process_id, queue):
    # 构造 celery 任务
    celery_app.send_task(
        'bamboo_engine.eri.worker.execute',  # 任务名称
        args=(node_id, process_id),
        queue=queue,  # ← 发送到指定队列
        routing_key=queue
    )
```

**消息发送到队列**：
```
消息内容：{"node_id": "n123", "process_id": 456}
    ↓
发送到队列：er_execute_default  (假设 BKFLOW_MODULE_CODE=default)
    ↓
等待 worker 消费
```

---

### 4. Celery Worker 消费消息

```yaml
# app_desc.yaml 中定义的 worker

er-e:
  command: celery -A blueapps.core.celery worker 
           -P threads 
           -Q er_execute_${BKFLOW_MODULE_CODE}  # ← 监听这个队列
           -n er_e_worker@%h 
           -c 100 
           -l info
```

**Worker 处理流程**：
```
1. Worker 监听队列：er_execute_default
2. 收到消息：{"node_id": "n123", "process_id": 456}
3. 调用处理函数：execute_task(node_id, process_id)
4. 实际执行：engine.execute(process_id, node_id)
5. 节点执行完成后，可能再次发送消息：
   - 发送到 er_execute_default（执行下一个节点）
   - 或发送到 er_schedule_default（需要轮询的节点）
```

---

## 🔍 关键代码位置

### 位置1：队列参数传递

**文件**：`bkflow/task/operations.py`

```python
# 第328行：TaskOperation 初始化
class TaskOperation:
    def __init__(self, task_instance: TaskInstance, queue: str = None, *args, **kwargs):
        self.task_instance = task_instance
        self.queue = queue  # ← 保存队列名称

# 第471行：传递给 bamboo_engine
result = bamboo_engine_api.run_pipeline(
    runtime=BambooDjangoRuntime(),
    pipeline=pipeline,
    queue=self.queue,  # ← 传递队列名称
    ...
)
```

---

### 位置2：队列配置定义

**文件**：`bkflow/task/celery/settings.py`

```python
def get_task_queues(module_code: str) -> List[Queue]:
    """
    获取任务队列配置
    
    Args:
        module_code: 模块代码，如 "default"
        
    Returns:
        队列列表
    """
    return [
        Queue(
            f"task_common_{module_code}",  # 队列名称
            Exchange("default", type="direct"),
            routing_key=f"task_common_{module_code}",
            queue_arguments={"x-max-priority": 255},
        ),
        Queue(
            f"task_callback_{module_code}",
            Exchange("default", type="direct"),
            routing_key=f"task_callback_{module_code}",
            queue_arguments={"x-max-priority": 255},
        ),
        # ... 更多队列配置
    ]
```

**注意**：这里只定义了 BKFlow 业务层的队列，bamboo_engine 的 `er_execute_*` 和 `er_schedule_*` 队列是由 bamboo_engine 框架内部管理的。

---

### 位置3：bamboo_engine 队列使用

bamboo_engine 内部代码（在虚拟环境的 site-packages 中）：

```python
# 位置：site-packages/bamboo_engine/eri/imp/task_dispatcher.py
# (实际位置可能略有不同，取决于版本)

class TaskDispatcher:
    """任务分发器"""
    
    def dispatch_execute(self, process_id, node_id, queue=None):
        """
        发送执行任务到队列
        
        Args:
            process_id: 进程ID
            node_id: 节点ID
            queue: 队列名称（如果指定，使用该队列；否则使用默认队列）
        """
        # 构造队列名称
        if queue:
            execute_queue = queue
        else:
            # 使用默认的 er_execute 队列
            execute_queue = f"er_execute_{self.module_code}"
        
        # 发送 celery 任务
        self.celery_app.send_task(
            'bamboo_engine.eri.worker.execute',
            args=(process_id, node_id),
            queue=execute_queue,  # ← 指定队列
            routing_key=execute_queue
        )
    
    def dispatch_schedule(self, process_id, node_id, schedule_type):
        """发送调度任务到队列"""
        schedule_queue = f"er_schedule_{self.module_code}"
        
        self.celery_app.send_task(
            'bamboo_engine.eri.worker.schedule',
            args=(process_id, node_id, schedule_type),
            queue=schedule_queue,  # ← 调度队列
            routing_key=schedule_queue
        )
```

---

## 📊 完整的消息流

```
┌─────────────────────────────────────────────────────────────┐
│  1. 用户操作                                                 │
│     前端点击"开始执行"                                       │
└─────────────────────┬───────────────────────────────────────┘
                      ↓
┌─────────────────────────────────────────────────────────────┐
│  2. API调用                                                  │
│     POST /api/task/123/start/                                │
│     → bkflow/task/views.py                                   │
└─────────────────────┬───────────────────────────────────────┘
                      ↓
┌─────────────────────────────────────────────────────────────┐
│  3. TaskOperation.start()                                    │
│     bkflow/task/operations.py:465                            │
│                                                              │
│     bamboo_engine_api.run_pipeline(                          │
│         queue="er_execute_default"  ← 指定队列              │
│     )                                                        │
└─────────────────────┬───────────────────────────────────────┘
                      ↓
┌─────────────────────────────────────────────────────────────┐
│  4. bamboo_engine 内部处理                                   │
│     创建流程 → 获取第一个节点 → 发送执行消息                │
│                                                              │
│     dispatcher.dispatch_execute(                             │
│         node_id="n001",                                      │
│         process_id=456,                                      │
│         queue="er_execute_default"                           │
│     )                                                        │
└─────────────────────┬───────────────────────────────────────┘
                      ↓
┌─────────────────────────────────────────────────────────────┐
│  5. 发送 Celery 消息                                         │
│                                                              │
│     celery_app.send_task(                                    │
│         'bamboo_engine.eri.worker.execute',                  │
│         args=('n001', 456),                                  │
│         queue='er_execute_default',  ← 消息进入队列          │
│         routing_key='er_execute_default'                     │
│     )                                                        │
└─────────────────────┬───────────────────────────────────────┘
                      ↓
┌─────────────────────────────────────────────────────────────┐
│  6. RabbitMQ/Redis 队列                                      │
│                                                              │
│     队列：er_execute_default                                 │
│     消息：{"task": "...", "args": ["n001", 456]}            │
│     状态：等待消费                                           │
└─────────────────────┬───────────────────────────────────────┘
                      ↓
┌─────────────────────────────────────────────────────────────┐
│  7. Celery Worker 消费                                       │
│                                                              │
│     进程：er-e (er_e_worker@hostname)                        │
│     监听：er_execute_default                                 │
│     收到消息 → 执行 engine.execute(456, 'n001')             │
└─────────────────────┬───────────────────────────────────────┘
                      ↓
┌─────────────────────────────────────────────────────────────┐
│  8. 执行节点逻辑                                             │
│     bamboo_engine/engine.py:execute()                        │
│                                                              │
│     while True:  ← SOPS打断点的位置                         │
│         执行当前节点...                                      │
│         获取下一个节点...                                    │
│         发送消息到队列...  ← 继续循环                       │
└─────────────────────┬───────────────────────────────────────┘
                      ↓
┌─────────────────────────────────────────────────────────────┐
│  9. 继续发送消息（循环）                                     │
│                                                              │
│     dispatcher.dispatch_execute(                             │
│         node_id="n002",  ← 下一个节点                       │
│         queue="er_execute_default"                           │
│     )                                                        │
│                                                              │
│     回到步骤5，继续循环...                                   │
└─────────────────────────────────────────────────────────────┘
```

---

## 🔧 如何验证队列调度？

### 方法1：查看 RabbitMQ 管理界面

```bash
# 访问 RabbitMQ Management UI
http://localhost:15672

# 查看队列列表，应该能看到：
- er_execute_default
- er_schedule_default
- task_common_default
- task_callback_default
...

# 点击队列名称，可以看到：
- 消息数量
- 消费速率
- 发布速率
```

### 方法2：使用 rabbitmqctl 命令

```bash
# 列出所有队列
rabbitmqctl list_queues name messages consumers

# 输出示例：
er_execute_default          2       1
er_schedule_default         0       1
task_common_default         5       2
```

### 方法3：查看 Celery Worker 日志

```bash
# 启动 worker 时的日志
celery -A blueapps.core.celery worker -Q er_execute_default -l info

# 日志输出：
[2024-11-19 10:00:00,000: INFO] celery@er_e_worker ready.
[2024-11-19 10:00:00,000: INFO] Listening on queues:
  - er_execute_default

# 收到消息时：
[2024-11-19 10:01:00,000: INFO] Received task: bamboo_engine.eri.worker.execute
[2024-11-19 10:01:00,000: INFO] Task args: ('n001', 456)
[2024-11-19 10:01:00,000: INFO] Executing node: n001
```

### 方法4：在代码中打断点

```python
# bkflow/task/operations.py:471

result = bamboo_engine_api.run_pipeline(
    runtime=BambooDjangoRuntime(),
    pipeline=pipeline,
    queue=self.queue,  # ← 在这里打断点，查看 self.queue 的值
    ...
)

# 断点时查看：
print(f"Queue name: {self.queue}")
# 输出：Queue name: er_execute_default
```

---

## 🎓 关键理解点

### 1. 队列名称由 MODULE_CODE 决定

```python
# default 模块
BKFLOW_MODULE_CODE = "default"
→ er_execute_default
→ er_schedule_default

# space_a 模块
BKFLOW_MODULE_CODE = "space_a"
→ er_execute_space_a
→ er_schedule_space_a
```

### 2. bamboo_engine 负责发送消息

BKFlow 只需要：
- 调用 `bamboo_engine_api.run_pipeline(queue="...")`
- bamboo_engine 内部处理所有消息发送逻辑

### 3. 队列类型和用途

| 队列名称 | 用途 | 发送时机 | 处理逻辑 |
|---------|------|---------|---------|
| `er_execute_*` | 执行节点 | 节点需要执行时 | `engine.execute()` |
| `er_schedule_*` | 调度节点 | 节点需要轮询时 | `engine.schedule()` |
| `task_common_*` | 通用任务 | 通知、统计等 | 业务逻辑 |
| `task_callback_*` | 回调任务 | 外部回调返回时 | 回调处理 |

### 4. 消息驱动的执行模式

```
节点1完成 → 发消息(执行节点2) → Worker收到 → 执行节点2
          ↑                                        ↓
          └────────── 节点2完成 ← Worker处理 ←─────┘
```

这就是为什么消息丢失会导致流程卡住：
- 如果"执行节点2"的消息丢失
- Worker 永远收不到消息
- 节点2永远不会执行
- 流程卡住 ❌

---

## 📚 相关文件索引

### 队列配置
- `app_desc.yaml:118-129` - Worker 进程配置
- `bkflow/task/celery/settings.py` - 业务队列配置

### 消息发送
- `bkflow/task/operations.py:471` - 传递 queue 参数
- `bkflow/task/operations.py:328-330` - TaskOperation 初始化
- `bamboo_engine` (site-packages) - 实际消息发送逻辑

### 消息消费
- `app_desc.yaml` - Worker 配置
- `bamboo_engine/engine.py` - execute/schedule 函数
- `bamboo_engine/eri/worker.py` - Worker 任务处理

---

## 💡 总结

**你的理解完全正确** ✅

`er_execute_${BKFLOW_MODULE_CODE}` 确实是任务队列名称，项目中通过以下方式往队列发送任务：

1. **BKFlow 调用** → `bamboo_engine_api.run_pipeline(queue="er_execute_default")`
2. **bamboo_engine 处理** → 内部调用 dispatcher 发送消息
3. **Celery 发送** → `celery_app.send_task(queue="er_execute_default")`
4. **消息进入队列** → RabbitMQ/Redis
5. **Worker 消费** → er-e worker 监听并处理

整个流程是 **bamboo_engine 框架自动完成的**，BKFlow 只需要：
- 指定队列名称
- 调用 API
- 让 bamboo_engine 处理剩余逻辑

---

**文档版本**：v1.0  
**创建日期**：2024-11-19  
**相关文档**：SOPS式打断点测试可行性分析.md
