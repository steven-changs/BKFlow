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
