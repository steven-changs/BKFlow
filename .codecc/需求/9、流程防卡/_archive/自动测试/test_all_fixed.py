#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
S2-S6 综合修复测试
根据检测逻辑重新创建正确的测试数据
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

def test_s2():
    """S2: poll_dispatch_lost - 首次轮询消息丢失"""
    print("\n" + "=" * 80)
    print("  S2 测试 - poll_dispatch_lost (首次轮询消息丢失)")
    print("=" * 80)

    root_id = generate_id('n')
    node_id = generate_id('n')
    now = timezone.now()
    heartbeat_time = now - timedelta(minutes=10)

    # 创建 Process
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
        need_ack=-1
    )
    Process.objects.filter(id=process.id).update(last_heartbeat=heartbeat_time)

    # Root State - RUNNING
    State.objects.create(
        node_id=root_id,
        name='RUNNING',
        version='',
        loop=1,
        inner_loop=1,
        retry=0,
        skip=False,
        created_time=heartbeat_time,
        started_time=heartbeat_time
    )

    # 节点 State - RUNNING
    state_version = 'v1'
    State.objects.create(
        node_id=node_id,
        name='RUNNING',
        version=state_version,
        loop=1,
        inner_loop=1,
        retry=0,
        skip=False,
        created_time=heartbeat_time,
        started_time=heartbeat_time
    )

    # 节点定义
    Node.objects.create(
        node_id=node_id,
        detail=json.dumps({
            "id": node_id,
            "type": "ServiceActivity",
            "code": "bk_http_request"
        })
    )

    # Schedule - POLL 类型，首次未调度
    Schedule.objects.create(
        node_id=node_id,
        version=state_version,
        type=2,  # POLL
        schedule_times=0,  # 首次轮询
        finished=False,
        expired=False,
        scheduling=False
    )

    print(f"✅ 数据已创建: Process={process.id}, Node={node_id}")
    return process.id, root_id, 'poll_dispatch_lost'

def test_s3():
    """S3: poll_dispatch_lost - 轮询续派消息丢失"""
    print("\n" + "=" * 80)
    print("  S3 测试 - poll_dispatch_lost (轮询续派消息丢失)")
    print("=" * 80)

    root_id = generate_id('n')
    node_id = generate_id('n')
    now = timezone.now()
    heartbeat_time = now - timedelta(minutes=35)  # 超过 30 分钟（慢档）

    # 创建 Process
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
        need_ack=-1
    )
    Process.objects.filter(id=process.id).update(last_heartbeat=heartbeat_time)

    # Root State - RUNNING
    State.objects.create(
        node_id=root_id,
        name='RUNNING',
        version='',
        loop=1,
        inner_loop=1,
        retry=0,
        skip=False,
        created_time=heartbeat_time,
        started_time=heartbeat_time
    )

    # 节点 State - RUNNING
    state_version = 'v1'
    State.objects.create(
        node_id=node_id,
        name='RUNNING',
        version=state_version,
        loop=1,
        inner_loop=1,
        retry=0,
        skip=False,
        created_time=heartbeat_time,
        started_time=heartbeat_time
    )

    # 节点定义
    Node.objects.create(
        node_id=node_id,
        detail=json.dumps({
            "id": node_id,
            "type": "ServiceActivity",
            "code": "bk_http_request"
        })
    )

    # Schedule - POLL 类型，已调度过至少1次
    Schedule.objects.create(
        node_id=node_id,
        version=state_version,
        type=2,  # POLL
        schedule_times=1,  # 已调度1次，续派丢失
        finished=False,
        expired=False,
        scheduling=False
    )

    print(f"✅ 数据已创建: Process={process.id}, Node={node_id}")
    return process.id, root_id, 'poll_dispatch_lost'

def test_s5():
    """S5: parent_wakeup_lost - 子流程完成但父流程未被唤醒"""
    print("\n" + "=" * 80)
    print("  S5 测试 - parent_wakeup_lost (父流程唤醒消息丢失)")
    print("=" * 80)

    parent_root_id = generate_id('n')
    parent_node_id = generate_id('n')  # 父流程的并行网关
    converge_id = generate_id('n')     # 汇聚网关
    child_root_id = generate_id('n')
    child_node_id = generate_id('n')

    now = timezone.now()
    parent_heartbeat = now - timedelta(minutes=10)
    child_heartbeat = now - timedelta(minutes=8)  # 子流程心跳晚于父流程

    # 创建父流程 Process
    parent_process = Process.objects.create(
        root_pipeline_id=parent_root_id,
        current_node_id=parent_node_id,
        asleep=True,
        dead=False,
        suspended=False,
        frozen=False,
        priority=100,
        parent_id=-1,
        ack_num=0,
        need_ack=-1  # 关键：ACK 已记满
    )
    Process.objects.filter(id=parent_process.id).update(last_heartbeat=parent_heartbeat)

    # 创建子流程 Process（dead=True，已完成）
    child_process = Process.objects.create(
        root_pipeline_id=child_root_id,
        current_node_id=child_node_id,
        asleep=False,
        dead=True,  # 关键：子流程已结束
        suspended=False,
        frozen=False,
        priority=100,
        parent_id=parent_process.id,
        ack_num=0,
        need_ack=-1,
        destination_id=converge_id  # 关键：指向汇聚网关
    )
    Process.objects.filter(id=child_process.id).update(last_heartbeat=child_heartbeat)

    # Root State - RUNNING
    State.objects.create(
        node_id=parent_root_id,
        name='RUNNING',
        version='',
        loop=1,
        inner_loop=1,
        retry=0,
        skip=False,
        created_time=parent_heartbeat,
        started_time=parent_heartbeat
    )

    # 父流程节点 State - RUNNING（网关等待子流程）
    parent_version = 'v1'
    archived_time = parent_heartbeat + timedelta(seconds=5)
    State.objects.create(
        node_id=parent_node_id,
        name='RUNNING',
        version=parent_version,
        loop=1,
        inner_loop=1,
        retry=0,
        skip=False,
        created_time=parent_heartbeat,
        started_time=parent_heartbeat,
        archived_time=archived_time  # 网关已归档（fork完成）
    )

    # 父流程节点定义（ParallelGateway）
    Node.objects.create(
        node_id=parent_node_id,
        detail=json.dumps({
            "id": parent_node_id,
            "type": "ParallelGateway",  # 关键：并行网关
            "converge_gateway_id": converge_id  # 关键：汇聚网关ID
        })
    )

    print(f"✅ 数据已创建: Parent={parent_process.id}, Child={child_process.id}")
    return parent_process.id, parent_root_id, 'parent_wakeup_lost'

def test_s6():
    """S6: child_start_lost - 子流程创建但未启动"""
    print("\n" + "=" * 80)
    print("  S6 测试 - child_start_lost (子流程启动消息丢失)")
    print("=" * 80)

    parent_root_id = generate_id('n')
    parent_node_id = generate_id('n')
    child_root_id = generate_id('n')
    child_node_id = generate_id('n')

    now = timezone.now()
    parent_heartbeat = now - timedelta(minutes=10)
    child_heartbeat = now - timedelta(minutes=9)

    # 创建父流程 Process（等待子流程）
    parent_process = Process.objects.create(
        root_pipeline_id=parent_root_id,
        current_node_id=parent_node_id,
        asleep=True,
        dead=False,
        suspended=False,
        frozen=False,
        priority=100,
        parent_id=-1,
        ack_num=0,
        need_ack=1  # 关键：等待1个ACK
    )
    Process.objects.filter(id=parent_process.id).update(last_heartbeat=parent_heartbeat)

    # 创建子流程 Process（未启动，asleep=True，没有 State）
    child_process = Process.objects.create(
        root_pipeline_id=child_root_id,
        current_node_id=child_node_id,
        asleep=True,  # 关键：睡眠中，从未执行
        dead=False,
        suspended=False,
        frozen=False,
        priority=100,
        parent_id=parent_process.id,
        ack_num=0,
        need_ack=-1
    )
    Process.objects.filter(id=child_process.id).update(last_heartbeat=child_heartbeat)

    # Root State - RUNNING
    State.objects.create(
        node_id=parent_root_id,
        name='RUNNING',
        version='',
        loop=1,
        inner_loop=1,
        retry=0,
        skip=False,
        created_time=parent_heartbeat,
        started_time=parent_heartbeat
    )

    # 父流程节点 State - RUNNING
    State.objects.create(
        node_id=parent_node_id,
        name='RUNNING',
        version='v1',
        loop=1,
        inner_loop=1,
        retry=0,
        skip=False,
        created_time=parent_heartbeat,
        started_time=parent_heartbeat
    )

    # 关键：子流程节点没有 State（从未执行）
    # 或者有上一轮的 FINISHED State（早于子流程创建时间）

    print(f"✅ 数据已创建: Parent={parent_process.id}, Child={child_process.id}")
    return child_process.id, child_root_id, 'child_start_lost'

def run_scan_and_check():
    """触发扫描并检查结果"""
    print("\n" + "=" * 80)
    print("  触发扫描")
    print("=" * 80)

    # 删除扫描游标
    deleted = DiagnosticScanCursor.objects.all().delete()
    print(f"✅ 已删除 {deleted[0]} 个扫描游标")

    # 触发扫描
    try:
        from pipeline.contrib.diagnostics.signature_scan import scan_signatures
        print("正在执行扫描...")
        result = scan_signatures()
        print(f"✅ 扫描完成")
        if result:
            for report in result:
                print(f"   - {report.scanner}: 发现 {report.found} 个，登记 {report.cases} 个案例")
    except Exception as e:
        print(f"❌ 扫描失败: {e}")
        import traceback
        traceback.print_exc()

def check_results(test_cases):
    """检查检测结果"""
    print("\n" + "=" * 80)
    print("  检测结果汇总")
    print("=" * 80)

    results = {}
    for process_id, root_id, stuck_type in test_cases:
        cases = DiagnosticCase.objects.filter(
            root_pipeline_id=root_id,
            stuck_type=stuck_type
        )

        test_name = {
            'poll_dispatch_lost': 'S2/S3',
            'parent_wakeup_lost': 'S5',
            'child_start_lost': 'S6'
        }.get(stuck_type, stuck_type)

        if cases.exists():
            print(f"\n✅ {test_name} ({stuck_type}): 检测到 {cases.count()} 个案例")
            for case in cases:
                print(f"   案例 #{case.id}: {case.message}")
            results[stuck_type] = True
        else:
            print(f"\n❌ {test_name} ({stuck_type}): 未检测到")
            results[stuck_type] = False

    return results

if __name__ == '__main__':
    print("=" * 80)
    print("  BKFlow 防卡功能 S2-S6 综合测试")
    print("=" * 80)

    test_cases = []

    try:
        # 运行所有测试
        test_cases.append(test_s2())
        test_cases.append(test_s3())
        test_cases.append(test_s5())
        test_cases.append(test_s6())

        # 触发扫描
        run_scan_and_check()

        # 检查结果
        results = check_results(test_cases)

        # 总结
        print("\n" + "=" * 80)
        print("  最终总结")
        print("=" * 80)
        success_count = sum(1 for v in results.values() if v)
        total_count = len(results)
        print(f"\n通过测试: {success_count}/{total_count}")

        for stuck_type, success in results.items():
            status = "✅" if success else "❌"
            print(f"{status} {stuck_type}")

    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
