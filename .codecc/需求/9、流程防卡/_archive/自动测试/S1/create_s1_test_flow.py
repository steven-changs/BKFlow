#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
S1 完全独立测试 - 直接在数据库中创建测试流程
不需要前端操作，完全通过代码构造测试数据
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

# 设置环境变量
os.environ['DJANGO_SETTINGS_MODULE'] = 'config.dev'
os.environ['BKFLOW_MODULE_TYPE'] = 'engine'

# 初始化 Django
import django
django.setup()

from pipeline.eri.models import Process, Node, State
from pipeline.contrib.diagnostics.models import DiagnosticCase, DiagnosticScanCursor
from django.utils import timezone

def generate_id(prefix='n'):
    """生成节点 ID"""
    return f"{prefix}{uuid.uuid4().hex}"

def create_test_flow():
    """创建完整的测试流程数据"""

    print("=" * 80)
    print("  创建 S1 测试流程")
    print("=" * 80)
    print()

    # 生成 ID
    root_id = generate_id('n')
    start_node_id = generate_id('n')
    pause_node_id = generate_id('n')
    display_node_id = generate_id('n')
    end_node_id = generate_id('n')

    print(f"生成的 ID:")
    print(f"  Root Pipeline: {root_id}")
    print(f"  Start Node: {start_node_id}")
    print(f"  Pause Node: {pause_node_id}")
    print(f"  Display Node: {display_node_id}")
    print(f"  End Node: {end_node_id}")
    print()

    # 时间设置（10分钟前，确保满足 elapsed > 360s）
    now = timezone.now()
    heartbeat_time = now - timedelta(minutes=10)  # 10分钟前
    archived_time = heartbeat_time + timedelta(seconds=10)  # heartbeat + 10秒，确保 archived_time > heartbeat

    # 1. 创建 Process
    print("步骤 1: 创建 Process")
    print("-" * 80)

    # 先创建 Process（last_heartbeat 会自动设置为当前时间）
    process = Process.objects.create(
        root_pipeline_id=root_id,
        current_node_id=pause_node_id,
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

    # 重要：手动更新 last_heartbeat 为 10 分钟前（避免 Django 自动设置为当前时间）
    Process.objects.filter(id=process.id).update(last_heartbeat=heartbeat_time)
    process.refresh_from_db()

    print(f"✅ Process 创建成功:")
    print(f"   ID: {process.id}")
    print(f"   Root: {root_id}")
    print(f"   Current Node: {pause_node_id}")
    print(f"   Asleep: {process.asleep}")
    print(f"   Dead: {process.dead}")
    print(f"   Heartbeat: {process.last_heartbeat}")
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
            "outgoing": [pause_node_id]
        })
    )
    print(f"✅ 开始节点创建: {start_node_id}")

    # 暂停节点 (ServiceActivity - 关键!)
    Node.objects.create(
        node_id=pause_node_id,
        detail=json.dumps({
            "id": pause_node_id,
            "type": "ServiceActivity",  # 必须是 ServiceActivity
            "name": "暂停节点",
            "code": "pause_node",
            "incoming": [start_node_id],
            "outgoing": [display_node_id]
        })
    )
    print(f"✅ 暂停节点创建: {pause_node_id} (ServiceActivity)")

    # 消息展示节点
    Node.objects.create(
        node_id=display_node_id,
        detail=json.dumps({
            "id": display_node_id,
            "type": "ServiceActivity",
            "name": "消息展示",
            "code": "message_display",
            "incoming": [pause_node_id],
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

    # 3. 创建 Root State (RUNNING)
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

    # Pause Node State (FINISHED - 关键!)
    State.objects.create(
        node_id=pause_node_id,
        name='FINISHED',  # 已完成
        version='',
        loop=1,
        inner_loop=1,
        retry=0,
        skip=False,
        created_time=heartbeat_time,
        started_time=heartbeat_time,
        archived_time=archived_time  # 完成时间晚于 heartbeat
    )
    print(f"✅ Pause Node State 创建: {pause_node_id} (FINISHED)")
    print(f"   Archived Time: {archived_time}")

    # 注意：故意不创建 display_node 的 State，模拟从未执行
    print(f"⚠️  Display Node State 未创建 (模拟 execute 消息丢失)")
    print()

    # 4. 验证 S1 条件
    print("步骤 4: 验证 S1 条件")
    print("-" * 80)

    process.refresh_from_db()
    pause_state = State.objects.get(node_id=pause_node_id)
    root_state = State.objects.get(node_id=root_id)
    pause_node = Node.objects.get(node_id=pause_node_id)
    pause_detail = json.loads(pause_node.detail)

    cond1 = not process.dead
    cond2 = process.asleep
    cond3 = root_state.name == 'RUNNING'
    cond4 = pause_detail['type'] == 'ServiceActivity'
    cond5 = pause_state.name == 'FINISHED'
    cond6 = pause_state.archived_time > process.last_heartbeat
    elapsed = (now - pause_state.archived_time).total_seconds()
    cond7 = elapsed > 360

    conditions = [
        (1, "Process.dead = False", cond1, process.dead),
        (2, "Process.asleep = True", cond2, process.asleep),
        (3, "Root State = RUNNING", cond3, root_state.name),
        (4, "Node.type = ServiceActivity", cond4, pause_detail['type']),
        (5, "Node State = FINISHED", cond5, pause_state.name),
        (6, "archived_time > heartbeat", cond6, f"{pause_state.archived_time} > {process.last_heartbeat}"),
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
    print("步骤 6: 触发 S1 扫描")
    print("-" * 80)

    try:
        from pipeline.contrib.diagnostics.signature_scan import scan_signatures

        print("正在执行扫描...")
        result = scan_signatures()

        print(f"✅ 扫描完成:")
        if isinstance(result, list):
            print(f"   扫描结果: {len(result)} 个报告")
        else:
            print(f"   扫描器: {result.scanner if hasattr(result, 'scanner') else 'N/A'}")
        print()

    except Exception as e:
        print(f"❌ 扫描失败: {e}")
        import traceback
        traceback.print_exc()
        print()

    # 7. 检查结果
    print("步骤 7: 检查检测结果")
    print("-" * 80)

    cases = DiagnosticCase.objects.filter(
        root_pipeline_id=root_id,
        stuck_type='execute_dispatch_lost'
    ).order_by('-created_at')

    if not cases.exists():
        print("❌ 未检测到 S1 案例")
        print()
        print("可能原因:")
        print("1. 扫描未命中（检查条件）")
        print("2. Celery Beat 未运行")
        print("3. 需要等待扫描触发")
    else:
        print(f"✅ 检测到 {cases.count()} 个 S1 案例!")
        print()

        for case in cases:
            print(f"案例 #{case.id}:")
            print(f"  类型: {case.stuck_type}")
            print(f"  严重程度: {case.severity}")
            print(f"  置信度: {case.confidence}")
            print(f"  状态: {case.status}")
            print(f"  消息: {case.message}")
            print(f"  创建时间: {case.created_at}")

            try:
                evidence = json.loads(case.evidence)
                print(f"  证据:")
                print(f"    signature: {evidence.get('signature')}")
                print(f"    process_id: {evidence.get('process_id')}")
                print(f"    node_id: {evidence.get('node_id')}")
                print(f"    derived_message: {evidence.get('derived_message')}")
            except:
                pass
            print()

    # 8. 总结
    print("=" * 80)
    print("  测试总结")
    print("=" * 80)
    print()

    has_case = cases.exists()

    if has_case:
        print("🎉 测试成功!")
        print()
        print("创建的测试数据:")
        print(f"  Process ID: {process.id}")
        print(f"  Root Pipeline ID: {root_id}")
        print(f"  Pause Node ID: {pause_node_id}")
        print(f"  Display Node ID: {display_node_id}")
        print()
        print("验证结果:")
        print("✅ 测试流程创建成功")
        print("✅ S1 状态构造成功")
        print("✅ 7 个检测条件满足")
        print("✅ DiagnosticCase 成功创建")
        print()
        print("结论: S1 防卡检测功能正常工作!")
    else:
        print("⚠️  测试流程已创建，等待检测")
        print()
        print("创建的测试数据:")
        print(f"  Process ID: {process.id}")
        print(f"  Root Pipeline ID: {root_id}")
        print(f"  Pause Node ID: {pause_node_id}")
        print()
        print("下一步:")
        print("1. 等待 1-2 分钟（Celery Beat 自动扫描）")
        print("2. 或手动触发: python scripts/trigger-scan.py")
        print("3. 检查结果: python scripts/show-cases.py")

    print()
    print("=" * 80)

    return {
        'process_id': process.id,
        'root_id': root_id,
        'pause_node_id': pause_node_id,
        'display_node_id': display_node_id,
        'success': has_case
    }

if __name__ == '__main__':
    try:
        result = create_test_flow()

        # 保存测试数据信息
        report_file = os.path.join(project_root, 'scripts', 'S1_Created_Flow_Info.txt')
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write(f"S1 测试流程信息\n")
            f.write(f"=" * 80 + "\n")
            f.write(f"创建时间: {timezone.now()}\n")
            f.write(f"Process ID: {result['process_id']}\n")
            f.write(f"Root Pipeline ID: {result['root_id']}\n")
            f.write(f"Pause Node ID: {result['pause_node_id']}\n")
            f.write(f"Display Node ID: {result['display_node_id']}\n")
            f.write(f"测试结果: {'成功' if result['success'] else '等待检测'}\n")

        print(f"测试数据信息已保存到: {report_file}")

    except Exception as e:
        print(f"创建测试流程失败: {e}")
        import traceback
        traceback.print_exc()
