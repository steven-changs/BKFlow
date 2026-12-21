# 方案B：BKFlow 侧自研轻量防卡——超时兜底 + 分级自动恢复

> 本方案是 [README.md](./README.md)（方案A：升级 bamboo-pipeline 集成三期）的**替代/过渡方案**。
> 核心思路：不依赖引擎三期能力，在 BKFlow 上层自建"任务级卡住检测 + 分级恢复"，用最小代价先把 924 类事故的止损时间从 9+ 小时压到 1 小时以内。

**文档版本**：v1.0 ｜ **创建日期**：2026-10-10 ｜ **状态**：待评审

---

## 1. 背景

### 1.1 问题回顾

- 流程执行依赖消息接力（RabbitMQ/Redis + Celery），消息丢失导致流程"表面执行中、实际已停摆"。
- 2026-09-24 事故：MQ 连接失效 2 秒内丢 21 条消息，17 个任务卡住 9+ 小时无人知晓。
- 三期卡住治理（见 `owner/需求/三期卡住治理做了什么.md`）给出了完整闭环，但其前提是 **升级 bamboo-pipeline 到 3.24.21+**。

### 1.2 为什么需要方案B

| 现实约束 | 说明 |
| --- | --- |
| 依赖升级周期长 | 升级 bamboo-pipeline 涉及兼容性验证、DB 迁移、回归测试，排期约 9 周（见 README 排期） |
| 引擎侧改动不可控 | 三期功能在引擎层实现，BKFlow 无法独立调整检测节奏与恢复策略 |
| 存在过渡窗口 | 在三期灰度完成之前，线上仍处于"裸奔"状态，需要止血手段 |

**方案B 定位**：过渡性兜底 + 长期与三期并存（作为最外层保险丝）。

---

## 2. 方案对比

| 维度 | 方案A（集成三期） | 方案B（自研轻量兜底） |
| --- | --- | --- |
| 检测精度 | 精确到 6 种丢失类型（S1~S6），6 分钟发现 | 任务/进程级"无动静"判定，30~60 分钟发现 |
| 恢复粒度 | 消息级重放，补发丢失的那条消息 | 任务级恢复动作（提醒 → 重试 → 继续） |
| 防重复执行 | 门禁（预期状态令牌），重放绝对安全 | 依赖引擎既有调度锁 + 恢复前状态复核，重试入口幂等 |
| 依赖变更 | 需升级 bamboo-pipeline >= 3.24.21 | **零依赖变更**，纯 BKFlow 侧实现 |
| 实现周期 | 约 9 周 | 约 2~3 周 |
| 上线风险 | 需 5 个阶段分批灰度 | 开关默认关闭，单开关灰度 |
| 长期价值 | 根治 | 与三期互补：三期负责"快速精准"，本方案负责"最后兜底" |

**结论**：若时间充裕，直接采用方案A；若需要在 1 个月内止血，先上方案B，后续三期就绪后保留其"无动静兜底扫描"角色。

---

## 3. 总体设计

```
┌────────────────────────────────────────────────────────┐
│                    BKFlow 后端                          │
│                                                        │
│  ┌──────────────────────────────────────────────────┐  │
│  │  卡住探测器 StuckDetector（Celery Beat 定时任务） │  │
│  │  每 5 分钟扫描 RUNNING 任务：                     │  │
│  │   - 任务级：整任务超过 N 分钟无活动               │  │
│  │   - 节点级：存在长时间无推进的活跃节点            │  │
│  │  判定指标：节点/调度状态最后更新时间（心跳）       │  │
│  └──────────────┬───────────────────────────────────┘  │
│                 │ 登记疑似案例（stuck_case 表）          │
│  ┌──────────────▼───────────────────────────────────┐  │
│  │  恢复决策器 RecoveryDecider                       │  │
│  │  L0 通知：企业微信/邮件告警，仅提醒               │  │
│  │  L1 自动重试：对"单节点执行超时且状态为空"的节点   │  │
│  │     走引擎 retry 入口（幂等）                     │  │
│  │  L2 自动继续：对"整体停滞"的任务走引擎 resume 入口 │  │
│  │  约束：白名单项目 + 限次（≤3次）+ 熔断 + 人工优先  │  │
│  └──────────────┬───────────────────────────────────┘  │
│                 │                                       │
│  ┌──────────────▼───────────────────────────────────┐  │
│  │  台账 stuck_case / stuck_recovery                 │  │
│  │  全程留痕：检测证据、恢复动作、结果、操作人        │  │
│  └──────────────────────────────────────────────────┘  │
└────────────────────────────────────────────────────────┘
```

**三条设计原则**（对齐三期思想，按需裁剪）：

1. **宁漏勿误**：时间戳相等、任务已暂停/撤销、定时节点（`sleep_timer`）等待中的场景一律不报，宁可交给下一轮。
2. **只走正式入口**：绝不直接改流程状态，恢复动作只调用引擎 retry / resume / pause 等 API。
3. **先观察后自动**：默认只通知不恢复（观察模式），积累 1~2 周数据后再按白名单放开自动恢复。

---

## 4. 详细设计

### 4.1 数据模型（BKFlow 新增 2 张表）

```python
# bkflow/stuck_governance/models.py

class StuckCase(models.Model):
    """疑似卡住案例"""
    task_id = models.BigIntegerField(db_index=True)
    root_pipeline_id = models.CharField(max_length=64, db_index=True)
    process_id = models.BigIntegerField(null=True)          # 引擎进程 ID，可为空
    node_id = models.CharField(max_length=64, null=True)
    stuck_type = models.CharField(max_length=32)            # task_silence / node_silence / outer_callback_timeout
    silence_seconds = models.IntegerField()                 # 无动静时长
    last_activity_time = models.DateTimeField()             # 心跳时间
    status = models.CharField(max_length=16, default="open")  # open / auto_recovered / manual_required / closed / false_alarm
    detected_at = models.DateTimeField(auto_now_add=True)
    closed_at = models.DateTimeField(null=True)
    evidence = models.JSONField(default=dict)               # 证据包：节点状态快照、调度记录

    class Meta:
        index_together = [("status", "detected_at")]


class StuckRecovery(models.Model):
    """恢复台账（对齐三期的恢复记录思想）"""
    case_id = models.BigIntegerField(db_index=True)
    action = models.CharField(max_length=16)                # notify / retry / resume / none
    result = models.CharField(max_length=16)                # dispatched / applied / ineffective / blocked / manual_required
    operator = models.CharField(max_length=32)              # username 或 "system"
    dispatched_at = models.DateTimeField(auto_now_add=True)
    settled_at = models.DateTimeField(null=True)            # 3 分钟后回查的时间
    detail = models.JSONField(default=dict)
```

### 4.2 卡住检测（Celery Beat，每 5 分钟）

扫描逻辑（只读引擎表，不写）：

```python
# bkflow/stuck_governance/detector.py（示意）

TASK_SILENCE_THRESHOLD = 30 * 60          # 整任务 30 分钟无动静
NODE_SILENCE_THRESHOLD = 60 * 60          # 活跃节点 60 分钟无动静

def run_stuck_scan():
    # 排除：暂停/撤销的任务、sleep_timer 等待中的定时节点、
    #       时间戳相等的边界情况、已被冻结的进程
    candidates = query_running_tasks_with_last_activity()
    for cand in candidates:
        if cand.silence_seconds < threshold(cand.stuck_type):
            continue
        # 幂等登记：同一 (task, process, node, stuck_type) 已有 open 案例则跳过
        StuckCase.objects.get_or_create_open_case(cand)
        metrics.incr("stuck_case_total", tags={"type": cand.stuck_type})
```

**与二期 M1 检测的区别**（吸取 924 教训，避免"排行榜压后"盲区）：

- 不做"每轮前 N 个"截断，改用**水位游标**：记录上次扫到的任务 ID/时间，每轮只处理增量跨线对象，保证每个对象恰好被检查一次。

### 4.3 分级恢复策略

| 级别 | 触发条件 | 动作 | 开关 |
| --- | --- | --- | --- |
| L0 通知 | 登记案例 | 企微/邮件告警，附带证据包链接 | 默认开 |
| L1 自动重试 | 节点状态为空/失败且无下游推进，案例无动静超过阈值 | 调用引擎 `retry`（引擎侧有调度锁，入口幂等） | 白名单 + 开关 |
| L2 自动继续 | 整任务停滞、无可重试节点 | 调用引擎 `resume` | 白名单 + 开关（最后放开） |
| 转人工 | 同一案例恢复 3 次无效；或熔断触发 | 标记 `manual_required` + 强告警 | — |

**安全约束**（对齐三期 P3-4）：

- **限次**：同一案例（指纹 = stuck_type + process + node）最多自动恢复 3 次，间隔 ≥ 3 分钟。
- **每轮上限**：每轮最多自动恢复 20 个。
- **熔断**：5 分钟内新登记案例 > 50 → 判定为 MQ 大面积故障，本轮全部只告警不恢复，并触发 `stuck_breaker_triggered` 告警。
- **回查收敛**：恢复动作派发 3 分钟后回查一次；已自愈则案例标记 `auto_recovered` 并记录"不恢复也会好"的比例，用于校准阈值。

### 4.4 防重复执行说明

方案B 不引入三期的"预期状态令牌"，防重复依赖两道既有防线 + 一道新增复核：

1. **引擎调度锁**：retry/resume 走正式入口，引擎侧调度锁保证同进程不并发执行。
2. **恢复前状态复核**：派发恢复动作前**重新读取最新状态**（不使用登记时的旧证据），卡点已不在则直接关闭案例。这与三期"重放前先按库内最新状态重新判定"一致。
3. **残余风险**：原消息只是迟到（非丢失）时，补发可能造成节点二次执行——因此 **L1/L2 默认只对白名单项目、先"跳过会重复下发作业平台作业"类节点（如 `job_exec`）开放**，观察期数据确认后逐步放开。

### 4.5 配置项

```python
# config/default.py

# 总开关（默认关闭，全关时行为与上线前一致）
BKAPP_STUCK_GOVERNANCE_ENABLED = env.bool("BKAPP_STUCK_GOVERNANCE_ENABLED", default=False)

# 检测
BKAPP_STUCK_TASK_SILENCE_SECONDS = env.int("BKAPP_STUCK_TASK_SILENCE_SECONDS", default=1800)
BKAPP_STUCK_NODE_SILENCE_SECONDS = env.int("BKAPP_STUCK_NODE_SILENCE_SECONDS", default=3600)
BKAPP_STUCK_SCAN_INTERVAL_SECONDS = env.int("BKAPP_STUCK_SCAN_INTERVAL_SECONDS", default=300)

# 恢复
BKAPP_STUCK_AUTO_RECOVERY_ENABLED = env.bool("BKAPP_STUCK_AUTO_RECOVERY_ENABLED", default=False)   # L1/L2 总开关
BKAPP_STUCK_RECOVERY_PROJECT_IDS = env.list("BKAPP_STUCK_RECOVERY_PROJECT_IDS", default=[])        # 白名单
BKAPP_STUCK_RECOVERY_LIMIT = env.int("BKAPP_STUCK_RECOVERY_LIMIT", default=20)                     # 每轮上限
BKAPP_STUCK_RECOVERY_MAX_TIMES = env.int("BKAPP_STUCK_RECOVERY_MAX_TIMES", default=3)              # 单案例限次
BKAPP_STUCK_BREAKER_THRESHOLD = env.int("BKAPP_STUCK_BREAKER_THRESHOLD", default=50)               # 熔断阈值
```

### 4.6 监控与告警

```python
stuck_case_total{type}            # 新增案例（按类型）
stuck_recovery_total{action,result}
stuck_breaker_triggered           # 熔断触发
stuck_scan_duration / stuck_scan_error_total
```

| 告警 | 条件 | 级别 |
| --- | --- | --- |
| 卡住激增 | `increase(stuck_case_total[5m]) > 10` | critical |
| 熔断触发 | `increase(stuck_breaker_triggered[5m]) > 0` | warning |
| 恢复有效率低 | `ineffective / total > 30%`（10 分钟窗口） | warning |

### 4.7 API（管理端，超管）

- `GET /api/stuck/cases/` — 案例列表（支持 status/stuck_type/task_id 过滤）
- `GET /api/stuck/cases/<id>/` — 案例详情（含证据包）
- `POST /api/stuck/cases/<id>/recover/` — 手动恢复（notify/retry/resume，带 `confirm` 二次确认）
- `GET /api/stuck/cases/<id>/recoveries/` — 恢复台账
- `GET/POST /api/stuck/config/` — 配置查看与更新（白名单、阈值）

前端控制台（任务详情页新增"卡住诊断"标签页 + 管理员配置页）可作为二期已有诊断页的扩展，本期可先用 API + 告警链接过渡。

---

## 5. 测试方案

### 5.1 关键用例

```python
class TestStuckDetection(TestCase):
    def test_silence_detection(self):
        """构造 30 分钟无动静的 RUNNING 任务，触发扫描，验证登记 open 案例"""

    def test_cursor_no_blind_zone(self):
        """批量制造 >200 个跨线任务，验证全部被扫到（无排行榜截断盲区）"""

    def test_false_positive_exclusion(self):
        """暂停/撤销任务、sleep_timer 等待节点不误报"""


class TestStuckRecovery(TestCase):
    def test_retry_idempotent(self):
        """开启自动恢复后，同时派发两次恢复动作，验证节点只执行一次"""

    def test_whitelist_and_limit(self):
        """非白名单项目不自动恢复；单案例第 4 次转 manual_required"""

    def test_breaker(self):
        """5 分钟内制造 60 个案例，验证熔断：只告警不恢复"""
```

### 5.2 演练场景（对照 924 事故）

1. 停 Worker 2 秒模拟消息丢失 → 30 分钟内应产生 `task_silence` 案例；
2. 白名单项目 + 自动恢复开启 → 35 分钟内流程续跑成功；
3. 非白名单项目 → 仅告警，案例保持 open 等待人工。

---

## 6. 上线计划（约 3 周）

| 阶段 | 内容 | 时间 |
| --- | --- | --- |
| 开发 | 数据模型 + 检测器 + 决策器 + 台账 | 第 1 周 |
| 观察模式 | 仅开启检测与 L0 告警，校准阈值 | 第 2 周 |
| 自动恢复灰度 | 白名单 1~2 个项目放开 L1，再放开 L2 | 第 3 周 |
| 全量 | 视数据放开，保留熔断 | 按需 |

**回滚**：关闭 `BKAPP_STUCK_GOVERNANCE_ENABLED`（或仅关 `BKAPP_STUCK_AUTO_RECOVERY_ENABLED`）并重启服务即可，无 DB 结构回滚风险（新表独立、不影响存量表）。

---

## 7. 与方案A（三期）的关系

- **短期**：方案B 先行止血（本次排期内可上线）。
- **中期**：三期灰度完成后，方案B 的检测器保留为"无动静兜底扫描"（对应三期 24 小时档之外的第二道保险），自动恢复动作整体关闭，避免与三期重放冲突。
- **冲突规避**：三期开启后，通过配置 `BKAPP_STUCK_AUTO_RECOVERY_ENABLED=false` 关闭本方案的恢复动作，仅保留通知；同一任务的案例台账在三期与本方案间通过 task_id 互链。

---

## 8. 已知局限（与三期的差距，如实声明）

1. **发现慢**：最快 30 分钟（任务级）/ 60 分钟（节点级），远不及三期 6 分钟。
2. **类型粗**：无法区分 S1~S6，无法推导"丢的那条消息"，只能走任务级恢复入口。
3. **防重复依赖既有幂等**：无预期状态令牌，对"消息迟到"场景的防护弱于三期门禁。
4. **人工操作后的消息丢失**（重试/继续后丢消息）同样依赖无动静兜底，识别能力与三期一致（三期也不覆盖）。

---

## 9. 验收标准

- [ ] 消息丢失导致的卡住，30 分钟内被发现并告警
- [ ] 白名单项目自动恢复成功率 > 80%，无误恢复导致的重复副作用
- [ ] 熔断机制可用：大面积故障时自动暂停恢复并告警
- [ ] 全流程留痕：案例、证据、恢复动作、结果可追溯
- [ ] 所有开关默认关闭，关闭后行为与上线前完全一致

---

## 10. 参考

- 三期方案（方案A）：[./README.md](./README.md)
- 三期机制详解：`owner/需求/三期卡住治理做了什么.md`
- 事故复盘输入：2026-09-24 RabbitMQ 连接失效事故
