#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
S2 测试 - poll_dispatch_lost (首次轮询消息丢失)
修复版：添加 Schedule 表记录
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

from pipeline.eri.models import Process, Node, State, Schedule
from pipeline.contrib.diagnostics.models import DiagnosticCase, DiagnosticScanCursor
from django.utils import timezone

def generate_id(prefix='n'):
    return f"{prefix}{uuid.uuid4().hex}"

def create_s2_test():
    print("=" * 80)
    print("  创建 S2 测试流程 - poll_dispatch_lost (首次轮询)")
    print("=" * 80)
    print()

    root_id = generate_id('n')
    node_id = generate_id('n')

    print(f"生成的 ID:")
    print(f"  Root Pipeline: {root_id}")
    print(f"  轮询节点: {node_id}")
    print()

    # 时间设置（10分钟前）
    now = timezone.now()
    heartbeat_time = now - timedelta(minutes=10)

    # 1. 创建 Process
    print("步骤 1: 创建 Process")
    print("-" * 80)
    process = Process.objects.create(
        root_pipeline_id=root_id,
        current_node_id=node_id,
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

    # 2. 创建 Root State (RUNNING)
    print("步骤 2: 创建 State")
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
    print(f"✅ Root State 创建: {root_id} (RUNNING)")

    # 3. 创建轮询节点 State (RUNNING)
    state_version = 'v1'
    State.objects.create(
        node_id=node_id,
        name='RUNNING',  # 必须是 RUNNING
        version=state_version,
        loop=1,
        inner_loop=1,
        retry=0,
        skip=False,
        created_time=heartbeat_time,
        started_time=heartbeat_time,
        archived_time=None
    )
    print(f"✅ 轮询节点 State 创建: {node_id} (RUNNING, version={state_version})")

    # 4. 创建节点定义（ServiceActivity）
    print()
    print("步骤 3: 创建节点定义")
    print("-" * 80)
    Node.objects.create(
        node_id=node_id,
        detail=json.dumps({
            "id": node_id,
            "type": "ServiceActivity",
            "name": "轮询节点",
            "code": "bk_http_request",  # 非排除的 code
            "incoming": [],
            "outgoing": []
        })
    )
    print(f"✅ 轮询节点创建: {node_id} (ServiceActivity)")

    # 5. 创建 Schedule (POLL 类型) - 关键！
    print()
    print("步骤 4: 创建 Schedule (POLL 类型)")
    print("-" * 80)
    schedule = Schedule.objects.create(
        node_id=node_id,
        version=state_version,
        type=2,  # POLL = 2
        schedule_times=0,  # S2: schedule_times=0 表示首次轮询未消费
        finished=False,
        expired=False,
        scheduling=False
    )
    print(f"✅ Schedule 创建成功:")
    print(f"   ID: {schedule.id}")
    print(f"   Type: 2 (POLL)")
    print(f"   Schedule Times: 0 (首次轮询)")
    print(f"   Finished: False")
    print()

    # 6. 验证 S2 条件
    print("步骤 5: 验证 S2 条件")
    print("-" * 80)

    state = State.objects.get(node_id=node_id, version=state_version)
    cond1 = not process.dead
    cond2 = process.asleep
    cond3 = bool(process.current_node_id)
    cond4 = state.name == 'RUNNING'
    cond5 = schedule.type == 2
    cond6 = schedule.schedule_times == 0
    cond7 = not schedule.finished

    conditions = [
        (1, "Process.dead = False", cond1, process.dead),
        (2, "Process.asleep = True", cond2, process.asleep),
        (3, "current_node_id 存在", cond3, process.current_node_id),
        (4, "State = RUNNING", cond4, state.name),
        (5, "Schedule.type = POLL (2)", cond5, schedule.type),
        (6, "Schedule.schedule_times = 0", cond6, schedule.schedule_times),
        (7, "Schedule.finished = False", cond7, schedule.finished),
    ]

    for num, desc, result, actual in conditions:
        status = "✅" if result else "❌"
        print(f"{status} 条件 {num}: {desc}")
        print(f"   实际值: {actual}")

    all_satisfied = all(c[2] for c in conditions)
    print()
    if all_satisfied:
        print("✅ 所有条件已满足!")
    else:
        print(f"⚠️  满足条件: {sum(c[2] for c in conditions)}/7")
    print()

    # 7. 删除扫描游标
    print("步骤 6: 删除扫描游标")
    print("-" * 80)
    deleted = DiagnosticScanCursor.objects.all().delete()
    print(f"✅ 已删除 {deleted[0]} 个扫描游标")
    print()

    # 8. 触发扫描
    print("步骤 7: 触发扫描")
    print("-" * 80)
    try:
        from pipeline.contrib.diagnostics.signature_scan import scan_signatures
        print("正在执行扫描...")
        result = scan_signatures()
        print(f"✅ 扫描完成")
        print()
    except Exception as e:
        print(f"❌ 扫描失败: {e}")
        import traceback
        traceback.print_exc()
        print()

    # 9. 检查结果
    print("步骤 8: 检查检测结果")
    print("-" * 80)

    cases = DiagnosticCase.objects.filter(
        root_pipeline_id=root_id,
        stuck_type='poll_dispatch_lost'
    ).order_by('-created_at')

    if not cases.exists():
        print("❌ 未检测到 S2 案例")
        print()
        print("可能原因:")
        print("1. 检查 Schedule 配置是否正确")
        print("2. 确认扫描条件是否满足")
    else:
        print(f"✅ 成功检测到 {cases.count()} 个 S2 案例!")
        print()

        for case in cases:
            print(f"案例 #{case.id}:")
            print(f"  类型: {case.stuck_type}")
            print(f"  严重程度: {case.severity}")
            print(f"  置信度: {case.confidence}")
            print(f"  消息: {case.message}")
            print(f"  创建时间: {case.created_at}")
            print()

    # 10. 总结
    print("=" * 80)
    print("  测试总结")
    print("=" * 80)
    print()

    has_case = cases.exists()
    if has_case:
        print("🎉 S2 测试成功!")
        print()
        print("创建的测试数据:")
        print(f"  Process ID: {process.id}")
        print(f"  Root Pipeline ID: {root_id}")
        print(f"  轮询节点 ID: {node_id}")
        print(f"  Schedule ID: {schedule.id}")
        print()
        print("结论: S2 防卡检测功能正常工作!")
    else:
        print("⚠️  S2 测试流程已创建，但未检测到案例")
        print()
        print("创建的测试数据:")
        print(f"  Process ID: {process.id}")
        print(f"  Root: {root_id}")
        print(f"  Node: {node_id}")
        print(f"  Schedule ID: {schedule.id}")

    print()
    print("=" * 80)

    return {
        'process_id': process.id,
        'root_id': root_id,
        'node_id': node_id,
        'schedule_id': schedule.id,
        'success': has_case
    }

if __name__ == '__main__':
    try:
        result = create_s2_test()

        report_file = os.path.join(project_root, 'owner', '需求', '4、流程防卡', '自动测试', 'S2', 'S2_Created_Flow_Info.txt')
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write(f"S2 测试流程信息\n")
            f.write(f"=" * 80 + "\n")
            f.write(f"创建时间: {timezone.now()}\n")
            f.write(f"Process ID: {result['process_id']}\n")
            f.write(f"Root Pipeline ID: {result['root_id']}\n")
            f.write(f"Node ID: {result['node_id']}\n")
            f.write(f"Schedule ID: {result['schedule_id']}\n")
            f.write(f"测试结果: {'成功' if result['success'] else '未检测到'}\n")

        print(f"测试数据信息已保存到: {report_file}")

    except Exception as e:
        print(f"创建测试流程失败: {e}")
        import traceback
        traceback.print_exc()
