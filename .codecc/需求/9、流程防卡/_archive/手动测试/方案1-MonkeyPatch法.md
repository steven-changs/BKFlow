# 方案1：Monkey Patch 法（首选方案）⭐⭐⭐⭐⭐

## 📋 方案概述

**核心思想**：通过 Python 的 Monkey Patch 技术，在不修改第三方包代码的情况下，在消息发送前注入调试逻辑，模拟真实的消息丢失场景。

**适用场景**：
- ✅ 测试 S1（执行消息丢失）
- ✅ 测试 S5（父流程唤醒消息丢失）
- ✅ 测试 S6（子流程启动消息丢失）

## 🎯 方案优势

| 优势 | 说明 |
|------|------|
| **不修改第三方包** | 使用 Monkey Patch，bamboo-engine 包保持原样 |
| **真实场景模拟** | 真实的流程执行 + 真实的消息丢失 |
| **完全可控** | 通过环境变量控制，随时开启/关闭 |
| **易于维护** | 升级 bamboo-engine 不受影响 |
| **可自动化** | 可以集成到自动化测试中 |

## 🔍 技术原理

### 消息发送的关键代码位置

```python
# bamboo_engine/engine.py (Line 1258-1266)

def execute(self, process_id, node_id, ...):
    while True:
        # ... 节点执行逻辑 ...
        
        # 🟢 节点执行完成
        execute_result = handler.execute(...)
        
        # 🟢 节点状态变为 FINISHED
        self.runtime.node_finish(root_pipeline_id, node_id)
        
        # 🔴 关键位置：准备发送下一个节点的执行消息
        if execute_result.dispatch_processes:
            for d in execute_result.dispatch_processes:
                self.runtime.execute(  # ← 发送执行消息到 Redis 队列
                    process_id=d.process_id,
                    node_id=d.node_id,
                    root_pipeline_id=root_pipeline_id,
                    parent_pipeline_id=parent_pipeline_id,
                )
```

### Monkey Patch 的工作原理

```python
# 原理示意
原始流程:
  节点执行 → node_finish() → runtime.execute() → 发送消息到 Redis

Monkey Patch 后:
  节点执行 → node_finish() → 【拦截】 → 等待30秒（期间重启Worker）→ 发送消息（失败）
                                ↓
                            Worker已死
                                ↓
                          消息永远不会发送
                                ↓
                            S1 卡住成功！
```

## 🛠️ 实现步骤

### 步骤1：创建 Monkey Patch 代码

创建文件：`D:\program\project\BAK1\BKFlow\debug_patches\break_before_dispatch.py`

```python
"""
三期防卡测试 - 消息发送前断点补丁
使用 Monkey Patch 在消息发送前注入调试逻辑，模拟真实的消息丢失场景

使用方法：
    1. 设置环境变量：
       $env:BKFLOW_ENABLE_DEBUG_PATCHES = "1"
       $env:BKFLOW_DEBUG_BREAK_BEFORE_DISPATCH = "1"
    
    2. 启动 Celery Worker
    
    3. 创建并执行测试流程
    
    4. 看到日志提示后，立即重启 Worker
    
    5. 等待 6 分钟，检查三期检测结果

版本: v1.0
创建日期: 2024-12-19
"""

import os
import time
import logging
from typing import Optional

logger = logging.getLogger("celery")

# 全局标志：是否已应用补丁
_patch_applied = False


def apply_patch():
    """
    应用 Monkey Patch：拦截 runtime.execute() 方法
    
    在消息发送前注入调试逻辑，允许测试人员在此时重启 Worker，
    模拟真实的消息丢失场景。
    """
    global _patch_applied
    
    if _patch_applied:
        logger.info("✅ Debug patch already applied")
        return
    
    try:
        from bamboo_engine.engine import Engine
        
        # 保存原始 execute 方法
        _original_execute = Engine.execute
        
        def _patched_execute(
            self,
            process_id: int,
            node_id: str,
            root_pipeline_id: str,
            parent_pipeline_id: str,
            interrupter,
            headers: dict,
        ):
            """
            Patched execute 方法：在消息发送前插入调试钩子
            """
            # 保存原始 runtime.execute 方法
            original_runtime_execute = self.runtime.execute
            
            def _intercepted_runtime_execute(
                process_id: int,
                node_id: str,
                root_pipeline_id: str,
                parent_pipeline_id: str,
                headers: Optional[dict] = None,
            ):
                """
                拦截的 runtime.execute 方法：在真正发送消息前插入调试逻辑
                """
                # 检查是否开启调试模式
                if os.getenv("BKFLOW_DEBUG_BREAK_BEFORE_DISPATCH") == "1":
                    wait_seconds = int(os.getenv("BKFLOW_DEBUG_BREAK_WAIT_SECONDS", "30"))
                    
                    logger.warning("=" * 80)
                    logger.warning("🔴 [DEBUG PATCH] Breaking before dispatch!")
                    logger.warning("=" * 80)
                    logger.warning("")
                    logger.warning("📊 Current State:")
                    logger.warning(f"   - Root Pipeline: {root_pipeline_id}")
                    logger.warning(f"   - Parent Pipeline: {parent_pipeline_id}")
                    logger.warning(f"   - Target Process: {process_id}")
                    logger.warning(f"   - Target Node: {node_id}")
                    logger.warning("")
                    logger.warning("⏸️  Current node should be FINISHED")
                    logger.warning("❌ Next node will NEVER start if you restart Worker now!")
                    logger.warning("")
                    logger.warning(f"⏰ You have {wait_seconds} seconds to restart the Worker:")
                    logger.warning("   1. Press Ctrl+C in the Worker terminal")
                    logger.warning("   2. Wait for Worker to stop")
                    logger.warning("   3. (Optional) Start a new Worker")
                    logger.warning("")
                    logger.warning(f"⏳ Waiting {wait_seconds} seconds...")
                    logger.warning("=" * 80)
                    
                    # 倒计时
                    for remaining in range(wait_seconds, 0, -5):
                        logger.warning(f"⏰ {remaining} seconds remaining...")
                        time.sleep(5)
                    
                    logger.warning("=" * 80)
                    logger.warning("⏭️  Time's up! Attempting to dispatch message...")
                    logger.warning("💡 If Worker was restarted, this message will FAIL to send")
                    logger.warning("=" * 80)
                
                # 调用原始的消息发送方法
                return original_runtime_execute(
                    process_id=process_id,
                    node_id=node_id,
                    root_pipeline_id=root_pipeline_id,
                    parent_pipeline_id=parent_pipeline_id,
                    headers=headers,
                )
            
            # 临时替换 runtime.execute
            self.runtime.execute = _intercepted_runtime_execute
            
            try:
                # 调用原始的 Engine.execute
                return _original_execute(
                    self,
                    process_id,
                    node_id,
                    root_pipeline_id,
                    parent_pipeline_id,
                    interrupter,
                    headers,
                )
            finally:
                # 恢复原始方法
                self.runtime.execute = original_runtime_execute
        
        # 应用 Monkey Patch
        Engine.execute = _patched_execute
        _patch_applied = True
        
        logger.info("=" * 80)
        logger.info("✅ Debug Patch Applied: break_before_dispatch")
        logger.info("=" * 80)
        logger.info("📝 Configuration:")
        logger.info(f"   - BKFLOW_ENABLE_DEBUG_PATCHES: {os.getenv('BKFLOW_ENABLE_DEBUG_PATCHES', 'not set')}")
        logger.info(f"   - BKFLOW_DEBUG_BREAK_BEFORE_DISPATCH: {os.getenv('BKFLOW_DEBUG_BREAK_BEFORE_DISPATCH', 'not set')}")
        logger.info(f"   - BKFLOW_DEBUG_BREAK_WAIT_SECONDS: {os.getenv('BKFLOW_DEBUG_BREAK_WAIT_SECONDS', '30 (default)')}")
        logger.info("=" * 80)
        
    except Exception as e:
        logger.error(f"❌ Failed to apply debug patch: {e}", exc_info=True)


def remove_patch():
    """
    移除 Monkey Patch（暂未实现）
    
    注意：移除补丁需要保存原始方法的引用，当前版本不支持。
    如需停用补丁，请重启 Worker 并关闭环境变量。
    """
    logger.warning("⚠️  Removing patch not supported in current version")
    logger.warning("💡 To disable patch: restart Worker with BKFLOW_ENABLE_DEBUG_PATCHES=0")


# 自动应用补丁（如果环境变量开启）
if os.getenv("BKFLOW_ENABLE_DEBUG_PATCHES") == "1":
    apply_patch()
```

### 步骤2：集成到 Celery 启动

编辑 `D:\program\project\BAK1\BKFlow\celery_app.py`，在文件开头添加：

```python
# celery_app.py
# ... 原有的 import ...

# === 调试补丁：加载 Monkey Patch ===
import os
if os.getenv("BKFLOW_ENABLE_DEBUG_PATCHES") == "1":
    try:
        from debug_patches.break_before_dispatch import apply_patch
        apply_patch()
    except Exception as e:
        import logging
        logger = logging.getLogger(__name__)
        logger.warning(f"Failed to load debug patches: {e}")
# === 调试补丁结束 ===

# ... 原有的代码 ...
```

### 步骤3：创建测试脚本

创建 `D:\program\project\BAK1\BKFlow\owner\需求\9、流程防卡\手动测试\test_s1_with_patch.ps1`

```powershell
# 测试脚本：使用 Monkey Patch 测试 S1 卡住检测

Write-Host "================================================" -ForegroundColor Cyan
Write-Host "三期防卡 - S1 手动测试（Monkey Patch 法）" -ForegroundColor Cyan
Write-Host "================================================" -ForegroundColor Cyan
Write-Host ""

# 步骤1：配置环境变量
Write-Host "步骤1: 配置环境变量" -ForegroundColor Yellow
$env:BKFLOW_ENABLE_DEBUG_PATCHES = "1"
$env:BKFLOW_DEBUG_BREAK_BEFORE_DISPATCH = "1"
$env:BKFLOW_DEBUG_BREAK_WAIT_SECONDS = "30"

Write-Host "✅ 环境变量已设置:" -ForegroundColor Green
Write-Host "   BKFLOW_ENABLE_DEBUG_PATCHES = 1"
Write-Host "   BKFLOW_DEBUG_BREAK_BEFORE_DISPATCH = 1"
Write-Host "   BKFLOW_DEBUG_BREAK_WAIT_SECONDS = 30"
Write-Host ""

# 步骤2：启动 Celery Worker
Write-Host "步骤2: 启动 Celery Worker" -ForegroundColor Yellow
Write-Host "💡 提示: 当看到调试日志提示时，请立即按 Ctrl+C 重启 Worker" -ForegroundColor Cyan
Write-Host ""
Write-Host "按任意键开始启动 Worker..." -ForegroundColor Cyan
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
Write-Host ""

# 启动 Worker
cd D:\program\project\BAK1\BKFlow
& "D:\program\env\bkflow_env\Scripts\celery.exe" -A celery_app worker -l info -P gevent -c 100 --logfile=logs/celery-worker-debug.log
```

### 步骤4：验证脚本

创建 `D:\program\project\BAK1\BKFlow\owner\需求\9、流程防卡\手动测试\verify_s1_detection.py`

```python
"""
验证 S1 检测结果
"""
import os
import sys
import django

# Django 初始化
sys.path.insert(0, 'D:\\program\\project\\BAK1\\BKFlow')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'settings')
django.setup()

from bamboo_engine.eri.models import DiagnosticCase
from django.utils import timezone
from datetime import timedelta


def verify_s1_detection():
    """验证 S1 检测结果"""
    print("=" * 80)
    print("验证 S1 检测结果")
    print("=" * 80)
    print()
    
    # 查询最近 10 分钟的案例
    recent_time = timezone.now() - timedelta(minutes=10)
    cases = DiagnosticCase.objects.filter(
        signature='execute_dispatch_lost',
        detected_at__gte=recent_time
    ).order_by('-detected_at')
    
    if not cases.exists():
        print("❌ 未检测到 S1 案例")
        print()
        print("可能的原因:")
        print("1. 还没到 6 分钟检测阈值（请再等待）")
        print("2. 检测开关未开启（检查环境变量）")
        print("3. Worker 重启时机不对（消息已发送）")
        print()
        return False
    
    print(f"✅ 检测到 {cases.count()} 个 S1 案例:")
    print()
    
    for idx, case in enumerate(cases, 1):
        print(f"案例 {idx}:")
        print(f"  - ID: {case.id}")
        print(f"  - Root Pipeline: {case.root_pipeline_id}")
        print(f"  - Process ID: {case.process_id}")
        print(f"  - Node ID: {case.node_id}")
        print(f"  - 状态: {case.status}")
        print(f"  - 置信度: {case.confidence}")
        print(f"  - 检测时间: {case.detected_at}")
        print(f"  - 证据: {case.evidence}")
        print()
    
    return True


if __name__ == "__main__":
    verify_s1_detection()
```

## 📝 使用步骤

### 完整测试流程

#### 1. 准备环境

```powershell
# 确保服务已启动（除了 Worker）
cd D:\program\project\BAK1\BKFlow
.\scripts\start-interface.ps1   # 启动 Interface (8000)
.\scripts\start-engine.ps1      # 启动 Engine (8001)
.\scripts\start-frontend.ps1    # 启动 Frontend (9007)
# 暂时不启动 Worker
```

#### 2. 配置三期开关

编辑 `.env` 文件，确保三期检测已开启：

```bash
BKAPP_DIAGNOSTICS_CALLBACK_SCAN_ENABLED=1
BKAPP_DIAGNOSTICS_SIGNATURE_SCAN_ENABLED=1
BKAPP_DIAGNOSTICS_WINDOW_SCAN_ENABLED=1
```

#### 3. 启动带补丁的 Worker

```powershell
# 开启调试补丁
$env:BKFLOW_ENABLE_DEBUG_PATCHES = "1"
$env:BKFLOW_DEBUG_BREAK_BEFORE_DISPATCH = "1"
$env:BKFLOW_DEBUG_BREAK_WAIT_SECONDS = "30"

# 启动 Worker
cd D:\program\project\BAK1\BKFlow
& "D:\program\env\bkflow_env\Scripts\celery.exe" -A celery_app worker -l info -P gevent -c 100
```

**预期日志**：
```
✅ Debug Patch Applied: break_before_dispatch
📝 Configuration:
   - BKFLOW_ENABLE_DEBUG_PATCHES: 1
   - BKFLOW_DEBUG_BREAK_BEFORE_DISPATCH: 1
   - BKFLOW_DEBUG_BREAK_WAIT_SECONDS: 30
```

#### 4. 创建测试流程

访问 https://localhost:9007，创建简单流程：

```
开始 → 消息提示1 → 消息提示2 → 消息提示3 → 结束
```

#### 5. 执行流程并观察

点击"执行"按钮，观察 Worker 日志。

**关键日志**：
```
🔴 [DEBUG PATCH] Breaking before dispatch!
================================================================================

📊 Current State:
   - Root Pipeline: nabdeb6cdc963eedaff803aeb56c6579
   - Target Node: n967a5513b533fb5a50c60b2fe4ae6d3
   
⏸️  Current node should be FINISHED
❌ Next node will NEVER start if you restart Worker now!

⏰ You have 30 seconds to restart the Worker
⏳ Waiting 30 seconds...
⏰ 30 seconds remaining...
⏰ 25 seconds remaining...
```

#### 6. 重启 Worker

**看到上述日志后，立即操作**：

```powershell
# 在 Worker 窗口按 Ctrl+C
# 等待 Worker 完全停止

# （可选）重新启动 Worker
$env:BKFLOW_ENABLE_DEBUG_PATCHES = "0"  # 关闭补丁
& "D:\program\env\bkflow_env\Scripts\celery.exe" -A celery_app worker -l info -P gevent -c 100
```

#### 7. 验证卡住状态

访问任务详情页，检查状态：

```
节点1: ✅ 已完成
节点2: ⏸️  未开始（永远不会开始）
任务状态: 🔄 执行中（实际已卡住）
```

#### 8. 等待三期检测

**等待 6-7 分钟**，然后运行验证脚本：

```powershell
python owner/需求/9、流程防卡/手动测试/verify_s1_detection.py
```

**预期输出**：
```
✅ 检测到 1 个 S1 案例:

案例 1:
  - ID: 123
  - 类型: execute_dispatch_lost
  - 置信度: 0.95
  - 状态: open
  - 检测时间: 2024-12-19 10:06:00
```

## 🎛️ 配置选项

### 环境变量说明

| 环境变量 | 默认值 | 说明 |
|---------|-------|------|
| `BKFLOW_ENABLE_DEBUG_PATCHES` | `0` | 是否启用调试补丁（1=启用，0=禁用） |
| `BKFLOW_DEBUG_BREAK_BEFORE_DISPATCH` | `0` | 是否在消息发送前断点（1=启用，0=禁用） |
| `BKFLOW_DEBUG_BREAK_WAIT_SECONDS` | `30` | 等待时间（秒），给你时间重启 Worker |

### 调整等待时间

如果 30 秒不够用：

```powershell
$env:BKFLOW_DEBUG_BREAK_WAIT_SECONDS = "60"  # 改为 60 秒
```

## 🐛 故障排查

### 问题1：补丁未生效

**症状**：启动 Worker 后没有看到 "Debug Patch Applied" 日志

**检查**：
```powershell
# 1. 确认环境变量
echo $env:BKFLOW_ENABLE_DEBUG_PATCHES  # 应该是 "1"

# 2. 确认文件存在
Test-Path "D:\program\project\BAK1\BKFlow\debug_patches\break_before_dispatch.py"

# 3. 确认 celery_app.py 已修改
Select-String -Path "celery_app.py" -Pattern "BKFLOW_ENABLE_DEBUG_PATCHES"
```

### 问题2：未检测到 S1

**症状**：等待 10 分钟后仍未检测到案例

**检查**：
```python
# 1. 确认节点状态
python manage.py shell
>>> from pipeline.eri.models import State
>>> State.objects.filter(node_id='节点ID').values('name', 'archived_time')

# 2. 确认三期配置
>>> from django.conf import settings
>>> settings.PIPELINE_DIAGNOSTICS_SIGNATURE_SCAN_ENABLED

# 3. 手动触发扫描
>>> from pipeline.contrib.diagnostics.signature_scan import scan_signatures
>>> scan_signatures()
```

### 问题3：Worker 重启太慢

**症状**：30 秒内无法完成 Worker 重启

**解决**：
```powershell
# 增加等待时间
$env:BKFLOW_DEBUG_BREAK_WAIT_SECONDS = "60"

# 或者：提前准备好重启命令
# 在另一个终端窗口准备好命令，看到日志后立即执行
```

## 📊 测试记录表

| 测试项 | 时间 | 结果 | 备注 |
|-------|------|------|------|
| 补丁加载 | | ✅/❌ | 是否看到 "Debug Patch Applied" |
| 流程执行 | | ✅/❌ | 节点1是否完成 |
| 调试日志 | | ✅/❌ | 是否看到 "Breaking before dispatch" |
| Worker 重启 | | ✅/❌ | 是否在 30 秒内重启成功 |
| 卡住确认 | | ✅/❌ | 节点2是否永不开始 |
| 检测结果 | | ✅/❌ | 6分钟后是否检测到 S1 |

## 🔗 相关文档

- `方案2-IDE调试器法.md` - 备选方案
- `../自动测试/S1/` - S1 自动化测试脚本
- `../会话上下文-流程防卡测试.md` - 完整测试记录

---

**文档版本**: v1.0  
**创建日期**: 2024-12-19  
**最后更新**: 2024-12-19  
**适用版本**: BKFlow (Python 3.11.15, bamboo-pipeline 3.29.10)
