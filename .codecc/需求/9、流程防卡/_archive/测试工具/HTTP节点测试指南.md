# HTTP 节点轮询测试指南

## 快速决策

### 方案一：用定时节点（推荐 ✅）

**优点**：
- 不需要额外服务
- 配置简单，5 分钟搞定
- 轮询行为稳定可预测

**步骤**：
1. 在流程中添加"定时节点"
2. 设置等待时间：20 分钟
3. 按照验证文档制造 S2、S3 消息丢失

---

### 方案二：用 HTTP 节点 + Mock 服务

**优点**：
- 更贴近真实业务场景
- 可以测试 HTTP 请求失败、超时等复杂情况
- 可以控制任务完成时间

**步骤**：见下文

---

## 方案二：HTTP 节点详细步骤

### 第一步：启动 Mock 服务

```bash
# 1. 安装 Flask（如果还没安装）
pip install flask

# 2. 启动 Mock 服务
cd D:\program\project\BAK1\BKFLOW-KMS\BKFlow\owner\需求\4、流程防卡\测试工具
python mock_http_server.py

# 看到以下输出说明启动成功：
# ============================================================
# 流程防卡测试 - Mock HTTP 服务器
# ============================================================
# 
# 接口列表：
#   - http://127.0.0.1:5555/api/task/start       启动异步任务
#   - http://127.0.0.1:5555/api/task/status/:id  查询任务状态
#   ...
```

### 第二步：验证 Mock 服务

在浏览器或命令行测试：

```bash
# 健康检查
curl http://127.0.0.1:5555/health

# 启动任务
curl http://127.0.0.1:5555/api/task/start

# 会返回：
# {
#   "result": true,
#   "task_id": "xxx-xxx-xxx",
#   "message": "任务已启动，请轮询查询状态"
# }

# 查询任务状态（替换 task_id）
curl http://127.0.0.1:5555/api/task/status/xxx-xxx-xxx
```

### 第三步：在 BKFlow 中配置 HTTP 节点

#### 场景 A：测试轮询（S2、S3）

**节点 1：启动任务**
- HTTP 请求方法：`GET`
- HTTP 请求目标地址：`http://127.0.0.1:5555/api/task/start`
- HTTP 请求成功条件：`resp.result==True`
- 输出变量：
  - `task_id` = `${data.task_id}`

**节点 2：查询任务状态（轮询节点）**
- HTTP 请求方法：`GET`
- HTTP 请求目标地址：`http://127.0.0.1:5555/api/task/status/${task_id}`
- HTTP 请求成功条件：`resp.result==True and resp.status=='success'`
  - 💡 **关键**：只有 `status=='success'` 时才算成功
  - 在此之前会一直轮询（产生 S2、S3 消息）

#### 场景 B：测试立即返回（不轮询）

- HTTP 请求方法：`GET`
- HTTP 请求目标地址：`http://127.0.0.1:5555/api/immediate`
- HTTP 请求成功条件：`resp.result==True`

---

## 制造 S2、S3 消息丢失

### S2：首次轮询消息丢失

**原理**：轮询节点开始后的第一次轮询消息

**步骤**：
1. 启动流程，节点 2（查询状态）开始执行
2. **立即**停止 `peri-er-s` 进程（所有副本）
3. 在 RabbitMQ 管理页面找到 `er_schedule_periodic_task` 队列
4. 确认 `Ready = 1`（有一条消息）
5. 查看消息内容，确认是你的任务
6. 选择 `Reject requeue false`，删除这条消息
7. 启动 `peri-er-s` 进程
8. **约 6-7 分钟后**，检测到 S2 类型卡住

### S3：后续轮询消息丢失

**原理**：轮询节点后续的轮询消息

**步骤**：
1. 启动流程，节点 2（查询状态）开始执行
2. **等待 1-2 分钟**（让首次轮询完成）
3. 停止 `peri-er-s` 进程
4. 删掉队列里的下一次轮询消息
5. 启动 `peri-er-s` 进程
6. **约 30 分钟后**（或配置加速参数后 11 分钟），检测到 S3 类型卡住

---

## Mock 服务的接口说明

### `/api/task/start` - 启动异步任务

**返回**：
```json
{
  "result": true,
  "task_id": "uuid",
  "message": "任务已启动"
}
```

### `/api/task/status/:id` - 查询任务状态

**返回（进行中）**：
```json
{
  "result": true,
  "status": "running",
  "progress": 50,
  "message": "任务执行中，进度 50%"
}
```

**返回（完成）**：
```json
{
  "result": true,
  "status": "success",
  "progress": 100,
  "data": {
    "task_id": "uuid",
    "message": "任务执行成功",
    "output": "这是任务的输出结果"
  }
}
```

**说明**：
- 任务从启动到完成需要 **120 秒**（2 分钟）
- HTTP 节点会一直轮询直到 `status == 'success'`
- 每次轮询都会产生调度消息（S2、S3）

### `/api/immediate` - 立即返回

**返回**：
```json
{
  "result": true,
  "message": "立即返回的结果",
  "data": {
    "timestamp": "2026-10-16T10:30:00",
    "value": "success"
  }
}
```

**说明**：不需要轮询，一次请求就成功

---

## 常见问题

### Q1: Mock 服务启动失败，端口被占用

```bash
# 查看 5555 端口占用
netstat -ano | findstr 5555

# 修改端口（编辑 mock_http_server.py 最后一行）
app.run(host='127.0.0.1', port=6666, debug=True)
```

### Q2: HTTP 节点无法访问 127.0.0.1

**原因**：可能有域名白名单限制

**解决**：
1. 检查配置 `BKAPP_ALLOWED_DOMAINS`
2. 添加 `127.0.0.1` 或 `localhost` 到白名单
3. 或者使用服务器的真实 IP

### Q3: HTTP 节点不轮询，立即成功了

**原因**：成功条件设置不对

**检查**：
- 节点 2 的成功条件必须是：`resp.result==True and resp.status=='success'`
- 不要只写 `resp.result==True`（这样第一次就成功了）

### Q4: 想加快测试速度

**方法 1**：修改 Mock 服务的任务持续时间
```python
# mock_http_server.py 第 45 行
'duration': 30,  # 改成 30 秒
```

**方法 2**：使用加速参数（见验证文档 3.3 节）
```bash
BKAPP_DIAGNOSTICS_SIGNATURE_SLOW_THRESHOLD_SECONDS=600  # S3 约 11 分钟发现
```

---

## 我的建议

根据你的测试目标：

### 如果目标是：验证流程防卡功能（检测、重放、自动恢复）

**推荐方案一（定时节点）**
- 理由：简单快速，不需要额外服务
- 时间成本：配置 5 分钟，测试 20 分钟

### 如果目标是：理解 HTTP 轮询的真实场景 + 测试防卡

**推荐方案二（HTTP + Mock）**
- 理由：更接近真实业务，可以学习轮询机制
- 时间成本：配置 15 分钟，测试 30 分钟

**你打算怎么选？我可以继续协助你。**
