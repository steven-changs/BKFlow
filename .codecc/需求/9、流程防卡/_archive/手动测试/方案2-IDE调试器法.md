# 方案2：IDE 调试器法（备选方案）⭐⭐⭐⭐

## 📋 方案概述

**核心思想**：使用 IDE（VSCode 或 PyCharm）的远程调试功能，在 bamboo-engine 的消息发送代码处打断点，当程序暂停时手动重启 Worker，模拟真实的消息丢失场景。

**适用场景**：
- ✅ 深入调试和学习引擎执行流程
- ✅ 观察所有变量状态
- ✅ 精确控制执行流程
- ✅ 测试 S1/S5/S6（执行消息丢失）

## 🎯 方案优势

| 优势 | 说明 |
|------|------|
| **精确控制** | 可以单步执行，观察每一步的状态变化 |
| **深入理解** | 可以查看所有变量、调用栈、内存状态 |
| **灵活断点** | 可以在任何位置打断点，测试不同场景 |
| **不修改代码** | 不需要修改任何源代码 |
| **可重复** | 可以反复测试，重新运行断点 |

## 🔍 技术原理

### 远程调试工作原理

```
IDE (调试客户端)                    Celery Worker (调试服务器)
       |                                      |
       |  1. 连接到 debugpy 端口 5678         |
       |------------------------------------->|
       |                                      |
       |  2. 设置断点                          |
       |------------------------------------->|
       |                                      |
       |  3. 执行流程，命中断点                |
       |<-------------------------------------|
       |  程序暂停，等待指令                   |
       |                                      |
       |  4. 观察变量、调用栈                  |
       |<------------------------------------>|
       |                                      |
       |  5. 用户重启 Worker                   |
       |                                   [Worker 死亡]
       |                                      |
       |  6. 恢复执行（发送消息失败）          |
       |------------------------------------->|
       |                                   [消息丢失]
```

### 断点位置说明

```python
# bamboo_engine/engine.py Line 1258-1266

def execute(self, process_id, node_id, ...):
    while True:
        # ... 节点执行完成 ...
        
        if execute_result.dispatch_processes:
            # 🔴 在这里打断点 (Line 1259)
            # 断点命中时：
            #   - 当前节点状态: FINISHED
            #   - dispatch_processes: 包含下一个节点信息
            #   - 消息还未发送
            
            for d in execute_result.dispatch_processes:
                # 🟡 或者在这里打断点 (Line 1260)
                # 更精确的位置
                
                self.runtime.execute(  # ← 发送消息
                    process_id=d.process_id,
                    node_id=d.node_id,
                    ...
                )
```

## 🛠️ VSCode 配置步骤

### 步骤1：安装 Python 扩展

1. 打开 VSCode
2. 安装扩展：`Python` (by Microsoft)
3. 安装扩展：`Debugpy` (by Microsoft)

### 步骤2：配置 launch.json

创建 `.vscode/launch.json`：

```json
{
    "version": "0.2.0",
    "configurations": [
        {
            "name": "Attach to Celery Worker",
            "type": "python",
            "request": "attach",
            "connect": {
                "host": "localhost",
                "port": 5678
            },
            "pathMappings": [
                {
                    "localRoot": "${workspaceFolder}",
                    "remoteRoot": "D:\\program\\project\\BAK1\\BKFlow"
                },
                {
                    "localRoot": "D:\\program\\env\\bkflow_env\\Lib\\site-packages",
                    "remoteRoot": "D:\\program\\env\\bkflow_env\\Lib\\site-packages"
                }
            ],
            "justMyCode": false
        }
    ]
}
```

### 步骤3：启动调试服务器

创建启动脚本 `start-celery-worker-debug.ps1`：

```powershell
# 启动脚本：带调试器的 Celery Worker

Write-Host "================================================" -ForegroundColor Cyan
Write-Host "启动 Celery Worker (调试模式)" -ForegroundColor Cyan
Write-Host "================================================" -ForegroundColor Cyan
Write-Host ""

# 设置环境变量
$env:PYTHONPATH = "D:\program\project\BAK1\BKFlow"

# 配置三期检测
$env:BKAPP_DIAGNOSTICS_CALLBACK_SCAN_ENABLED = "1"
$env:BKAPP_DIAGNOSTICS_SIGNATURE_SCAN_ENABLED = "1"
$env:BKAPP_DIAGNOSTICS_WINDOW_SCAN_ENABLED = "1"

Write-Host "✅ 环境变量已配置" -ForegroundColor Green
Write-Host ""
Write-Host "📝 调试信息:" -ForegroundColor Yellow
Write-Host "   - 调试端口: 5678"
Write-Host "   - 等待 IDE 连接..."
Write-Host "   - 在 VSCode 中按 F5 连接调试器"
Write-Host ""

# 启动 Worker (带调试器)
cd D:\program\project\BAK1\BKFlow
& "D:\program\env\bkflow_env\Scripts\python.exe" `
    -m debugpy `
    --listen 5678 `
    --wait-for-client `
    -m celery `
    -A celery_app worker `
    -l info `
    -P gevent `
    -c 100 `
    --logfile=logs/celery-worker-debug.log
```

### 步骤4：设置断点

在 VSCode 中：

1. 打开文件：`D:\program\env\bkflow_env\Lib\site-packages\bamboo_engine\engine.py`
2. 找到 Line 1259：`if execute_result.dispatch_processes:`
3. 在该行左侧点击，设置红色断点
4. 可选：在 Line 1260 也设置断点（更精确）

### 步骤5：连接调试器

```powershell
# 1. 启动 Worker
.\start-celery-worker-debug.ps1

# 看到提示：
# [debugpy] Waiting for client to attach...

# 2. 在 VSCode 中按 F5 (或点击调试面板的绿色三角)
# 选择 "Attach to Celery Worker"

# 3. 看到连接成功提示
```

### 步骤6：执行测试

1. **创建测试流程**：开始 → 节点1 → 节点2 → 结束
2. **执行流程**：点击"执行"按钮
3. **断点命中**：程序在 Line 1259 暂停
4. **观察状态**：
   - 查看 `execute_result.dispatch_processes`
   - 查看 `node_id`（应该是节点1）
   - 查看 `d.node_id`（应该是节点2）
5. **重启 Worker**：
   - 在 Worker 终端按 Ctrl+C
   - 等待 Worker 完全停止
6. **恢复执行**：
   - 在 VSCode 中按 F5 (Continue)
   - 观察错误日志（消息发送失败）
7. **验证卡住**：
   - 访问任务详情页
   - 节点1 已完成，节点2 未开始
   - 等待 6 分钟检查三期检测

## 🛠️ PyCharm 配置步骤

### 步骤1：配置远程调试

1. **打开 PyCharm**
2. **Run > Edit Configurations...**
3. **点击 + > Python Debug Server**
4. **配置**：
   - Name: `Celery Worker Debug`
   - IDE host name: `localhost`
   - Port: `5678`
   - Path mappings:
     - `D:\program\project\BAK1\BKFlow=D:\program\project\BAK1\BKFlow`
     - `D:\program\env\bkflow_env\Lib\site-packages=D:\program\env\bkflow_env\Lib\site-packages`

### 步骤2：安装 pydevd

```powershell
& "D:\program\env\bkflow_env\Scripts\pip.exe" install pydevd-pycharm~=233.11799.259
```

> 注：版本号要匹配你的 PyCharm 版本

### 步骤3：修改启动脚本

创建 `start-celery-worker-pycharm.ps1`：

```powershell
# PyCharm 调试启动脚本

$env:PYTHONPATH = "D:\program\project\BAK1\BKFlow"

# 配置三期检测
$env:BKAPP_DIAGNOSTICS_CALLBACK_SCAN_ENABLED = "1"
$env:BKAPP_DIAGNOSTICS_SIGNATURE_SCAN_ENABLED = "1"
$env:BKAPP_DIAGNOSTICS_WINDOW_SCAN_ENABLED = "1"

Write-Host "启动 Celery Worker (PyCharm 调试模式)" -ForegroundColor Cyan
Write-Host "⚠️  请先在 PyCharm 中启动 Debug Server" -ForegroundColor Yellow
Write-Host ""

cd D:\program\project\BAK1\BKFlow

# 添加调试器连接代码
$debugCode = @"
import pydevd_pycharm
pydevd_pycharm.settrace('localhost', port=5678, stdoutToServer=True, stderrToServer=True)
"@

# 启动 Worker
& "D:\program\env\bkflow_env\Scripts\python.exe" `
    -c "$debugCode; import celery.bin.celery; celery.bin.celery.main()" `
    -A celery_app worker `
    -l info `
    -P gevent `
    -c 100
```

### 步骤4：使用流程

1. 在 PyCharm 中点击 Debug Server 的绿色虫子图标
2. 运行 `start-celery-worker-pycharm.ps1`
3. 在 `engine.py` 的 Line 1259 设置断点
4. 执行测试流程
5. 断点命中后，重启 Worker
6. 继续执行，观察结果

## 🎛️ 调试技巧

### 1. 观察关键变量

在断点处，查看以下变量：

```python
# 当前节点信息
node_id              # 当前执行的节点
current_node_id      # 同上

# 执行结果
execute_result.should_sleep          # 是否休眠
execute_result.dispatch_processes    # 要派发的子进程列表
execute_result.next_node_id          # 下一个节点

# 下一个节点信息
for d in execute_result.dispatch_processes:
    d.process_id     # 子进程ID
    d.node_id        # 下一个节点ID
```

### 2. 条件断点

在 VSCode 中右键断点，设置条件：

```python
# 只在特定节点ID时断点
node_id == "n967a5513b533fb5a50c60b2fe4ae6d3"

# 只在特定流程时断点
root_pipeline_id == "nabdeb6cdc963eedaff803aeb56c6579"
```

### 3. 日志断点

不暂停程序，只输出日志：

```python
# 右键断点 > Edit Breakpoint > Log message
print(f"Dispatching to {d.node_id}")
```

### 4. 调用栈分析

在断点处查看调用栈：

```
execute (engine.py:1259)
  ↑
_execute (celery_task.py:xxx)
  ↑
task_run (celery/app/task.py:xxx)
  ↑
Worker.process_task (worker.py:xxx)
```

## 🐛 故障排查

### 问题1：无法连接到调试器

**症状**：VSCode 显示 "Could not connect to debugpy"

**解决**：
```powershell
# 1. 检查端口是否被占用
netstat -ano | findstr :5678

# 2. 检查防火墙
# 确保允许本地连接到 5678 端口

# 3. 确认 debugpy 已安装
& "D:\program\env\bkflow_env\Scripts\pip.exe" show debugpy
```

### 问题2：断点不命中

**症状**：流程执行完了，但断点没有触发

**检查**：
```python
# 1. 确认断点位置正确
# 打开 engine.py，找到 Line 1259

# 2. 确认 "Just My Code" 已关闭
# launch.json 中设置: "justMyCode": false

# 3. 确认路径映射正确
# 检查 pathMappings 配置
```

### 问题3：调试模式太慢

**症状**：Worker 响应很慢，任务堆积

**解决**：
```powershell
# 方法1：只在需要时使用调试模式
# 平时用正常模式运行

# 方法2：使用条件断点
# 只在特定任务/节点时断点

# 方法3：增加 Worker 数量
# -c 参数改大一些（但调试模式仍然较慢）
```

### 问题4：重启 Worker 后调试器断开

**症状**：重启后无法继续调试

**这是正常现象**：
- Worker 重启后，旧的调试连接断开
- 需要重新启动 Worker 并连接调试器
- 这正是我们要的效果（模拟消息丢失）

## 📊 调试检查清单

测试前检查：

- [ ] IDE 调试扩展已安装
- [ ] launch.json 配置正确
- [ ] pathMappings 路径正确
- [ ] debugpy 已安装 (VSCode) 或 pydevd-pycharm (PyCharm)
- [ ] 三期检测开关已开启
- [ ] 断点位置正确（Line 1259）
- [ ] "Just My Code" 已关闭

测试中检查：

- [ ] 调试器连接成功
- [ ] 流程开始执行
- [ ] 断点被命中
- [ ] 变量显示正确
- [ ] Worker 重启成功
- [ ] 继续执行后消息发送失败

测试后验证：

- [ ] 节点1 状态为 FINISHED
- [ ] 节点2 未开始执行
- [ ] 任务状态显示"执行中"
- [ ] 6 分钟后检测到 S1 案例
- [ ] 案例置信度 >= 0.95

## 🔄 与方案1的对比

| 特性 | 方案2 (IDE调试器) | 方案1 (Monkey Patch) |
|------|------------------|---------------------|
| **学习曲线** | ⭐⭐⭐ 需要熟悉IDE | ⭐⭐⭐⭐⭐ 简单直接 |
| **观察能力** | ⭐⭐⭐⭐⭐ 可查看所有变量 | ⭐⭐⭐ 只能看日志 |
| **执行速度** | ⭐⭐ 调试模式较慢 | ⭐⭐⭐⭐⭐ 正常速度 |
| **自动化** | ⭐ 难以自动化 | ⭐⭐⭐⭐⭐ 易于自动化 |
| **适用场景** | 深入学习、问题定位 | 快速测试、批量验证 |

## 📝 测试记录模板

```markdown
### 测试记录 - IDE 调试器法

**测试时间**: 2024-12-19 14:30

**测试环境**:
- IDE: VSCode / PyCharm
- Python: 3.11.15
- bamboo-pipeline: 3.29.10

**步骤记录**:
1. [ ] 启动调试服务器
2. [ ] 连接调试器成功
3. [ ] 设置断点 (Line 1259)
4. [ ] 创建测试流程: ID = _______
5. [ ] 执行流程
6. [ ] 断点命中时间: _______
7. [ ] 观察到的变量:
   - node_id: _______
   - d.node_id: _______
   - dispatch_processes 数量: _______
8. [ ] Worker 重启时间: _______
9. [ ] 继续执行结果: _______

**验证结果**:
- [ ] 节点1 FINISHED
- [ ] 节点2 未开始
- [ ] 任务显示"执行中"
- [ ] 等待时间: _____ 分钟
- [ ] 检测到 S1: 是/否
- [ ] 案例 ID: _______
- [ ] 置信度: _______

**截图**:
- [ ] 断点命中时的调用栈
- [ ] 变量监视窗口
- [ ] 任务详情页状态
- [ ] 检测结果

**备注**:
_______________________
```

## 🔗 相关资源

### VSCode 调试文档
- [Python debugging in VS Code](https://code.visualstudio.com/docs/python/debugging)
- [Remote debugging](https://code.visualstudio.com/docs/python/debugging#_remote-debugging)

### PyCharm 调试文档
- [Remote debugging with PyCharm](https://www.jetbrains.com/help/pycharm/remote-debugging-with-product.html)
- [Debugging Python code](https://www.jetbrains.com/help/pycharm/debugging-code.html)

### 相关文档
- `方案1-MonkeyPatch法.md` - 首选方案
- `../三期卡住治理做了什么.md` - 三期原理说明
- `../自动测试/S1/` - S1 自动化测试

---

**文档版本**: v1.0  
**创建日期**: 2024-12-19  
**最后更新**: 2024-12-19  
**适用版本**: BKFlow (Python 3.11.15, bamboo-pipeline 3.29.10)
