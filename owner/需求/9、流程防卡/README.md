# 流程防卡功能需求与技术方案

## 📋 需求背景

### 问题描述

在 BKFlow 标准运维系统中，流程执行依赖消息驱动机制（通过 RabbitMQ/Redis + Celery）在节点间传递执行指令。当消息在传输过程中丢失时，会导致流程**永久卡住**：

- **表象**：页面显示"执行中"，但实际上流程已经停止推进
- **影响**：用户无法判断流程是正常等待还是已经卡住
- **后果**：需要人工介入排查，严重影响用户体验和运维效率

### 真实案例

**2026-09-24 事故**：
- 17:07 - RabbitMQ 连接失效，2秒内 21 条消息丢失
- 次日 02:37 - 仍有 17 个任务卡住，持续 9+ 小时
- 影响：用户完全无感知，需要人工逐个恢复

### 业界方案（三期卡住治理）

bamboo-engine 团队已经在三期提供了完整的卡住治理方案，包括：
- P3-1：检测全覆盖（6分钟发现卡住）
- P3-2：防重复检查（消息带身份证，防止重复执行）
- P3-3：人工重放机制（一键重放丢失的消息）
- P3-4：自动重放灰度（自动恢复卡住的流程）

**详细文档**：`owner/需求/三期卡住治理做了什么.md`

---

## 🎯 需求目标

### 核心目标

实现 BKFlow 对三期卡住治理方案的完整支持，让流程卡住问题从"9小时无人知晓"变成"6分钟自动恢复"。

### 具体目标

1. **快速发现**：6分钟内发现消息丢失导致的卡住
2. **自动恢复**：支持自动重放丢失的消息
3. **安全可靠**：防止消息重复执行导致的副作用
4. **可观测性**：提供卡住检测和恢复的完整记录
5. **灰度可控**：支持按项目、按类型分阶段开启

---

## 📊 需求范围

### 阶段1：基础设施准备（本需求）

#### 1.1 升级依赖版本
- 升级 bamboo-pipeline 到 3.24.21+
- 验证三期功能在 BKFlow 环境可用

#### 1.2 配置管理
- 添加三期相关配置项到环境变量
- 提供配置开关的管理界面

#### 1.3 监控告警
- 接入三期提供的监控指标
- 配置卡住检测和恢复的告警

### 阶段2：前端控制台支持（后续需求）

#### 2.1 任务诊断页
- 展示任务卡住的检测结果
- 提供证据包下载

#### 2.2 重放操作界面
- 预览重放操作
- 一键执行重放
- 查看重放记录

#### 2.3 配置管理界面
- 自动重放白名单管理
- 开关配置管理

### 阶段3：灰度上线（后续需求）

#### 3.1 观察模式
- 只检测，不重放
- 收集监控数据

#### 3.2 人工重放
- 超管可手动重放
- 记录重放结果

#### 3.3 自动重放灰度
- 按项目白名单开启
- 按丢失类型分批开启

---

## 🏗️ 技术方案

### 方案概述

BKFlow 作为 bamboo-engine 的上层应用，三期功能主要在引擎层实现，BKFlow 需要：
1. 升级到支持三期的 bamboo-pipeline 版本
2. 配置开启三期功能
3. 提供前端控制台界面支持三期操作

### 架构图

```
┌─────────────────────────────────────────────────┐
│                BKFlow 前端                       │
│  ┌──────────────┐  ┌──────────────┐            │
│  │ 任务诊断页面  │  │ 重放操作界面  │            │
│  └──────────────┘  └──────────────┘            │
└────────────────┬────────────────────────────────┘
                 │ HTTP API
┌────────────────▼────────────────────────────────┐
│              BKFlow 后端                         │
│  ┌──────────────┐  ┌──────────────┐            │
│  │ 诊断API      │  │ 重放API      │            │
│  └──────────────┘  └──────────────┘            │
└────────────────┬────────────────────────────────┘
                 │ 调用
┌────────────────▼────────────────────────────────┐
│           bamboo-engine 3.24.21+                │
│  ┌──────────────────────────────────────┐      │
│  │ P3-1: 检测全覆盖                      │      │
│  │  - 回调扫描（每30秒）                 │      │
│  │  - 丢失类型扫描（每1分钟）            │      │
│  │  - 无动静扫描（每10分钟）             │      │
│  └──────────────────────────────────────┘      │
│  ┌──────────────────────────────────────┐      │
│  │ P3-2: 防重复检查                      │      │
│  │  - 消息带预期状态                     │      │
│  │  - 入口验证令牌                       │      │
│  └──────────────────────────────────────┘      │
│  ┌──────────────────────────────────────┐      │
│  │ P3-3: 重放记录                        │      │
│  │  - 推导丢失消息                       │      │
│  │  - 发送重放消息                       │      │
│  │  - 回查恢复结果                       │      │
│  └──────────────────────────────────────┘      │
│  ┌──────────────────────────────────────┐      │
│  │ P3-4: 自动重放灰度                    │      │
│  │  - 按类型白名单                       │      │
│  │  - 按项目白名单                       │      │
│  │  - 限次+熔断                          │      │
│  └──────────────────────────────────────┘      │
└─────────────────────────────────────────────────┘
```

---

## 📦 详细方案

### 1. 依赖升级

#### 1.1 升级 bamboo-pipeline

**当前版本**：需要检查 `requirements.txt`

**目标版本**：`bamboo-pipeline>=3.24.21`

**升级步骤**：
```bash
# 1. 更新 requirements.txt
bamboo-pipeline==3.24.21

# 2. 安装新版本
pip install -r requirements.txt

# 3. 数据库迁移（如果有新表）
python manage.py migrate

# 4. 重启服务
```

**风险评估**：
- ✅ 三期功能默认关闭，不影响现有流程
- ⚠️ 需要验证与 BKFlow 现有功能的兼容性
- ⚠️ 建议在 stag 环境先验证

#### 1.2 依赖检查

需要确认以下依赖：
- `celery>=5.0` - 支持 gevent 并发
- `redis>=3.5` - 作为消息队列
- `django>=3.2` - 框架版本

---

### 2. 配置管理

#### 2.1 环境变量配置

在 `config/default.py` 或 `.env` 中添加：

```python
# ==================== 三期卡住治理配置 ====================

# ---------- P3-1: 检测配置 ----------
# 回调扫描开关（每30秒扫描一次回调是否被处理）
BKAPP_DIAGNOSTICS_CALLBACK_SCAN_ENABLED = env.bool(
    "BKAPP_DIAGNOSTICS_CALLBACK_SCAN_ENABLED", 
    default=False
)

# 形态快检开关（每1分钟扫描一次6分钟和30分钟无动静的流程）
BKAPP_DIAGNOSTICS_SIGNATURE_SCAN_ENABLED = env.bool(
    "BKAPP_DIAGNOSTICS_SIGNATURE_SCAN_ENABLED",
    default=False
)

# 静默窗口扫描开关（每10分钟扫描一次1小时和24小时无动静的流程）
BKAPP_DIAGNOSTICS_WINDOW_SCAN_ENABLED = env.bool(
    "BKAPP_DIAGNOSTICS_WINDOW_SCAN_ENABLED",
    default=False
)

# ---------- P3-2: 防重复检查（门禁）配置 ----------
# 发送消息时带上预期状态（令牌）
BKAPP_PIPELINE_FENCE_EMIT_ENABLED = env.bool(
    "BKAPP_PIPELINE_FENCE_EMIT_ENABLED",
    default=False
)

# 开始拦截不符合预期状态的消息
BKAPP_PIPELINE_FENCE_ENFORCE = env.bool(
    "BKAPP_PIPELINE_FENCE_ENFORCE",
    default=False
)

# ---------- P3-3 & P3-4: 重放配置 ----------
# 重放功能开关（preview=只预览, apply=执行重放）
BKAPP_DIAGNOSTICS_RECOVERY_MODE = env.str(
    "BKAPP_DIAGNOSTICS_RECOVERY_MODE",
    default="disabled"  # disabled | preview | apply
)

# 是否允许在控制台手动重放
BKAPP_DIAGNOSTICS_APPLY_ENABLED = env.bool(
    "BKAPP_DIAGNOSTICS_APPLY_ENABLED",
    default=False
)

# 自动重放的丢失类型白名单（逗号分隔）
BKAPP_DIAGNOSTICS_AUTO_REPLAY_TYPES = env.list(
    "BKAPP_DIAGNOSTICS_AUTO_REPLAY_TYPES",
    default=[]  # 例如: ["S1", "S4", "S5", "S6"]
)

# 自动重放的项目白名单（逗号分隔的项目ID）
BKAPP_DIAGNOSTICS_RECOVERY_PROJECT_IDS = env.list(
    "BKAPP_DIAGNOSTICS_RECOVERY_PROJECT_IDS",
    default=[]  # 例如: [1, 2, 3]
)

# 每轮自动重放的最大数量
BKAPP_DIAGNOSTICS_AUTO_REPLAY_LIMIT = env.int(
    "BKAPP_DIAGNOSTICS_AUTO_REPLAY_LIMIT",
    default=20
)

# 熔断阈值：5分钟内新增案例超过此值则暂停自动重放
BKAPP_DIAGNOSTICS_BREAKER_THRESHOLD = env.int(
    "BKAPP_DIAGNOSTICS_BREAKER_THRESHOLD",
    default=50
)
```

#### 2.2 配置说明文档

创建 `docs/ops/flow_anti_stuck_configuration.md`，说明：
- 每个配置项的含义
- 分阶段开启的顺序
- 回滚步骤
- 监控指标

---

### 3. 数据库变更

三期功能在 bamboo-engine 中已经实现了数据表，BKFlow 升级后需要执行迁移：

**预期新增表**（在 bamboo-engine 中）：
- `diagnostic_case` - 诊断案例表
- `diagnostic_recovery` - 重放记录表
- `diagnostic_scanner_cursor` - 扫描器水位表

**BKFlow 侧无需新增表**，但需要：
1. 执行 Django 迁移
2. 验证表结构正确
3. 配置表索引（如果需要）

---

### 4. 监控告警

#### 4.1 监控指标

三期提供的 Prometheus 指标：

```python
# 检测相关
diagnostics_case_total           # 登记的案例总数（按类型分组）
diagnostics_scan_duration        # 扫描耗时
diagnostics_scan_error_total     # 扫描错误次数

# 门禁相关
engine_fence_drop_total          # 拦截的重复消息数

# 重放相关
diagnostics_recovery_total       # 重放总数（按结果分组）
diagnostics_recovery_duration    # 重放操作耗时
diagnostics_breaker_triggered    # 熔断触发次数
```

#### 4.2 告警规则

**告警1：短时间内大量卡住**
```yaml
alert: FlowStuckBurst
expr: rate(diagnostics_case_total[5m]) > 10
severity: critical
message: "5分钟内新增卡住案例超过50个，可能是消息队列故障"
```

**告警2：自动重放熔断**
```yaml
alert: AutoReplayBreakerTriggered
expr: diagnostics_breaker_triggered > 0
severity: warning
message: "自动重放已熔断，请检查是否有大面积故障"
```

**告警3：重放失败率高**
```yaml
alert: HighReplayFailureRate
expr: |
  rate(diagnostics_recovery_total{result="ineffective"}[10m]) / 
  rate(diagnostics_recovery_total[10m]) > 0.3
severity: warning
message: "重放失败率超过30%，请检查重放逻辑"
```

#### 4.3 日志配置

确保三期的关键日志被记录：

```python
# config/default.py

LOGGING = {
    'loggers': {
        'bamboo_engine.eri.diagnostics': {
            'level': 'INFO',
            'handlers': ['diagnostics_file'],
        },
        'bamboo_engine.eri.recovery': {
            'level': 'INFO',
            'handlers': ['recovery_file'],
        },
    },
    'handlers': {
        'diagnostics_file': {
            'level': 'INFO',
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': 'logs/diagnostics.log',
            'maxBytes': 100 * 1024 * 1024,  # 100MB
            'backupCount': 10,
        },
        'recovery_file': {
            'level': 'INFO',
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': 'logs/recovery.log',
            'maxBytes': 100 * 1024 * 1024,
            'backupCount': 10,
        },
    },
}
```

---

### 5. 后端 API 开发

#### 5.1 诊断案例 API

**获取任务的诊断案例列表**

```python
# bkflow/task/views.py

@api_view(['GET'])
def get_task_diagnostic_cases(request, task_id):
    """
    获取任务的诊断案例列表
    
    Query Parameters:
    - status: 案例状态（open/closed）
    - signature: 丢失类型（S1/S2/S3/S4/S5/S6）
    """
    from bamboo_engine.eri.diagnostics import DiagnosticCase
    
    task = Task.objects.get(id=task_id)
    
    # 查询诊断案例
    cases = DiagnosticCase.objects.filter(
        root_pipeline_id=task.pipeline_instance.instance_id
    )
    
    # 过滤条件
    status = request.GET.get('status')
    if status:
        cases = cases.filter(status=status)
    
    signature = request.GET.get('signature')
    if signature:
        cases = cases.filter(signature=signature)
    
    # 序列化返回
    return Response({
        'result': True,
        'data': {
            'cases': [
                {
                    'id': case.id,
                    'signature': case.signature,  # S1/S2/S3/S4/S5/S6
                    'process_id': case.process_id,
                    'node_id': case.node_id,
                    'status': case.status,  # open/closed
                    'detected_at': case.detected_at,
                    'evidence': case.evidence,  # 证据包
                }
                for case in cases
            ]
        }
    })
```

**获取案例详情**

```python
@api_view(['GET'])
def get_diagnostic_case_detail(request, case_id):
    """获取诊断案例详情，包括证据包"""
    from bamboo_engine.eri.diagnostics import DiagnosticCase
    
    case = DiagnosticCase.objects.get(id=case_id)
    
    return Response({
        'result': True,
        'data': {
            'case': {
                'id': case.id,
                'signature': case.signature,
                'signature_display': get_signature_display(case.signature),
                'process_id': case.process_id,
                'node_id': case.node_id,
                'status': case.status,
                'detected_at': case.detected_at,
                'closed_at': case.closed_at,
                'evidence': case.evidence,  # JSON 格式的证据包
                'recoveries': [
                    {
                        'id': recovery.id,
                        'result': recovery.result,
                        'dispatched_at': recovery.dispatched_at,
                        'settled_at': recovery.settled_at,
                    }
                    for recovery in case.recoveries.all()
                ]
            }
        }
    })


def get_signature_display(signature):
    """获取丢失类型的中文说明"""
    SIGNATURE_MAP = {
        'S1': '节点完成后，执行下一个节点',
        'S2': '轮询节点开始后的第一次轮询',
        'S3': '轮询节点之后的每次轮询',
        'S4': '外部回调落库后，处理回调的消息',
        'S5': '并行分支都结束后，唤醒主干',
        'S6': '并行网关分出分支后，启动分支',
    }
    return SIGNATURE_MAP.get(signature, signature)
```

#### 5.2 重放操作 API

**预览重放**

```python
@api_view(['POST'])
@require_superuser  # 只有超管可以操作
def preview_replay(request, case_id):
    """
    预览重放操作（不实际发送消息）
    """
    from bamboo_engine.eri.recovery import preview_recovery
    
    case = DiagnosticCase.objects.get(id=case_id)
    
    # 调用引擎的预览功能
    result = preview_recovery(case_id)
    
    return Response({
        'result': True,
        'data': {
            'can_replay': result['can_replay'],
            'block_reason': result.get('block_reason'),  # 如果不能重放，原因是什么
            'message_preview': result.get('message'),    # 预览要发送的消息
        }
    })
```

**执行重放**

```python
@api_view(['POST'])
@require_superuser
def execute_replay(request, case_id):
    """
    执行重放操作
    
    Request Body:
    {
        "confirm": true,  // 用户确认
        "force": false    // 是否强制重放（即使没有带预期状态）
    }
    """
    from bamboo_engine.eri.recovery import apply_recovery
    
    confirm = request.data.get('confirm', False)
    if not confirm:
        return Response({
            'result': False,
            'message': '请确认后再执行重放操作'
        })
    
    case = DiagnosticCase.objects.get(id=case_id)
    force = request.data.get('force', False)
    
    # 调用引擎的重放功能
    result = apply_recovery(case_id, force=force)
    
    # 记录审计日志
    log_audit(
        user=request.user,
        action='replay_message',
        case_id=case_id,
        force=force,
        result=result
    )
    
    return Response({
        'result': True,
        'data': {
            'recovery_id': result['recovery_id'],
            'status': result['status'],  # dispatched/blocked
        }
    })
```

**查询重放记录**

```python
@api_view(['GET'])
def get_recovery_records(request, case_id):
    """获取案例的重放记录列表"""
    from bamboo_engine.eri.diagnostics import DiagnosticRecovery
    
    records = DiagnosticRecovery.objects.filter(
        case_id=case_id
    ).order_by('-dispatched_at')
    
    return Response({
        'result': True,
        'data': {
            'records': [
                {
                    'id': record.id,
                    'result': record.result,  # previewed/blocked/dispatched/applied/...
                    'result_display': get_recovery_result_display(record.result),
                    'dispatched_at': record.dispatched_at,
                    'settled_at': record.settled_at,
                    'operator': record.operator,  # 操作人（自动/手动）
                }
                for record in records
            ]
        }
    })


def get_recovery_result_display(result):
    """获取重放结果的中文说明"""
    RESULT_MAP = {
        'previewed': '已预演',
        'blocked': '已阻断',
        'dispatched': '已派发',
        'applied': '已生效',
        'obsolete': '已过时',
        'ineffective': '未生效',
        'manual_required': '需人工',
    }
    return RESULT_MAP.get(result, result)
```

#### 5.3 配置管理 API

**获取配置**

```python
@api_view(['GET'])
@require_superuser
def get_anti_stuck_config(request):
    """获取流程防卡配置"""
    from django.conf import settings
    
    return Response({
        'result': True,
        'data': {
            'detection': {
                'callback_scan_enabled': settings.BKAPP_DIAGNOSTICS_CALLBACK_SCAN_ENABLED,
                'signature_scan_enabled': settings.BKAPP_DIAGNOSTICS_SIGNATURE_SCAN_ENABLED,
                'window_scan_enabled': settings.BKAPP_DIAGNOSTICS_WINDOW_SCAN_ENABLED,
            },
            'fence': {
                'emit_enabled': settings.BKAPP_PIPELINE_FENCE_EMIT_ENABLED,
                'enforce': settings.BKAPP_PIPELINE_FENCE_ENFORCE,
            },
            'recovery': {
                'mode': settings.BKAPP_DIAGNOSTICS_RECOVERY_MODE,
                'apply_enabled': settings.BKAPP_DIAGNOSTICS_APPLY_ENABLED,
                'auto_replay_types': settings.BKAPP_DIAGNOSTICS_AUTO_REPLAY_TYPES,
                'project_ids': settings.BKAPP_DIAGNOSTICS_RECOVERY_PROJECT_IDS,
                'limit': settings.BKAPP_DIAGNOSTICS_AUTO_REPLAY_LIMIT,
                'breaker_threshold': settings.BKAPP_DIAGNOSTICS_BREAKER_THRESHOLD,
            }
        }
    })
```

**更新配置**

```python
@api_view(['POST'])
@require_superuser
def update_anti_stuck_config(request):
    """
    更新流程防卡配置（动态配置，存储在数据库）
    
    注意：部分配置需要重启服务才能生效（如检测开关）
    """
    from bkflow.system_config.models import SystemConfig
    
    config_data = request.data
    
    # 保存到数据库
    SystemConfig.objects.update_or_create(
        key='anti_stuck_config',
        defaults={'value': config_data}
    )
    
    # 记录审计日志
    log_audit(
        user=request.user,
        action='update_anti_stuck_config',
        config=config_data
    )
    
    return Response({
        'result': True,
        'message': '配置已更新（部分配置需要重启服务生效）'
    })
```

---

### 6. 前端界面（后续开发）

#### 6.1 任务详情页新增诊断标签

在任务详情页添加"诊断"标签页，展示：
- 卡住检测结果
- 丢失类型说明
- 证据包详情
- 重放操作按钮

#### 6.2 重放操作确认弹窗

点击"重放"按钮时，弹窗确认：
```
┌──────────────────────────────────────┐
│  确认重放消息                          │
├──────────────────────────────────────┤
│  丢失类型：S1（节点完成后的执行消息）   │
│  节点：node_abc                       │
│  将要重放的消息：执行节点 node_def     │
│                                       │
│  ⚠️ 注意事项：                        │
│  - 此消息不带预期状态，可能重复执行    │
│  - 建议先检查节点是否已经执行         │
│                                       │
│  [取消]  [预览]  [确认重放]            │
└──────────────────────────────────────┘
```

#### 6.3 配置管理页面

在"管理员设置"中添加"流程防卡配置"页面：

```
┌────────────────────────────────────────────────┐
│  流程防卡配置                                   │
├────────────────────────────────────────────────┤
│  检测配置                                       │
│  □ 回调扫描（每30秒）                           │
│  □ 丢失类型扫描（每1分钟）                      │
│  □ 无动静扫描（每10分钟）                       │
│                                                │
│  防重复检查                                     │
│  □ 消息带预期状态（EMIT）                       │
│  □ 开始拦截（ENFORCE）                          │
│    ⚠️ 需要先开启EMIT并观察1-2周                 │
│                                                │
│  重放配置                                       │
│  模式：[disabled ▼]                            │
│       - disabled：禁用                         │
│       - preview：只预览                        │
│       - apply：执行重放                        │
│                                                │
│  □ 允许手动重放                                 │
│                                                │
│  自动重放白名单                                 │
│  丢失类型：[S1] [S4] [S5] [S6]                 │
│  项目列表：[添加项目]                           │
│    - 项目1 (ID: 123) [移除]                    │
│    - 项目2 (ID: 456) [移除]                    │
│                                                │
│  [保存配置]                                     │
└────────────────────────────────────────────────┘
```

---

### 7. 测试方案

#### 7.1 单元测试

测试三期功能在 BKFlow 中的集成：

```python
# tests/engine/test_anti_stuck.py

class TestAntiStuckIntegration(TestCase):
    """测试流程防卡功能集成"""
    
    def test_message_loss_detection(self):
        """测试消息丢失检测"""
        # 1. 创建一个流程
        # 2. 模拟消息丢失
        # 3. 触发检测任务
        # 4. 验证检测到卡住
        pass
    
    def test_replay_with_fence(self):
        """测试带预期状态的重放"""
        # 1. 创建流程并卡住
        # 2. 启用 FENCE
        # 3. 执行重放
        # 4. 验证只执行一次
        pass
    
    def test_auto_replay_whitelist(self):
        """测试自动重放白名单"""
        # 1. 配置白名单
        # 2. 创建多个卡住的流程
        # 3. 触发自动重放
        # 4. 验证只重放白名单内的
        pass
```

#### 7.2 集成测试

在测试环境模拟真实场景：

**场景1：消息丢失导致卡住**
```
1. 创建流程：节点1 → 节点2 → 节点3
2. 节点1 执行完成
3. 手动停止 Celery Worker 2秒（模拟消息丢失）
4. 恢复 Celery Worker
5. 等待 6 分钟
6. 验证：检测到 S1 类型卡住
7. 执行重放
8. 验证：流程继续执行
```

**场景2：重放防重复**
```
1. 创建流程并卡住
2. 开启 FENCE
3. 同时发送两条重放消息
4. 验证：只有一条生效
```

**场景3：自动重放灰度**
```
1. 配置白名单：项目1、类型S1
2. 创建多个卡住：
   - 项目1 S1 类型
   - 项目1 S2 类型
   - 项目2 S1 类型
3. 触发自动重放
4. 验证：只有项目1的S1被重放
```

#### 7.3 压力测试

**测试1：大量卡住的处理能力**
```
1. 创建 1000 个流程
2. 同时触发卡住
3. 验证：检测和重放能否在合理时间内完成
```

**测试2：熔断机制**
```
1. 5分钟内制造 60 个卡住案例
2. 验证：自动重放熔断触发
3. 验证：告警正常发送
```

---

### 8. 分阶段上线计划

#### 阶段0：准备阶段（1周）
- [x] 升级 bamboo-pipeline 到 3.24.21
- [ ] 添加配置项
- [ ] 部署到 stag 环境
- [ ] 验证功能可用

#### 阶段1：观察模式（2周）
- [ ] 开启检测（CALLBACK + SIGNATURE + WINDOW）
- [ ] 关闭重放（RECOVERY_MODE=disabled）
- [ ] 收集监控数据
- [ ] 分析卡住情况

#### 阶段2：门禁观察（2周）
- [ ] 开启 FENCE_EMIT
- [ ] 关闭 FENCE_ENFORCE
- [ ] 观察日志中的"本应拦截"记录
- [ ] 验证没有误判

#### 阶段3：开始拦截（1周）
- [ ] 开启 FENCE_ENFORCE
- [ ] 监控拦截数量
- [ ] 验证没有新的卡住

#### 阶段4：人工重放（2周）
- [ ] 开启 APPLY_ENABLED
- [ ] 超管可手动重放
- [ ] 积累重放经验

#### 阶段5：自动重放灰度（4周）
- 第1周：项目白名单1-2个，类型S1/S4/S5/S6
- 第2周：扩大项目白名单到5-10个
- 第3周：增加轮询类型S2/S3
- 第4周：全量开启

---

## 📝 运维文档

### 配置开启顺序

```mermaid
graph TD
    A[阶段0: 全关闭] --> B[阶段1: 开检测]
    B --> C[阶段2: 开EMIT观察]
    C --> D[阶段3: 开ENFORCE拦截]
    D --> E[阶段4: 开人工重放]
    E --> F[阶段5: 开自动重放灰度]
    
    B -.观察2周.-> C
    C -.观察2周.-> D
    D -.观察1周.-> E
    E -.观察2周.-> F
    F -.分4周灰度.-> G[完成]
```

### 回滚步骤

**紧急回滚（出现问题时）**：
```bash
# 1. 立即关闭自动重放
BKAPP_DIAGNOSTICS_RECOVERY_MODE=disabled

# 2. 关闭拦截
BKAPP_PIPELINE_FENCE_ENFORCE=false

# 3. 重启服务
supervisorctl restart bkflow-engine
```

**完整回滚**：
```bash
# 1. 关闭所有开关
BKAPP_DIAGNOSTICS_CALLBACK_SCAN_ENABLED=false
BKAPP_DIAGNOSTICS_SIGNATURE_SCAN_ENABLED=false
BKAPP_DIAGNOSTICS_WINDOW_SCAN_ENABLED=false
BKAPP_PIPELINE_FENCE_EMIT_ENABLED=false
BKAPP_PIPELINE_FENCE_ENFORCE=false
BKAPP_DIAGNOSTICS_RECOVERY_MODE=disabled
BKAPP_DIAGNOSTICS_APPLY_ENABLED=false

# 2. 清空白名单
BKAPP_DIAGNOSTICS_AUTO_REPLAY_TYPES=
BKAPP_DIAGNOSTICS_RECOVERY_PROJECT_IDS=

# 3. 重启服务
supervisorctl restart bkflow-engine
supervisorctl restart bkflow-celery-worker
supervisorctl restart bkflow-celery-beat
```

### 常见问题排查

**问题1：检测不到卡住**
- 检查：检测开关是否开启
- 检查：Celery Beat 是否正常运行
- 检查：日志中是否有扫描记录

**问题2：重放不生效**
- 检查：RECOVERY_MODE 是否为 apply
- 检查：是否在白名单内
- 检查：是否触发熔断
- 检查：日志中的重放记录

**问题3：误拦截正常消息**
- 检查：FENCE_ENFORCE 是否过早开启
- 检查：是否有人工操作（跳过、重试）
- 检查：日志中的拦截记录

---

## 🔗 相关文档

- **三期卡住治理详解**：`owner/需求/三期卡住治理做了什么.md`
- **不烧心版说明**：`owner/需求/三期卡住治理做了什么-不烧心版.md`
- **bamboo-engine 文档**：https://github.com/TencentBlueKing/bamboo-engine
- **运维说明**：`docs/zh_hans/ops/stuck_governance_phase2_operation.md`（待创建）

---

## ✅ 验收标准

### 功能验收

- [ ] 能够检测到 6 种类型的消息丢失
- [ ] 检测延迟不超过 6 分钟（S1类型）
- [ ] 重放成功率 > 95%
- [ ] 防重复检查无误判
- [ ] 自动重放灰度可控

### 性能验收

- [ ] 检测任务执行时间 < 10秒/轮
- [ ] 重放操作响应时间 < 2秒
- [ ] 1000个并发流程，检测和重放正常

### 稳定性验收

- [ ] 三期功能异常不影响流程正常执行
- [ ] 熔断机制正常工作
- [ ] 回滚流程可用

---

## 📅 排期

| 阶段 | 时间 | 负责人 | 状态 |
|------|------|--------|------|
| 需求评审 | 2026-10-10 | - | ✅ |
| 技术方案评审 | 2026-10-11 | - | 待定 |
| 依赖升级 | 2026-10-14 ~ 2026-10-18 | - | 待定 |
| 后端 API 开发 | 2026-10-21 ~ 2026-10-25 | - | 待定 |
| 前端界面开发 | 2026-10-28 ~ 2026-11-08 | - | 待定 |
| 联调测试 | 2026-11-11 ~ 2026-11-15 | - | 待定 |
| stag 部署 | 2026-11-18 | - | 待定 |
| 灰度上线 | 2026-11-21 ~ 2026-12-13 | - | 待定 |

**总计**：约 9 周

---

## 📞 联系方式

- **需求负责人**：待定
- **技术负责人**：待定
- **测试负责人**：待定

---

**文档版本**：v1.0  
**创建日期**：2026-10-10  
**最后更新**：2026-10-10
