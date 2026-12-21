# BKFlow 流程执行机制详解 - v001

**版本**: 001  
**创建时间**: 2026-10-15  
**目的**: 深入理解 BKFlow 流程执行的完整链路，掌握各组件职责和消息传递机制

---

## 📐 整体架构

```
┌─────────────────────────────────────────────────────────────┐
│                        用户层                                │
│  前端 (Vue, 9007)                                            │
└────────────────────────┬────────────────────────────────────┘
                         │ HTTP 请求
┌────────────────────────▼────────────────────────────────────┐
│                     Interface 层 (8000)                      │
│  - 用户认证                                                  │
│  - API 网关                                                  │
│  - 任务管理 (CRUD)                                           │
│  - 转发请求到 Engine                                         │
└────────────────────────┬────────────────────────────────────┘
                         │ 内部 HTTP 调用
┌────────────────────────▼────────────────────────────────────┐
│                      Engine 层 (8001)                        │
│  - 流程编排 (bamboo-engine)                                  │
│  - 状态管理 (写 MySQL)                                       │
│  - 消息调度 (发到 Redis)                                     │
│  - 不执行具体节点逻辑                                        │
└────────────────────────┬────────────────────────────────────┘
                         │ 发送 Celery 消息
┌────────────────────────▼────────────────────────────────────┐
│                    Redis (6379)                              │
│  - 消息队列 (Celery Broker)                                  │
│  - 缓存                                                      │
│  ┌──────────────────────────────────────────────┐           │
│  │ 执行队列: er_execute_default                 │           │
│  │ 调度队列: er_schedule_default                │           │
│  │ 主队列: pipeline                             │           │
│  │ 其他队列: service_schedule, node_auto_retry  │           │
│  └──────────────────────────────────────────────┘           │
└──────────────┬─────────────────────────┬────────────────────┘
               │                         │
               │ Celery 消费             │ 定时触发
               ▼                         ▼
┌──────────────────────────┐   ┌─────────────────────────┐
│   Celery Worker          │   │   Celery Beat           │
│   - 真正执行节点插件     │   │   - 定时调度器           │
│   - 调用外部接口         │   │   - 不执行任务           │
│   - 回调 Engine          │   │   - 只发消息到队列       │
│   - gevent -c 100        │   │   - 触发轮询/检测       │
└──────────────────────────┘   └─────────────────────────┘
               │
               │ 更新状态/发送下一个消息
               ▼
┌─────────────────────────────────────────────────────────────┐
│                      MySQL (3306)                            │
│  - 流程实例状态                                              │
│  - 节点执行记录                                              │
│  - 调度记录                                                  │
│  - 诊断案例 (三期)                                           │
└─────────────────────────────────────────────────────────────┘
```

---

## 🎯 各组件职责详解

### 1. Interface (Django 服务, 端口 8000)

#### 职责定位
**用户接口层** - 面向前端的 API 网关

#### 核心功能
```python
✅ 任务管理
   - 创建任务 (POST /task/create/)
   - 查询任务列表 (GET /task/list/)
   - 查询任务状态 (GET /task/get_task_states/)
   - 操作任务 (POST /task/operate_task/{task_id}/{action}/)

✅ 模板管理
   - CRUD 操作

✅ 认证授权
   - 用户登录
   - 权限校验

✅ 转发请求到 Engine
   - 启动任务 → Engine.start_pipeline()
   - 查询状态 → Engine.get_state()
```

#### 不做什么
```python
❌ 不管理流程执行逻辑
❌ 不直接调用 bamboo-engine
❌ 不发送 Celery 消息
```

---

### 2. Engine (Django 服务, 端口 8001)

#### 职责定位
**流程引擎层** - 流程编排和状态管理的核心

#### 核心功能

##### (1) 流程启动
```python
# Interface 调用
POST /engine/start_pipeline/

# Engine 处理流程:
def start_pipeline(pipeline_tree, **kwargs):
    # 1. 调用 bamboo-engine API
    from bamboo_engine import api as bamboo_engine_api
    result = bamboo_engine_api.run_pipeline(
        runtime=runtime,
        pipeline=pipeline_tree
    )
    
    # 2. bamboo-engine 内部:
    #    - 创建流程实例 (写入 MySQL)
    #    - 创建第一个节点的执行进程
    #    - 构造执行消息
    #    - 发送到 Redis: er_execute_default
    
    return result
```

##### (2) 状态管理
```python
# 流程状态存储在 MySQL:
pipeline_models.PipelineInstance
  - instance_id: 流程实例ID
  - state: RUNNING / FINISHED / FAILED
  - start_time, finish_time

pipeline_models.NodeState
  - node_id: 节点ID
  - state: READY / RUNNING / FINISHED / FAILED
  - started_time, finished_time
```

##### (3) 消息调度
```python
# Engine 通过 bamboo-engine 发送消息:

# 场景1: 节点完成后，执行下一个节点 (S1)
celery.send_task(
    name='pipeline.engine.tasks.execute',
    args=(process_id, node_id),
    queue='er_execute_default'
)

# 场景2: 回调落库后，触发调度 (S4)
celery.send_task(
    name='pipeline.engine.tasks.schedule',
    args=(process_id, schedule_id),
    queue='er_schedule_default'
)

# 场景3: 并行网关启动分支 (S6)
for child_id in children:
    celery.send_task(
        name='pipeline.engine.tasks.execute',
        args=(child_process_id, start_node_id),
        queue='er_execute_default'
    )
```

#### 不做什么
```python
❌ 不执行节点插件代码
❌ 不调用外部接口 (作业平台、HTTP等)
❌ 只是"指挥官"，不是"士兵"
```

---

### 3. Redis (端口 6379)

#### 职责定位
**消息队列** - Celery 的 Broker

#### 队列分类

```python
# 执行队列 - 存放节点执行消息
er_execute_default:
  - 节点执行 (S1 类型消息就在这里)
  - 并行分支启动 (S6)
  - 并行汇聚唤醒 (S5)

# 调度队列 - 存放调度相关消息
er_schedule_default:
  - 轮询调度 (S2, S3)
  - 回调处理 (S4)
  - 超时检查

# 主队列
pipeline:
  - 通用流程任务

# 其他队列
service_schedule: 服务调度
node_auto_retry_default: 节点自动重试
task_common_default: 通用任务
```

#### 消息格式 (Celery 标准格式)

```json
{
  "task": "pipeline.engine.tasks.execute",
  "id": "abc123-...",
  "args": [],
  "kwargs": {
    "process_id": 12345,
    "node_id": "node_abc123",
    "root_pipeline_id": "pipeline_xyz"
  },
  "retries": 0,
  "eta": null
}
```

#### 消息丢失的可能原因

```python
❌ Redis 服务重启 (未持久化)
❌ 内存不足，消息被驱逐
❌ 网络瞬断 (连接断开时消息在传输中)
❌ 连接池耗尽
❌ 客户端超时未重试
```

---

### 4. Celery Worker

#### 职责定位
**任务执行引擎** - 真正干活的地方

#### 启动配置
```bash
celery -A config worker \
  -Q er_execute_default,er_schedule_default,pipeline,... \
  -l info \
  -P gevent \    # 使用 gevent 协程池
  -c 100         # 100 个并发协程
```

#### 执行流程

```python
# 1. 监听队列
Worker 持续监听 Redis 队列:
  - er_execute_default
  - er_schedule_default
  - ...

# 2. 取出消息
message = redis.lpop('er_execute_default')

# 3. 解析消息
task_name = message['task']  # 'pipeline.engine.tasks.execute'
kwargs = message['kwargs']   # {process_id: 12345, node_id: 'node_abc'}

# 4. 执行任务
@celery_app.task
def execute(process_id, node_id):
    # 4.1 从数据库读取节点信息
    node = NodeState.objects.get(node_id=node_id)
    
    # 4.2 加载插件
    service_cls = load_plugin(node.plugin_code)  # DisplayService
    
    # 4.3 执行插件
    result = service_cls().execute(data, parent_data)
    
    # 4.4 回调 Engine
    if result:
        # 节点成功
        bamboo_engine_api.node_finish(process_id, node_id)
        # Engine 内部会:
        #   - 更新节点状态为 FINISHED
        #   - 发送下一个节点的执行消息 ⬅️ 这里可能丢失
    else:
        # 节点失败
        bamboo_engine_api.node_fail(process_id, node_id)

# 5. ACK 消息
# Celery 自动完成，消息从队列删除
```

#### 插件执行示例

```python
# 消息提示插件 (bk_display)
class DisplayService(BKFlowBaseService):
    plugin_name = "display"
    
    def plugin_execute(self, data, parent_data):
        # 不做任何操作，直接返回成功
        return True

# HTTP 请求插件
class HTTPRequestService(BKFlowBaseService):
    plugin_name = "http_request"
    
    def plugin_execute(self, data, parent_data):
        url = data.get_one_of_inputs('url')
        method = data.get_one_of_inputs('method')
        
        # 调用外部接口
        response = requests.request(method, url)
        
        # 写入输出
        data.outputs.status_code = response.status_code
        data.outputs.content = response.text
        
        return response.ok

# 作业平台插件
class JobExecuteService(BKFlowBaseService):
    plugin_name = "job_execute"
    
    def plugin_execute(self, data, parent_data):
        # 调用作业平台 API
        job_client.fast_execute_script(...)
        
        # 轮询作业状态
        # 这里会使用 schedule 机制
        return True
    
    def schedule(self, data, parent_data, callback_data=None):
        # 定期被调用，检查作业是否完成
        job_instance_id = data.outputs.job_instance_id
        status = job_client.get_job_status(job_instance_id)
        
        if status == 'FINISHED':
            # 作业完成
            self.finish_schedule()
            return True
        else:
            # 还在执行，继续等待
            return True
```

---

### 5. Celery Beat

#### 职责定位
**定时调度器** - 周期性任务的触发器

#### 核心功能

```python
# Beat 不执行任务，只发消息到队列

# 调度表存储在数据库
from django_celery_beat.models import PeriodicTask

# 示例1: 轮询调度 (每30秒)
PeriodicTask.objects.create(
    name='schedule_轮询任务',
    task='pipeline.engine.tasks.schedule_check',
    interval=IntervalSchedule(every=30, period='seconds')
)

# Beat 每30秒:
def tick():
    # 查询到期的调度记录
    schedules = Schedule.objects.filter(
        next_schedule_time__lte=now()
    )
    
    for schedule in schedules:
        # 发送消息到调度队列
        celery.send_task(
            name='pipeline.engine.tasks.schedule',
            args=(schedule.process_id, schedule.id),
            queue='er_schedule_default'
        )

# Worker 收到消息后执行调度逻辑
```

#### 三期检测任务 (如果开启)

```python
# 回调扫描 - 每30秒
@celery_app.task
def diagnostic_callback_scan():
    # 扫描未处理的回调
    from bamboo_engine.eri.diagnostics import run_callback_scan
    run_callback_scan()

# 丢失类型扫描 - 每1分钟
@celery_app.task
def diagnostic_signature_scan():
    # 扫描 S1-S6 类型的卡住
    from bamboo_engine.eri.diagnostics import run_signature_scan
    run_signature_scan()

# 无动静兜底扫描 - 每10分钟
@celery_app.task
def diagnostic_window_scan():
    # 扫描长时间无动静的流程
    from bamboo_engine.eri.diagnostics import run_window_scan
    run_window_scan()
```

#### Beat 与 Worker 的关系

```
Beat (调度器)                Worker (执行器)
     │                            │
     │  每30秒触发                │
     ├──────────────────────────→ │
     │  发送消息:                 │
     │  "检查轮询调度"            │
     │                            │ 收到消息
     │                            │ 执行: schedule_check()
     │                            │ 查询数据库
     │                            │ 调用插件的 schedule()
     │                            │
     │  每1分钟触发               │
     ├──────────────────────────→ │
     │  发送消息:                 │
     │  "丢失类型扫描"            │
     │                            │ 收到消息
     │                            │ 执行: signature_scan()
     │                            │ 检测卡住，登记案例
```

---

## 🔄 完整流程示例

### 场景: 执行一个3节点的流程

```
时间 | 组件 | 动作 | 数据变化
-----|------|------|----------
T0   | 前端 | 用户点击"执行" |
     |      | → POST /task/start/{task_id}/ |
-----|------|------|----------
T0   | Interface | 接收请求 |
     |           | → 调用 Engine API |
     |           | POST http://localhost:8001/engine/start/ |
-----|------|------|----------
T0   | Engine | bamboo_engine_api.run_pipeline() |
     |        | → 写入 MySQL: | pipeline_instance: RUNNING
     |        |               | process_1: READY
     |        |               | node_1: READY
     |        | → 发送到 Redis: | er_execute_default
     |        |   消息: execute(process_1, node_1) |
-----|------|------|----------
T1   | Worker | ← 从 er_execute_default 取出消息 |
     |        | → 执行 DisplayService.plugin_execute() | 
     |        | → 返回 True |
     |        | → 回调 Engine: node_finish(node_1) |
-----|------|------|----------
T1   | Engine | ← 收到 node_finish |
     |        | → 更新 MySQL: | node_1: FINISHED ✅
     |        | → 判断: 有下一个节点 (node_2) |
     |        | → 发送到 Redis: | er_execute_default
     |        |   消息: execute(process_1, node_2) | ⬅️ 这里可能丢失！
-----|------|------|----------
T2   | Worker | ← 从队列取出消息 | 如果消息丢失:
     |        | → 执行 node_2 | ❌ 队列为空
     |        | → 回调: node_finish(node_2) | ❌ node_2 永远不启动
-----|------|------|----------
T2   | Engine | ← 收到 node_finish |
     |        | → 更新 MySQL: | node_2: FINISHED ✅
     |        | → 发送消息: execute(process_1, node_3) |
-----|------|------|----------
T3   | Worker | ← 执行 node_3 |
     |        | → 回调: node_finish(node_3) |
-----|------|------|----------
T3   | Engine | ← 收到 node_finish |
     |        | → 更新 MySQL: | node_3: FINISHED ✅
     |        | → 判断: 没有下一个节点 |
     |        | → 更新 MySQL: | pipeline: FINISHED ✅
-----|------|------|----------
T4   | 前端 | 定时轮询状态 |
     |      | ← GET /task/get_task_states/ |
     |      | → 显示: "已完成" ✅ |
```

---

### 如果 T1→T2 消息丢失会怎样？

```
时间 | 组件 | 实际发生
-----|------|----------
T1   | Engine | 发送消息: execute(node_2)
     |        | ❌ 消息在 Redis 丢失
     |        |    (原因: 网络断开、Redis重启等)
-----|------|----------
T2   | Worker | 队列为空，等待新消息...
     |        | ⏰ 永远等不到 node_2 的消息
-----|------|----------
T2-T∞| 数据库 | node_1: FINISHED ✅
     |        | node_2: (数据不存在) ❌
     |        | pipeline: RUNNING ⏳
-----|------|----------
     | 前端 | 一直显示: "执行中"
     |      | 用户无法判断是正常等待还是卡住
-----|------|----------
     | 三期 | 如果开启检测:
     |  (检测) | 6-7分钟后发现 S1 类型卡住
     |        | 登记诊断案例
     |  (重放) | 如果开启自动重放:
     |        | 重新发送 execute(node_2) 消息
     |        | Worker 收到后执行 node_2
     |        | 流程恢复 ✅
```

---

## 🔍 消息传递机制详解

### Redis 作为消息队列

**问题1**: 节点间消息传递是通过 Redis 吗？

**答案**: **是的！** Redis 作为 Celery 的 Broker，所有节点间的执行消息都通过 Redis 传递。

```python
# 配置 (在 .env 中)
BROKER_URL=redis://localhost:6379/0
CELERY_BROKER_URL=redis://localhost:6379/0

# Celery 内部使用 Redis 的 List 数据结构作为队列
# 发送消息 = LPUSH queue_name message
# 接收消息 = BRPOP queue_name
```

### 消息内容

```python
# 执行消息示例 (S1 类型)
{
  "task": "pipeline.engine.tasks.execute",
  "id": "abc-123-def-456",
  "args": [],
  "kwargs": {
    "process_id": 12345,
    "node_id": "node_abc123def456",
    "root_pipeline_id": "pipeline_xyz789"
  },
  "retries": 0,
  "eta": null,
  "expires": null
}

# 调度消息示例 (S4 类型)
{
  "task": "pipeline.engine.tasks.schedule",
  "kwargs": {
    "process_id": 12345,
    "schedule_id": 67890,
    "callback_data_id": 111
  }
}
```

### 消息发送 → 消费流程

```
Engine 进程                     Redis                Worker 进程
    │                             │                       │
    │  1. 构造 Celery 消息        │                       │
    ├──────────────────────────→  │                       │
    │  LPUSH er_execute_default   │                       │
    │                             │                       │
    │                             │  2. 消息入队          │
    │                             │  队列: [msg1, msg2]   │
    │                             │                       │
    │                             │  3. Worker 拉取消息   │
    │                             │ ←──────────────────── │
    │                             │  BRPOP (阻塞等待)     │
    │                             │                       │
    │                             │  4. 返回 msg1         │
    │                             │ ───────────────────→  │
    │                             │                       │
    │                             │                       │  5. 执行任务
    │                             │                       │  - 执行插件
    │                             │                       │  - 回调 Engine
    │  6. 更新状态                │                       │
    │ ←────────────────────────────────────────────────── │
    │                             │                       │
    │  7. 发送下一个消息          │                       │
    ├──────────────────────────→  │                       │
    │  LPUSH ...                  │                       │
```

---

## 🎭 Worker 和 Beat 的配合

### 问题2: 为什么需要 Worker + Beat？

**答案**: 它们分工不同，缺一不可。

### 只有 Worker，没有 Beat 会怎样？

```python
✅ 能工作的场景:
  - 消息提示节点 (直接执行完成)
  - HTTP 请求节点 (一次性执行)
  - 普通串行流程 (节点间靠消息传递)

❌ 不能工作的场景:
  - 定时节点 (需要 Beat 定时发送轮询消息)
  - 轮询类插件 (作业平台查询，需要 Beat 触发 schedule)
  - 超时检查 (需要 Beat 定时检查)
  - 三期检测 (需要 Beat 定时触发扫描任务)

结论: 轮询节点会卡住 (S2, S3 类型)
```

### 只有 Beat，没有 Worker 会怎样？

```python
❌ 所有任务都不能执行:
  - Beat 只是定时发消息到队列
  - 没有 Worker 就没人执行
  - 消息堆积在 Redis 中

Redis 队列状态:
  er_execute_default: [msg1, msg2, msg3, ...]  # 堆积
  er_schedule_default: [msg4, msg5, ...]       # 堆积

结论: 任何任务都无法执行
```

### Worker + Beat 配合的典型场景

#### 场景1: 定时节点

```
用户创建: 等待10分钟的定时节点
    ↓
T0 | Worker | 执行节点的 execute()
    ↓
   | Worker | 写入调度记录:
   |        | {
   |        |   process_id: 12345,
   |        |   schedule_type: 'poll',
   |        |   next_schedule_time: T0 + 10分钟
   |        | }
    ↓
T0-T10 | Beat | 每30秒检查一次调度表
       |      | 发现: next_schedule_time 还没到
       |      | 不发消息
    ↓
T10 | Beat | 检查调度表
    |      | 发现: next_schedule_time <= now
    |      | → 发送消息到 er_schedule_default:
    |      |   schedule(process_id=12345, schedule_id=67890)
    ↓
T10 | Worker | ← 收到调度消息
    |        | → 调用节点的 schedule()
    |        | → 检查: 时间到了
    |        | → 调用 finish_schedule()
    |        | → 回调 Engine: 节点完成
    ↓
T10 | Engine | ← 收到节点完成回调
    |        | → 更新节点状态: FINISHED
    |        | → 发送下一个节点的执行消息
```

#### 场景2: 作业平台节点 (轮询查询)

```
T0 | Worker | 执行 JobExecuteService.execute()
   |        | → 调用作业平台 API 启动作业
   |        | → 写入调度记录: 每30秒轮询一次
    ↓
T0-T5 | Beat | 每30秒触发调度
      |      | → 发送 schedule() 消息
    ↓
T0.5 | Worker | ← 收到 schedule 消息
     |        | → 调用 JobExecuteService.schedule()
     |        | → 查询作业状态: RUNNING (还在执行)
     |        | → 返回 True (继续调度)
    ↓
T1 | Beat | 再次触发
   |      | → 发送 schedule() 消息
    ↓
T1 | Worker | → 查询作业状态: RUNNING
   |        | → 继续调度
    ↓
... (重复多次)
    ↓
T5 | Worker | → 查询作业状态: FINISHED ✅
   |        | → 调用 finish_schedule()
   |        | → 回调 Engine: 节点完成
```

#### 场景3: 三期检测 (如果开启)

```
Beat 定时任务配置:
  - diagnostic_callback_scan: 每30秒
  - diagnostic_signature_scan: 每1分钟
  - diagnostic_window_scan: 每10分钟

T0 | Beat | 定时触发: signature_scan
   |      | → 发送消息到队列
    ↓
T0 | Worker | ← 收到扫描任务消息
   |        | → 执行 run_signature_scan()
   |        | → 查询数据库:
   |        |   SELECT * FROM pipeline_process
   |        |   WHERE last_heartbeat < now() - 6分钟
   |        |   AND state = 'RUNNING'
   |        | → 逐个检查: 是否符合 S1-S6 特征
   |        | → 登记诊断案例
   |        | → 如果开启自动重放: 发送重放消息
    ↓
T0 | Engine | (如果有重放消息)
   |        | ← 收到重放消息
   |        | → 重新发送执行消息
   |        | → 流程恢复 ✅
```

---

## 📊 数据流转图

### 正常流程的数据流

```
┌─────────┐   ┌─────────┐   ┌─────────┐   ┌─────────┐
│  前端   │   │Interface│   │ Engine  │   │  MySQL  │
└────┬────┘   └────┬────┘   └────┬────┘   └────┬────┘
     │             │             │             │
     │ 1.执行任务  │             │             │
     ├────────────→│             │             │
     │             │ 2.转发请求  │             │
     │             ├────────────→│             │
     │             │             │ 3.写状态    │
     │             │             ├────────────→│
     │             │             │             │
     │             │             │ 4.发消息    │
     │             │             ├─────────────┼──→ Redis
     │             │             │             │
     │             │  5.返回OK   │             │
     │             │←────────────┤             │
     │  6.返回OK   │             │             │
     │←────────────┤             │             │
     │             │             │             │
     │             │             │             │    ┌─────────┐
     │             │             │             │    │ Worker  │
     │             │             │             │    └────┬────┘
     │             │             │             │         │
     │             │             │             │    7.取消息
     │             │             │             │    ←── Redis
     │             │             │             │         │
     │             │             │             │    8.执行插件
     │             │             │             │         │
     │             │             │  9.回调完成 │         │
     │             │             │←────────────┼─────────┤
     │             │             │ 10.更新状态 │         │
     │             │             ├────────────→│         │
     │             │             │ 11.发下一个 │         │
     │             │             ├─────────────┼──→ Redis
     │             │             │             │         │
     │             │             │             │    12.循环
     │             │             │             │         ...
```

---

## 🚨 消息丢失的6种类型 (S1-S6)

### S1: 节点完成后执行消息丢失 ⭐ 最常见

```
节点1 完成
    ↓
Engine 写入状态: node_1 FINISHED
    ↓
Engine 发送消息: execute(node_2)
    ↓
❌ 消息在 Redis 丢失
    ↓
Worker 永远收不到 → node_2 永远不启动
```

**检测时间**: 6-7 分钟（丢失类型扫描）

---

### S2: 轮询首次调度消息丢失

```
定时节点开始
    ↓
Worker 写入调度记录: next_schedule_time = now + 10分钟
    ↓
Beat 到时间后发送: schedule(process, schedule_id)
    ↓
❌ 消息丢失
    ↓
Worker 永远收不到 → 永远不轮询
```

**检测时间**: 6-7 分钟

---

### S3: 轮询后续调度消息丢失

```
Worker 第1次轮询: 作业还在执行
    ↓
返回 True (继续调度)
    ↓
Beat 30秒后发送: schedule(...)
    ↓
❌ 消息丢失
    ↓
不再轮询 → 作业完成了也不知道
```

**检测时间**: 30-31 分钟（慢档扫描）

---

### S4: 回调处理消息丢失

```
外部系统回调: http://engine/callback
    ↓
Engine 写入 callback_data 表
    ↓
Engine 发送: schedule(process, callback_data_id)
    ↓
❌ 消息丢失
    ↓
回调数据在库中，但永远不被处理
```

**检测时间**: 3-4 分钟（回调扫描，最快）

---

### S5: 并行汇聚唤醒消息丢失

```
并行网关 → 分支A、分支B
    ↓
分支A 完成 ✅
分支B 完成 ✅
    ↓
Engine 发现都完成了
    ↓
Engine 发送: wake_up_parent(父进程)
    ↓
❌ 消息丢失
    ↓
主干永远不继续
```

**检测时间**: 6-7 分钟

---

### S6: 并行分支启动消息丢失

```
并行网关分出3个分支
    ↓
Engine 发送3条消息:
  - execute(分支A)
  - execute(分支B) ❌ 丢失
  - execute(分支C)
    ↓
分支A、C 正常执行
分支B 永远不启动
    ↓
汇聚网关永远等不齐
```

**检测时间**: 6-7 分钟

---

## 🔬 三期如何解决消息丢失

### 检测 (P3-1)

```python
# Beat 定时触发扫描任务
每1分钟 → signature_scan()
    ↓
查询数据库: 6分钟无动静的流程
    ↓
逐个分析: 符合 S1-S6 哪种特征？
    ↓
登记诊断案例: DiagnosticCase
    ↓
状态: open
类型: execute_dispatch_lost (S1)
证据: {...}
```

### 防重复 (P3-2)

```python
# 发送消息时带上预期状态
message = {
    "task": "execute",
    "kwargs": {
        "node_id": "node_2",
        "fence_token": {
            "process_version": 123,
            "expected_state": "node_1_finished"
        }
    }
}

# Worker 收到消息时验证
def execute(node_id, fence_token=None):
    if fence_token:
        # 检查进程状态是否符合预期
        if not verify_fence(fence_token):
            # 状态已变化,消息过期,丢弃
            logger.info("[fence] dropped message")
            return
    
    # 状态正确,执行节点
    ...
```

### 重放 (P3-3)

```python
# 人工重放
def apply_recovery(case_id):
    case = DiagnosticCase.objects.get(id=case_id)
    
    # 1. 重新读取最新状态
    process = Process.objects.get(id=case.process_id)
    node = Node.objects.get(id=case.node_id)
    
    # 2. 判断是否还卡着
    if node.state == 'FINISHED':
        # 已经不卡了(自己好了)
        return 'obsolete'
    
    # 3. 推导要重放的消息
    if case.signature == 'execute_dispatch_lost':
        next_node = get_next_node(node)
        
        # 4. 带上预期状态
        fence_token = {
            "process_version": process.version,
            "expected_state": f"{node.id}_finished"
        }
        
        # 5. 发送消息
        celery.send_task(
            'execute',
            kwargs={
                'node_id': next_node.id,
                'fence_token': fence_token
            },
            queue='er_execute_default'
        )
        
        # 6. 记录重放
        DiagnosticRecovery.objects.create(
            case_id=case.id,
            result='dispatched',
            operator='manual'
        )
        
        return 'dispatched'
```

---

## 📝 总结

### 核心要点

1. **Interface 是门面**，Engine 是大脑，Worker 是手脚
2. **Redis 是消息传递的唯一通道**，消息丢了流程就卡了
3. **Worker 执行，Beat 调度**，缺一不可
4. **三期功能靠 Beat 定时检测**，靠 Worker 执行重放
5. **门禁机制防重复**，重放才安全

### 关键配置

```bash
# 消息队列
BROKER_URL=redis://localhost:6379/0

# Worker 并发
celery -A config worker -P gevent -c 100

# Beat 调度
celery -A config beat

# 三期检测 (需要 Beat)
BKAPP_DIAGNOSTICS_*_SCAN_ENABLED=1
```

### 消息流转链路

```
Engine → Redis → Worker → Engine → Redis → Worker → ...
  ↑                         ↓
  └─────── Beat 定时触发 ←──┘
```

---

**版本历史**:
- v001 (2026-10-15): 初版，完整架构和流程说明
