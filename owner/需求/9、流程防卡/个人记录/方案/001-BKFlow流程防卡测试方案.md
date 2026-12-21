# BKFlow 流程防卡测试方案 - v001

**版本**: 001  
**创建时间**: 2026-10-15  
**目的**: 验证 BKFlow 是否存在消息丢失导致流程卡住的问题，并测试三期功能的检测和恢复能力

---

## 📊 当前环境状态

### 版本信息
- **bamboo-pipeline**: 3.29.10 ✅ (三期要求 >= 3.24.21)
- **bamboo-engine**: 2.11.4 ✅
- **三期功能状态**: 代码已具备，数据表已存在，**但配置未开启**
- **消息队列**: Redis (localhost:6379)
- **Celery 配置**: gevent -c 100 ✅

### 队列配置
- **执行队列**: `er_execute_default` (S1/S5/S6 类型消息)
- **调度队列**: `er_schedule_default` (S2/S3/S4 类型消息)

---

## 🎯 测试目标

1. **验证问题存在**: 确认 BKFlow 是否存在消息丢失导致流程永久卡住
2. **识别丢失类型**: 重点测试 S1(最常见) 和 S4(回调)
3. **测试三期能力**: 验证三期功能的检测时间、准确性、恢复效果
4. **建立对比基线**: 为后续决策提供数据

---

## 🧪 测试阶段

### 阶段1: 验证问题存在 (三期关闭)

**配置**: 当前配置，无需修改

#### 用例 1.1: S1 - 节点完成后执行消息丢失 ⭐

**问题背景**: 这是 2026-09-24 事故的主要类型

**准备工作**:
```powershell
# 1. 启动所有服务
cd D:\program\project\BKFlow
.\scripts\start-all.ps1

# 2. 等待服务启动完成 (约20秒)
# 验证端口
Get-NetTCPConnection -LocalPort 8000,8001 -State Listen
```

**创建测试流程**:
1. 访问 https://localhost:9007
2. 创建新模板，命名为"测试-S1-消息丢失"
3. 添加3个节点:
   - 节点1: 消息提示 (bk_display) - 内容: "节点1"
   - 节点2: 消息提示 (bk_display) - 内容: "节点2"
   - 节点3: 消息提示 (bk_display) - 内容: "节点3"
4. 保存模板

**执行测试**:
```powershell
# 步骤1: 启动任务
# 在浏览器中点击"执行"按钮

# 步骤2: 立即停止执行队列的 Worker
# 在运行 Celery Worker 的窗口按 Ctrl+C

# 步骤3: 等待节点1完成 (约1-2秒)
# 观察页面，节点1应该变为"已完成"

# 步骤4: 删除执行消息
redis-cli
LLEN er_execute_default
LRANGE er_execute_default 0 -1
# 确认这是你的任务的消息后删除
LPOP er_execute_default
exit

# 步骤5: 重新启动 Celery Worker
.\scripts\start-celery-worker.ps1
```

**预期结果**:
- ❌ 节点1 显示"已完成"
- ❌ 节点2 永远不开始
- ❌ 任务显示"执行中"状态
- ❌ 无任何检测或告警
- ❌ 永久卡住，无法自动恢复

**验证方式**:
```bash
# API 查询任务状态
curl http://localhost:8000/task/get_task_states/{任务ID}/?space_id=1

# 预期响应:
# {
#   "result": true,
#   "data": {
#     "state": "RUNNING",
#     "children": {
#       "节点1": "FINISHED",  // 只有节点1
#       // 节点2 和节点3 不存在
#     }
#   }
# }
```

**观察时间记录**:
- [ ] 卡住后 10 分钟 - 检测状态: 
- [ ] 卡住后 30 分钟 - 检测状态: 
- [ ] 卡住后 1 小时 - 检测状态: 
- [ ] 卡住后 3 小时 - 检测状态: 

---

#### 用例 1.2: S4 - 回调消息丢失

**准备工作**:
创建模板"测试-S4-回调丢失":
- 节点1: 暂停节点
- 节点2: 消息提示 - 内容: "暂停后继续"
- 节点3: 消息提示 - 内容: "完成"

**执行测试**:
```powershell
# 步骤1: 启动任务，执行到暂停节点

# 步骤2: 停止调度队列的 Worker
# 在 Celery Worker 窗口按 Ctrl+C

# 步骤3: 在页面点击"继续"按钮
# 此时回调数据已写入数据库，但处理消息在队列中

# 步骤4: 删除调度消息
redis-cli
LLEN er_schedule_default
LRANGE er_schedule_default 0 -1
LPOP er_schedule_default
exit

# 步骤5: 重启 Worker
.\scripts\start-celery-worker.ps1
```

**预期结果**:
- ❌ 暂停节点一直显示"执行中"
- ❌ 回调数据已在数据库，但未被处理
- ❌ 无检测或告警
- ❌ 永久卡住

**验证回调数据**:
```python
python manage.py shell

>>> from pipeline.eri.models import CallbackData
>>> callbacks = CallbackData.objects.filter(is_handled=False)
>>> for cb in callbacks:
...     print(f"回调ID: {cb.id}, 处理状态: {cb.is_handled}")
```

---

#### 用例 1.3: 对照组 - 正常流程

**目的**: 确认测试环境正常

**操作**:
1. 创建相同的流程
2. 正常执行，不删除任何消息
3. 观察是否正常完成

**预期结果**:
- ✅ 所有节点正常执行
- ✅ 任务在几秒内完成
- ✅ 最终状态为"完成"

---

### 阶段2: 开启三期检测 (只检测，不重放)

**配置修改**:

编辑 `D:\program\project\BKFlow\.env`，在文件末尾添加:

```bash
# ==================== 三期卡住治理配置 - 阶段2: 检测观察 ====================
# P3-1: 检测全覆盖
BKAPP_DIAGNOSTICS_CALLBACK_SCAN_ENABLED=1        # 回调扫描 (每30秒)
BKAPP_DIAGNOSTICS_SIGNATURE_SCAN_ENABLED=1       # 丢失类型扫描 (每1分钟)
BKAPP_DIAGNOSTICS_WINDOW_SCAN_ENABLED=1          # 无动静兜底扫描 (每10分钟)

# P3-2: 门禁 (暂不开启)
BKAPP_PIPELINE_FENCE_EMIT_ENABLED=0
BKAPP_PIPELINE_FENCE_ENFORCE=0

# P3-3 & P3-4: 重放 (禁用)
BKAPP_DIAGNOSTICS_RECOVERY_MODE=disabled
BKAPP_DIAGNOSTICS_APPLY_ENABLED=0
```

**重启服务**:
```powershell
# 停止所有服务窗口 (Ctrl+C)
# 重新启动
.\scripts\start-all.ps1
```

**验证配置生效**:
```powershell
# 查看 Celery Beat 日志
# 应该能看到类似日志:
# [pipeline_diagnostics_scan] callback scan started
# [pipeline_diagnostics_scan] signature scan started
```

---

#### 用例 2.1: S1 检测测试

**操作**: 重复用例 1.1 的步骤

**预期结果**:
- ✅ 约 **6-7 分钟**后应该检测到卡住
- ✅ 登记为 `execute_dispatch_lost` 案例
- ❌ 不会自动恢复 (RECOVERY_MODE=disabled)

**验证检测结果**:
```python
python manage.py shell

>>> from bamboo_engine.eri.models import DiagnosticCase
>>> 
>>> # 查看所有案例
>>> cases = DiagnosticCase.objects.all()
>>> for c in cases:
...     print(f"ID: {c.id}")
...     print(f"类型: {c.signature}")
...     print(f"任务: {c.root_pipeline_id}")
...     print(f"节点: {c.node_id}")
...     print(f"状态: {c.status}")
...     print(f"检测时间: {c.detected_at}")
...     print("---")
>>> 
>>> # 查看最新案例的证据
>>> latest = cases.last()
>>> import json
>>> print(json.dumps(latest.evidence, indent=2, ensure_ascii=False))
```

**记录数据**:
- 卡住发生时间: 
- 检测到时间: 
- 检测延迟: ___ 分钟
- 案例类型: 
- 证据包内容: 

---

#### 用例 2.2: S4 检测测试

**操作**: 重复用例 1.2 的步骤

**预期结果**:
- ✅ 约 **3-4 分钟**后检测到 (回调扫描更快)
- ✅ 登记为 `callback_dispatch_lost` 案例
- ❌ 不会自动恢复

**记录数据**:
- 卡住发生时间: 
- 检测到时间: 
- 检测延迟: ___ 分钟
- 案例类型: 

---

### 阶段3: 开启门禁观察 + 人工重放

**配置修改**:

```bash
# ==================== 三期配置 - 阶段3: 门禁观察 + 人工重放 ====================
# P3-1: 检测全覆盖
BKAPP_DIAGNOSTICS_CALLBACK_SCAN_ENABLED=1
BKAPP_DIAGNOSTICS_SIGNATURE_SCAN_ENABLED=1
BKAPP_DIAGNOSTICS_WINDOW_SCAN_ENABLED=1

# P3-2: 门禁 - 开启EMIT (消息带身份证)，但不拦截
BKAPP_PIPELINE_FENCE_EMIT_ENABLED=1
BKAPP_PIPELINE_FENCE_ENFORCE=0              # ⚠️ 先不拦截，观察日志

# P3-3: 重放 - 允许预览和人工重放
BKAPP_DIAGNOSTICS_RECOVERY_MODE=preview     # preview 模式
BKAPP_DIAGNOSTICS_APPLY_ENABLED=1           # 允许手动重放
```

**重启服务**

---

#### 用例 3.1: 门禁观察测试

**目的**: 验证正常消息都带上了预期状态，无误判

**操作**:
1. 创建新流程，正常执行 (不删除消息)
2. 观察 Celery Worker 日志

**预期结果**:
- ✅ 流程正常完成
- ✅ 日志中应该**没有** `[fence] would be dropped` 记录
- ⚠️ 如果有，需要记录并分析原因

**验证日志**:
```powershell
# 在 Celery Worker 窗口查找
# 搜索: [fence]
# 应该没有任何输出，或只有正常的 "fence check passed"
```

---

#### 用例 3.2: S4 人工重放测试

**操作**:
1. 制造 S4 卡住 (重复用例 1.2)
2. 等待检测到案例
3. 尝试人工重放

**重放步骤**:
```python
python manage.py shell

>>> from bamboo_engine.eri.recovery import preview_recovery, apply_recovery
>>> from bamboo_engine.eri.models import DiagnosticCase
>>> 
>>> # 1. 找到案例
>>> case = DiagnosticCase.objects.filter(
...     signature='callback_dispatch_lost',
...     status='open'
... ).first()
>>> 
>>> print(f"案例ID: {case.id}")
>>> print(f"节点: {case.node_id}")
>>> 
>>> # 2. 预览重放
>>> preview = preview_recovery(case.id)
>>> print("预览结果:")
>>> print(preview)
>>> 
>>> # 3. 执行重放
>>> result = apply_recovery(case.id)
>>> print("重放结果:")
>>> print(result)
>>> 
>>> # 4. 等待3分钟，查看回查结果
>>> import time
>>> time.sleep(180)
>>> 
>>> # 5. 刷新案例状态
>>> case.refresh_from_db()
>>> print(f"案例状态: {case.status}")
>>> 
>>> # 6. 查看重放记录
>>> from bamboo_engine.eri.models import DiagnosticRecovery
>>> recovery = DiagnosticRecovery.objects.filter(case_id=case.id).first()
>>> print(f"重放结果: {recovery.result}")
>>> print(f"派发时间: {recovery.dispatched_at}")
>>> print(f"回查时间: {recovery.settled_at}")
```

**预期结果**:
- ✅ 预览显示 `previewed` 或 `can_replay: true`
- ✅ 重放执行成功 (`dispatched`)
- ✅ 3分钟后回查，状态变为 `applied`
- ✅ 任务恢复执行，暂停节点完成
- ✅ 案例状态变为 `resolved`

---

#### 用例 3.3: S1 人工重放测试 (预期失败)

**操作**:
1. 制造 S1 卡住
2. 等待检测
3. 尝试重放

**预期结果**:
- ❌ 预览返回 `blocked`
- ❌ 原因: `fence enforce is off` (因为 ENFORCE 未开启)
- ⚠️ 这是正确的行为，防止在没有拦截保护的情况下重放

---

### 阶段4: 开启完整防护 (检测 + 门禁 + 人工重放)

**配置修改**:

```bash
# ==================== 三期配置 - 阶段4: 完整防护 ====================
# P3-1: 检测全覆盖
BKAPP_DIAGNOSTICS_CALLBACK_SCAN_ENABLED=1
BKAPP_DIAGNOSTICS_SIGNATURE_SCAN_ENABLED=1
BKAPP_DIAGNOSTICS_WINDOW_SCAN_ENABLED=1

# P3-2: 门禁 - 开启拦截 ⚠️
BKAPP_PIPELINE_FENCE_EMIT_ENABLED=1
BKAPP_PIPELINE_FENCE_ENFORCE=1              # ⚠️ 开始真正拦截

# P3-3: 重放 - 允许人工重放
BKAPP_DIAGNOSTICS_RECOVERY_MODE=preview
BKAPP_DIAGNOSTICS_APPLY_ENABLED=1
```

**⚠️ 重要**: 开启 ENFORCE 后，重复消息会被真正丢弃

**重启服务**

---

#### 用例 4.1: S1 人工重放 + 防重复测试

**操作**:
1. 制造 S1 卡住
2. 等待检测
3. 人工重放
4. **不重启 Worker** (让原消息还在队列中或延迟)

**预期结果**:
- ✅ 重放成功 (`applied`)
- ✅ 节点2 开始执行
- ✅ 如果原消息晚到，应该被拦截
- ✅ 节点2 只执行一次 (不会重复)

**验证拦截**:
```powershell
# 查看 Celery Worker 日志
# 搜索: [fence] dropped
# 应该看到类似:
# [fence] dropped message: token mismatch or state changed
```

---

#### 用例 4.2: 延迟消息测试

**目的**: 验证"原消息只是迟到，不是丢失"的场景

**操作**:
1. 制造 S1 场景，但**不删除消息**
2. 停止 Worker 约 10 分钟 (让检测发现)
3. 人工重放
4. **立即**重启 Worker

**预期结果**:
- ✅ 队列中有 2 条消息: 原消息 + 重放消息
- ✅ 第一条消息执行成功
- ✅ 第二条消息被拦截 (`dropped`)
- ✅ 节点只执行一次
- ✅ Worker 日志有 `[fence] dropped` 记录

---

### 阶段5: 自动重放灰度 (可选)

**配置修改**:

```bash
# ==================== 三期配置 - 阶段5: 自动重放 ====================
# P3-1: 检测
BKAPP_DIAGNOSTICS_CALLBACK_SCAN_ENABLED=1
BKAPP_DIAGNOSTICS_SIGNATURE_SCAN_ENABLED=1
BKAPP_DIAGNOSTICS_WINDOW_SCAN_ENABLED=1

# P3-2: 门禁
BKAPP_PIPELINE_FENCE_EMIT_ENABLED=1
BKAPP_PIPELINE_FENCE_ENFORCE=1

# P3-4: 自动重放 ⚠️
BKAPP_DIAGNOSTICS_RECOVERY_MODE=apply       # ⚠️ 自动重放模式
BKAPP_DIAGNOSTICS_APPLY_ENABLED=1
BKAPP_DIAGNOSTICS_AUTO_REPLAY_TYPES=execute_dispatch_lost,callback_dispatch_lost
BKAPP_DIAGNOSTICS_RECOVERY_PROJECT_IDS=1    # 测试项目ID
BKAPP_DIAGNOSTICS_AUTO_REPLAY_LIMIT=20
BKAPP_DIAGNOSTICS_BREAKER_THRESHOLD=50
```

**⚠️ 注意**: 自动重放会真正修改流程状态，建议充分测试前几个阶段后再开启

---

## 📝 测试记录表

### 阶段1: 问题验证

| 用例 | 测试时间 | 卡住类型 | 是否卡住 | 检测情况 | 备注 |
|------|----------|----------|----------|----------|------|
| 1.1 S1 | | S1 | | 无检测 | |
| 1.2 S4 | | S4 | | 无检测 | |
| 1.3 对照 | | - | | - | |

### 阶段2: 检测能力

| 用例 | 测试时间 | 卡住时间 | 检测时间 | 延迟(分钟) | 案例ID | 备注 |
|------|----------|----------|----------|------------|--------|------|
| 2.1 S1 | | | | | | |
| 2.2 S4 | | | | | | |

### 阶段3: 人工重放

| 用例 | 测试时间 | 案例ID | 预览结果 | 重放结果 | 恢复效果 | 备注 |
|------|----------|--------|----------|----------|----------|------|
| 3.1 门禁观察 | | - | - | - | 正常 | |
| 3.2 S4 重放 | | | | | | |
| 3.3 S1 重放 | | | blocked | - | 预期失败 | |

### 阶段4: 完整防护

| 用例 | 测试时间 | 重放结果 | 拦截次数 | 节点执行次数 | 备注 |
|------|----------|----------|----------|--------------|------|
| 4.1 S1 | | | | 1 | |
| 4.2 延迟 | | | | 1 | |

---

## 🔍 问题排查

### 检测不到卡住

**检查项**:
```bash
# 1. 配置是否生效
grep DIAGNOSTICS .env

# 2. Celery Beat 是否运行
Get-Process | Where-Object { $_.CommandLine -like '*celery*beat*' }

# 3. 查看 Beat 日志
# 应该看到 [pipeline_diagnostics_scan] 相关日志
```

### 重放不生效

**检查项**:
```bash
# 1. RECOVERY_MODE 是否正确
grep RECOVERY_MODE .env

# 2. 查看重放记录
python manage.py shell
>>> from bamboo_engine.eri.models import DiagnosticRecovery
>>> DiagnosticRecovery.objects.all().values()
```

---

## 📚 参考文档

- `owner/需求/4、流程防卡/快速开始指南.md`
- `owner/需求/4、流程防卡/三期卡住治理做了什么.md`
- `owner/需求/4、流程防卡/验证文档.md`
- `owner/engine相关/任务执行卡住问题排查.md`

---

## 🔄 版本历史

- **v001** (2026-10-15): 初版，包含5个阶段的完整测试方案
