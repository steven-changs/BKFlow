#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
S3 测试 - callback_dispatch_lost (callback 轮询消息丢失)
场景：等待回调节点，callback Schedule 未创建
"""
import os
import sys
import json
import uuid
from datetime import timedelta

project_root = r'D:\program\project\BAK1\BKFLOW-KMS\BKFlow'
sys.path.insert(0, project_root)

env_file = os.path.join(project_root, '.env')
if os.path.exists(env_file):
    with open(env_file, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                k, v = line.split('=', 1)
                os.environ.setdefault(k.strip(), v.strip())

os.environ['DJANGO_SETTINGS_MODULE'] = 'config.dev'
os.environ['BKFLOW_MODULE_TYPE'] = 'engine'

import django
django.setup()

from pipeline.eri.models import Process, Node, State
from pipeline.contrib.diagnostics.models import DiagnosticCase, DiagnosticScanCursor
from django.utils import timezone

def generate_id(prefix='n'):
    return f"{prefix}{uuid.uuid4().hex}"

def create_s3_test_flow():
    print("=" * 80)
    print("  创建 S3 测试流程 - callback_dispatch_lost")
    print("=" * 80)
    print()

    root_id = generate_id('n')
    start_node_id = generate_id('n')
    callback_node_id = generate_id('n')  # 回调节点
    display_node_id = generate_id('n')
    end_node_id = generate_id('n')

    print(f"生成的 ID:")
    print(f"  Root Pipeline: {root_id}")
    print(f"  Callback Node: {callback_node_id} (回调节点)")
    print()

    now = timezone.now()
    heartbeat_time = now - timedelta(minutes=10)
    archived_time = heartbeat_time + timedelta(seconds=10)

    # 1. 创建 Process
    print("步骤 1: 创建 Process")
    print("-" * 80)

    process = Process.objects.create(
        root_pipeline_id=root_id,
        current_node_id=callback_node_id,
        asleep=True,
        dead=False,
        suspended=False,
        frozen=False,
        priority=100,
        parent_id=-1,
        ack_num=0,
        need_ack=-1,
        destination_id="",
        suspended_by="",
        queue="",
        pipeline_stack="[]"
    )

    Process.objects.filter(id=process.id).update(last_heartbeat=heartbeat_time)
    process.refresh_from_db()

    print(f"✅ Process 创建成功: ID={process.id}")
    print()

    # 2. 创建节点定义
    print("步骤 2: 创建节点定义")
    print("-" * 80)

    Node.objects.create(
        node_id=start_node_id,
        detail=json.dumps({
            "id": start_node_id,
            "type": "EmptyStartEvent",
            "name": "开始",
            "incoming": [],
            "outgoing": [callback_node_id]
        })
    )

    # 回调节点 - 需要等待外部回调
    Node.objects.create(
        node_id=callback_node_id,
        detail=json.dumps({
            "id": callback_node_id,
            "type": "ServiceActivity",
            "name": "回调节点",
            "code": "pause_node",  # 暂停节点也是一种回调节点
            "incoming": [start_node_id],
            "outgoing": [display_node_id],
            "component": {
                "code": "pause_node"
            }
        })
    )
    print(f"✅ 回调节点创建: {callback_node_id}")

    Node.objects.create(
        node_id=display_node_id,
        detail=json.dumps({
            "id": display_node_id,
            "type": "ServiceActivity",
            "name": "消息展示",
            "incoming": [callback_node_id],
            "outgoing": [end_node_id]
        })
    )

    Node.objects.create(
        node_id=end_node_id,
        detail=json.dumps({
            "id": end_node_id,
            "type": "EmptyEndEvent",
            "name": "结束",
            "incoming": [display_node_id],
            "outgoing": []
        })
    )
    print()

    # 3. 创建 State
    print("步骤 3: 创建 State")
    print("-" * 80)

    State.objects.create(
        node_id=root_id,
        name='RUNNING',
        version='',
        loop=1,
        inner_loop=1,
        retry=0,
        skip=False,
        created_time=heartbeat_time,
        started_time=heartbeat_time,
        archived_time=None
    )

    State.objects.create(
        node_id=start_node_id,
        name='FINISHED',
        version='',
        loop=1,
        inner_loop=1,
        retry=0,
        skip=False,
        created_time=heartbeat_time,
        started_time=heartbeat_time,
        archived_time=heartbeat_time + timedelta(seconds=1)
    )

    # 回调节点状态 - RUNNING（等待回调）
    State.objects.create(
        node_id=callback_node_id,
        name='RUNNING',  # 正在运行，等待回调
        version='',
        loop=1,
        inner_loop=1,
        retry=0,
        skip=False,
        created_time=heartbeat_time,
        started_time=heartbeat_time,
        archived_time=None  # 未完成
    )
    print(f"✅ Callback Node State 创建: {callback_node_id} (RUNNING)")
    print("   说明: 节点等待回调，但 callback Schedule 丢失")
    print()

    # 4. 删除扫描游标并触发扫描
    print("步骤 4: 触发扫描")
    print("-" * 80)

    DiagnosticScanCursor.objects.all().delete()

    try:
        from pipeline.contrib.diagnostics.signature_scan import scan_signatures
        result = scan_signatures()
        print(f"✅ 扫描完成")
    except Exception as e:
        print(f"❌ 扫描失败: {e}")
    print()

    # 5. 检查结果
    print("步骤 5: 检查检测结果")
    print("-" * 80)

    cases = DiagnosticCase.objects.filter(
        root_pipeline_id=root_id,
        stuck_type='callback_dispatch_lost'
    ).order_by('-created_at')

    if cases.exists():
        print(f"✅ 检测到 {cases.count()} 个 S3 案例!")
        for case in cases:
            print(f"  Case #{case.id}: {case.message}")
    else:
        print("⚠️  未检测到 S3 案例")
        print("说明: S3 的检测条件可能需要特定的回调配置")

    print()
    print("=" * 80)
    print("  测试总结")
    print("=" * 80)
    print(f"Process ID: {process.id}")
    print(f"Root: {root_id}")
    print(f"Callback Node: {callback_node_id}")
    print()

    return {
        'process_id': process.id,
        'root_id': root_id,
        'callback_node_id': callback_node_id,
        'success': cases.exists()
    }

if __name__ == '__main__':
    try:
        result = create_s3_test_flow()

        report_file = os.path.join(project_root, 'owner', '需求', '4、流程防卡', '自动测试', 'S3', 'S3_Created_Flow_Info.txt')
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write(f"S3 测试流程信息\n")
            f.write(f"=" * 80 + "\n")
            f.write(f"创建时间: {timezone.now()}\n")
            f.write(f"Process ID: {result['process_id']}\n")
            f.write(f"Root: {result['root_id']}\n")
            f.write(f"测试结果: {'成功' if result['success'] else '待确认'}\n")

        print(f"测试信息已保存")
    except Exception as e:
        print(f"错误: {e}")
        import traceback
        traceback.print_exc()
