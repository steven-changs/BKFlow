#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
S2 测试 - schedule_dispatch_lost (定时消息丢失)
场景：定时节点到期，但 schedule Schedule 未创建
"""
import os
import sys
import json
import uuid
from datetime import timedelta

# 设置项目路径
project_root = r'D:\program\project\BAK1\BKFLOW-KMS\BKFlow'
sys.path.insert(0, project_root)

# 加载 .env 文件
env_file = os.path.join(project_root, '.env')
if os.path.exists(env_file):
    print(f"加载环境变量: {env_file}")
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
    """生成节点 ID"""
    return f"{prefix}{uuid.uuid4().hex}"

def create_s2_test_flow():
    """创建 S2 测试流程"""

    print("=" * 80)
    print("  创建 S2 测试流程 - schedule_dispatch_lost")
    print("=" * 80)
    print()

    # 生成 ID
    root_id = generate_id('n')
    start_node_id = generate_id('n')
    timer_node_id = generate_id('n')  # 定时节点
    display_node_id = generate_id('n')
    end_node_id = generate_id('n')

    print(f"生成的 ID:")
    print(f"  Root Pipeline: {root_id}")
    print(f"  Start Node: {start_node_id}")
    print(f"  Timer Node: {timer_node_id} (定时节点)")
    print(f"  Display Node: {display_node_id}")
    print(f"  End Node: {end_node_id}")
    print()

    # 时间设置
    now = timezone.now()
    heartbeat_time = now - timedelta(minutes=10)
    archived_time = heartbeat_time + timedelta(seconds=10)

    # 1. 创建 Process
    print("步骤 1: 创建 Process")
    print("-" * 80)

    process = Process.objects.create(
        root_pipeline_id=root_id,
        current_node_id=timer_node_id,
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

    # 手动更新 heartbeat
    Process.objects.filter(id=process.id).update(last_heartbeat=heartbeat_time)
    process.refresh_from_db()

    print(f"✅ Process 创建成功:")
    print(f"   ID: {process.id}")
    print(f"   Current Node: {timer_node_id} (定时节点)")
    print()

    # 2. 创建节点定义
    print("步骤 2: 创建节点定义")
    print("-" * 80)

    # 开始节点
    Node.objects.create(
        node_id=start_node_id,
        detail=json.dumps({
            "id": start_node_id,
            "type": "EmptyStartEvent",
            "name": "开始",
            "incoming": [],
            "outgoing": [timer_node_id]
        })
    )
    print(f"✅ 开始节点创建: {start_node_id}")

    # 定时节点 (关键 - 必须是有定时功能的节点)
    Node.objects.create(
        node_id=timer_node_id,
        detail=json.dumps({
            "id": timer_node_id,
            "type": "ServiceActivity",  # 定时节点
            "name": "定时节点",
            "code": "sleep_timer",  # 定时器组件
            "incoming": [start_node_id],
            "outgoing": [display_node_id],
            "component": {
                "code": "sleep_timer",
                "inputs": {
                    "bk_timing": "10"  # 定时 10 秒
                }
            }
        })
    )
    print(f"✅ 定时节点创建: {timer_node_id} (sleep_timer)")

    # 消息展示节点
    Node.objects.create(
        node_id=display_node_id,
        detail=json.dumps({
            "id": display_node_id,
            "type": "ServiceActivity",
            "name": "消息展示",
            "code": "message_display",
            "incoming": [timer_node_id],
            "outgoing": [end_node_id]
        })
    )
    print(f"✅ 消息展示节点创建: {display_node_id}")

    # 结束节点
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
    print(f"✅ 结束节点创建: {end_node_id}")
    print()

    # 3. 创建 State
    print("步骤 3: 创建 State")
    print("-" * 80)

    # Root State (RUNNING)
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

    # Start Node State (FINISHED)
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
    print(f"✅ Start Node State 创建: {start_node_id} (FINISHED)")

    # Timer Node State (FINISHED - 关键!)
    # 定时节点已完成，但定时到期后的 schedule 消息丢失
    State.objects.create(
        node_id=timer_node_id,
        name='FINISHED',  # 定时节点已完成
        version='',
        loop=1,
        inner_loop=1,
        retry=0,
        skip=False,
        created_time=heartbeat_time,
        started_time=heartbeat_time,
        archived_time=archived_time
    )
    print(f"✅ Timer Node State 创建: {timer_node_id} (FINISHED)")
    print(f"   Archived Time: {archived_time}")
    print()

    # 4. 验证 S2 条件
    print("步骤 4: 验证 S2 条件")
    print("-" * 80)

    process.refresh_from_db()
    timer_state = State.objects.get(node_id=timer_node_id)
    root_state = State.objects.get(node_id=root_id)
    timer_node = Node.objects.get(node_id=timer_node_id)
    timer_detail = json.loads(timer_node.detail)

    # S2 的检测条件（类似 S1，但针对定时节点）
    cond1 = not process.dead
    cond2 = process.asleep
    cond3 = root_state.name == 'RUNNING'
    cond4 = timer_detail['type'] == 'ServiceActivity'
    cond5 = timer_state.name == 'FINISHED'
    cond6 = timer_state.archived_time > process.last_heartbeat
    elapsed = (now - timer_state.archived_time).total_seconds()
    cond7 = elapsed > 360

    conditions = [
        (1, "Process.dead = False", cond1, process.dead),
        (2, "Process.asleep = True", cond2, process.asleep),
        (3, "Root State = RUNNING", cond3, root_state.name),
        (4, "Node.type = ServiceActivity", cond4, timer_detail['type']),
        (5, "Node State = FINISHED", cond5, timer_state.name),
        (6, "archived_time > heartbeat", cond6, f"{timer_state.archived_time} > {process.last_heartbeat}"),
        (7, f"elapsed > 360s", cond7, f"{elapsed:.0f}s"),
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

    # 5. 删除扫描游标
    print("步骤 5: 删除扫描游标")
    print("-" * 80)
    deleted = DiagnosticScanCursor.objects.all().delete()
    print(f"✅ 已删除 {deleted[0]} 个扫描游标")
    print()

    # 6. 触发扫描
    print("步骤 6: 触发扫描")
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

    # 7. 检查结果
    print("步骤 7: 检查检测结果")
    print("-" * 80)

    # S2 的 stuck_type 是 schedule_dispatch_lost
    cases = DiagnosticCase.objects.filter(
        root_pipeline_id=root_id,
        stuck_type='schedule_dispatch_lost'
    ).order_by('-created_at')

    if not cases.exists():
        print("❌ 未检测到 S2 案例")
        print()
        print("可能原因:")
        print("1. S2 的检测逻辑可能不同")
        print("2. 需要特殊的定时节点标识")
        print("3. 检测条件与 S1 有差异")
    else:
        print(f"✅ 检测到 {cases.count()} 个 S2 案例!")
        print()

        for case in cases:
            print(f"案例 #{case.id}:")
            print(f"  类型: {case.stuck_type}")
            print(f"  严重程度: {case.severity}")
            print(f"  置信度: {case.confidence}")
            print(f"  消息: {case.message}")
            print()

    # 8. 总结
    print("=" * 80)
    print("  测试总结")
    print("=" * 80)
    print()

    has_case = cases.exists()

    print("创建的测试数据:")
    print(f"  Process ID: {process.id}")
    print(f"  Root Pipeline ID: {root_id}")
    print(f"  Timer Node ID: {timer_node_id}")
    print()

    if has_case:
        print("🎉 S2 测试成功!")
        print("✅ 定时节点状态构造成功")
        print("✅ S2 检测正常工作")
    else:
        print("⚠️  S2 测试流程已创建")
        print()
        print("说明:")
        print("S2 (schedule_dispatch_lost) 的检测逻辑可能与 S1 不同")
        print("可能需要特定的定时节点配置或额外的标识")
        print("请查看代码确认 S2 的具体检测条件")

    print()
    print("=" * 80)

    return {
        'process_id': process.id,
        'root_id': root_id,
        'timer_node_id': timer_node_id,
        'success': has_case
    }

if __name__ == '__main__':
    try:
        result = create_s2_test_flow()

        # 保存测试数据信息
        report_file = os.path.join(project_root, 'owner', '需求', '4、流程防卡', '自动测试', 'S2', 'S2_Created_Flow_Info.txt')
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write(f"S2 测试流程信息\n")
            f.write(f"=" * 80 + "\n")
            f.write(f"创建时间: {timezone.now()}\n")
            f.write(f"Process ID: {result['process_id']}\n")
            f.write(f"Root Pipeline ID: {result['root_id']}\n")
            f.write(f"Timer Node ID: {result['timer_node_id']}\n")
            f.write(f"测试结果: {'成功' if result['success'] else '待确认'}\n")

        print(f"测试数据信息已保存到: {report_file}")

    except Exception as e:
        print(f"创建测试流程失败: {e}")
        import traceback
        traceback.print_exc()
