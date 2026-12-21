#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
S5 测试 - subproc_dispatch_lost (子流程 execute 丢失)
场景：子流程完成，父流程的 execute 未创建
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

def create_s5_test_flow():
    print("=" * 80)
    print("  创建 S5 测试流程 - subproc_dispatch_lost")
    print("=" * 80)
    print()

    # 父流程
    parent_root_id = generate_id('n')
    parent_start_id = generate_id('n')
    subprocess_node_id = generate_id('n')
    parent_display_id = generate_id('n')
    parent_end_id = generate_id('n')

    # 子流程
    child_root_id = generate_id('n')
    child_start_id = generate_id('n')
    child_task_id = generate_id('n')
    child_end_id = generate_id('n')

    print(f"生成的 ID:")
    print(f"  父流程 Root: {parent_root_id}")
    print(f"  子流程节点: {subprocess_node_id}")
    print(f"  子流程 Root: {child_root_id}")
    print()

    now = timezone.now()
    heartbeat_time = now - timedelta(minutes=10)
    archived_time = heartbeat_time + timedelta(seconds=10)

    # 1. 创建父流程 Process
    print("步骤 1: 创建父流程 Process")
    print("-" * 80)

    parent_process = Process.objects.create(
        root_pipeline_id=parent_root_id,
        current_node_id=subprocess_node_id,
        asleep=True,
        dead=False,
        suspended=False,
        frozen=False,
        priority=100,
        parent_id=-1,
        ack_num=0,
        need_ack=1,  # 等待子流程 ACK
        destination_id="",
        suspended_by="",
        queue="",
        pipeline_stack="[]"
    )

    Process.objects.filter(id=parent_process.id).update(last_heartbeat=heartbeat_time)
    parent_process.refresh_from_db()

    print(f"✅ 父流程创建: ID={parent_process.id}")

    # 2. 创建子流程 Process
    print("步骤 2: 创建子流程 Process")
    print("-" * 80)

    child_process = Process.objects.create(
        root_pipeline_id=child_root_id,
        current_node_id=child_end_id,
        asleep=True,
        dead=True,  # 子流程已完成
        suspended=False,
        frozen=False,
        priority=100,
        parent_id=parent_process.id,  # 指向父流程
        ack_num=0,
        need_ack=-1,
        destination_id="",
        suspended_by="",
        queue="",
        pipeline_stack="[]"
    )

    Process.objects.filter(id=child_process.id).update(last_heartbeat=archived_time)
    child_process.refresh_from_db()

    print(f"✅ 子流程创建: ID={child_process.id}, parent_id={parent_process.id}")
    print()

    # 3. 创建节点
    print("步骤 3: 创建节点定义")
    print("-" * 80)

    # 父流程节点
    Node.objects.create(
        node_id=parent_start_id,
        detail=json.dumps({
            "id": parent_start_id,
            "type": "EmptyStartEvent",
            "name": "父-开始",
            "outgoing": [subprocess_node_id]
        })
    )

    Node.objects.create(
        node_id=subprocess_node_id,
        detail=json.dumps({
            "id": subprocess_node_id,
            "type": "SubProcess",  # 子流程节点
            "name": "子流程",
            "incoming": [parent_start_id],
            "outgoing": [parent_display_id],
            "subprocess": {
                "pipeline_id": child_root_id
            }
        })
    )
    print(f"✅ 子流程节点创建: {subprocess_node_id}")

    Node.objects.create(
        node_id=parent_display_id,
        detail=json.dumps({
            "id": parent_display_id,
            "type": "ServiceActivity",
            "name": "父-展示",
            "incoming": [subprocess_node_id],
            "outgoing": [parent_end_id]
        })
    )

    Node.objects.create(
        node_id=parent_end_id,
        detail=json.dumps({
            "id": parent_end_id,
            "type": "EmptyEndEvent",
            "name": "父-结束",
            "incoming": [parent_display_id],
            "outgoing": []
        })
    )

    # 子流程节点
    Node.objects.create(node_id=child_start_id, detail=json.dumps({"id": child_start_id, "type": "EmptyStartEvent", "name": "子-开始"}))
    Node.objects.create(node_id=child_task_id, detail=json.dumps({"id": child_task_id, "type": "ServiceActivity", "name": "子-任务"}))
    Node.objects.create(node_id=child_end_id, detail=json.dumps({"id": child_end_id, "type": "EmptyEndEvent", "name": "子-结束"}))
    print()

    # 4. 创建 State
    print("步骤 4: 创建 State")
    print("-" * 80)

    # 父流程状态
    State.objects.create(node_id=parent_root_id, name='RUNNING', version='', loop=1, inner_loop=1, retry=0, skip=False, created_time=heartbeat_time, started_time=heartbeat_time, archived_time=None)
    State.objects.create(node_id=parent_start_id, name='FINISHED', version='', loop=1, inner_loop=1, retry=0, skip=False, created_time=heartbeat_time, started_time=heartbeat_time, archived_time=heartbeat_time + timedelta(seconds=1))
    State.objects.create(node_id=subprocess_node_id, name='RUNNING', version='', loop=1, inner_loop=1, retry=0, skip=False, created_time=heartbeat_time, started_time=heartbeat_time, archived_time=None)

    # 子流程状态（已完成）
    State.objects.create(node_id=child_root_id, name='FINISHED', version='', loop=1, inner_loop=1, retry=0, skip=False, created_time=heartbeat_time, started_time=heartbeat_time, archived_time=archived_time)
    State.objects.create(node_id=child_end_id, name='FINISHED', version='', loop=1, inner_loop=1, retry=0, skip=False, created_time=heartbeat_time, started_time=heartbeat_time, archived_time=archived_time)

    print(f"✅ 父流程: subprocess_node (RUNNING)")
    print(f"✅ 子流程: child_root (FINISHED)")
    print(f"   说明: 子流程完成，但父流程未收到 execute")
    print()

    # 5. 触发扫描
    print("步骤 5: 触发扫描")
    print("-" * 80)

    DiagnosticScanCursor.objects.all().delete()

    try:
        from pipeline.contrib.diagnostics.signature_scan import scan_signatures
        result = scan_signatures()
        print(f"✅ 扫描完成")
    except Exception as e:
        print(f"❌ 扫描失败: {e}")
    print()

    # 6. 检查结果
    print("步骤 6: 检查检测结果")
    print("-" * 80)

    cases = DiagnosticCase.objects.filter(
        root_pipeline_id=parent_root_id,
        stuck_type='subproc_dispatch_lost'
    ).order_by('-created_at')

    if cases.exists():
        print(f"✅ 检测到 {cases.count()} 个 S5 案例!")
        for case in cases:
            print(f"  Case #{case.id}: {case.message}")
    else:
        print("⚠️  未检测到 S5 案例")
        print("说明: S5 需要父子流程关系和特定状态")

    print()
    print("=" * 80)
    print("  测试总结")
    print("=" * 80)
    print(f"父流程 ID: {parent_process.id}")
    print(f"子流程 ID: {child_process.id}")
    print(f"父流程 Root: {parent_root_id}")
    print()

    return {
        'parent_process_id': parent_process.id,
        'child_process_id': child_process.id,
        'parent_root_id': parent_root_id,
        'success': cases.exists()
    }

if __name__ == '__main__':
    try:
        result = create_s5_test_flow()

        report_file = os.path.join(project_root, 'owner', '需求', '4、流程防卡', '自动测试', 'S5', 'S5_Created_Flow_Info.txt')
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write(f"S5 测试流程信息\n")
            f.write(f"=" * 80 + "\n")
            f.write(f"创建时间: {timezone.now()}\n")
            f.write(f"父流程 ID: {result['parent_process_id']}\n")
            f.write(f"子流程 ID: {result['child_process_id']}\n")
            f.write(f"父流程 Root: {result['parent_root_id']}\n")
            f.write(f"测试结果: {'成功' if result['success'] else '待确认'}\n")

        print(f"测试信息已保存")
    except Exception as e:
        print(f"错误: {e}")
        import traceback
        traceback.print_exc()
