#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
S2-S6 最终修复版测试
修正 Schedule type 的值
"""
import os
import sys

# 设置输出编码为 UTF-8
if sys.stdout.encoding != 'utf-8':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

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
from bamboo_engine.eri import ScheduleType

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

    # Schedule - POLL 类型（修正为 3）
    schedule = Schedule.objects.create(
        node_id=node_id,
        version=state_version,
        type=ScheduleType.POLL.value,  # 使用正确的枚举值
        schedule_times=0,  # 首次轮询
        finished=False,
        expired=False,
        scheduling=False
    )

    print(f"✅ 数据已创建: Process={process.id}, Node={node_id}, Schedule={schedule.id} (type={schedule.type})")
    return process.id, root_id, 'poll_dispatch_lost', 'S2'

def test_s3():
    """S3: poll_dispatch_lost - 轮询续派消息丢失"""
    print("\n" + "=" * 80)
    print("  S3 测试 - poll_dispatch_lost (轮询续派消息丢失)")
    print("=" * 80)

    root_id = generate_id('n')
    node_id = generate_id('n')
    now = timezone.now()
    heartbeat_time = now - timedelta(minutes=35)  # 超过 30 分钟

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

    Node.objects.create(
        node_id=node_id,
        detail=json.dumps({
            "id": node_id,
            "type": "ServiceActivity",
            "code": "bk_http_request"
        })
    )

    schedule = Schedule.objects.create(
        node_id=node_id,
        version=state_version,
        type=ScheduleType.POLL.value,
        schedule_times=1,  # 已调度过，续派丢失
        finished=False,
        expired=False,
        scheduling=False
    )

    print(f"✅ 数据已创建: Process={process.id}, Node={node_id}, Schedule={schedule.id}")
    return process.id, root_id, 'poll_dispatch_lost', 'S3'

def test_s5():
    """S5: parent_wakeup_lost - 子流程完成但父流程未被唤醒"""
    print("\n" + "=" * 80)
    print("  S5 测试 - parent_wakeup_lost (父流程唤醒消息丢失)")
    print("=" * 80)

    parent_root_id = generate_id('n')
    parent_node_id = generate_id('n')
    converge_id = generate_id('n')
    child_root_id = generate_id('n')
    child_node_id = generate_id('n')

    now = timezone.now()
    parent_heartbeat = now - timedelta(minutes=10)
    child_heartbeat = now - timedelta(minutes=8)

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
        need_ack=-1  # ACK 已记满
    )
    Process.objects.filter(id=parent_process.id).update(last_heartbeat=parent_heartbeat)

    child_process = Process.objects.create(
        root_pipeline_id=child_root_id,
        current_node_id=child_node_id,
        asleep=False,
        dead=True,  # 子流程已结束
        suspended=False,
        frozen=False,
        priority=100,
        parent_id=parent_process.id,
        ack_num=0,
        need_ack=-1,
        destination_id=converge_id
    )
    Process.objects.filter(id=child_process.id).update(last_heartbeat=child_heartbeat)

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
        archived_time=archived_time
    )

    Node.objects.create(
        node_id=parent_node_id,
        detail=json.dumps({
            "id": parent_node_id,
            "type": "ParallelGateway",
            "converge_gateway_id": converge_id
        })
    )

    print(f"✅ 数据已创建: Parent={parent_process.id}, Child={child_process.id}")
    return parent_process.id, parent_root_id, 'parent_wakeup_lost', 'S5'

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
        need_ack=1  # 等待1个ACK
    )
    Process.objects.filter(id=parent_process.id).update(last_heartbeat=parent_heartbeat)

    child_process = Process.objects.create(
        root_pipeline_id=child_root_id,
        current_node_id=child_node_id,
        asleep=True,  # 睡眠中，从未执行
        dead=False,
        suspended=False,
        frozen=False,
        priority=100,
        parent_id=parent_process.id,
        ack_num=0,
        need_ack=-1
    )
    Process.objects.filter(id=child_process.id).update(last_heartbeat=child_heartbeat)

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

    # 子流程节点没有 State（从未执行）

    print(f"✅ 数据已创建: Parent={parent_process.id}, Child={child_process.id}")
    return child_process.id, child_root_id, 'child_start_lost', 'S6'

def run_scan():
    print("\n" + "=" * 80)
    print("  触发扫描")
    print("=" * 80)

    deleted = DiagnosticScanCursor.objects.all().delete()
    print(f"✅ 已删除 {deleted[0]} 个扫描游标")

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
    print("\n" + "=" * 80)
    print("  检测结果汇总")
    print("=" * 80)

    results = {}
    for process_id, root_id, stuck_type, test_name in test_cases:
        cases = DiagnosticCase.objects.filter(
            root_pipeline_id=root_id,
            stuck_type=stuck_type
        )

        if cases.exists():
            print(f"\n✅ {test_name} ({stuck_type}): 检测到 {cases.count()} 个案例")
            for case in cases:
                print(f"   案例 #{case.id}: {case.message} (置信度: {case.confidence})")
            results[test_name] = True
        else:
            print(f"\n❌ {test_name} ({stuck_type}): 未检测到")
            results[test_name] = False

    return results

if __name__ == '__main__':
    print("=" * 80)
    print("  BKFlow 防卡功能 S2-S6 最终测试")
    print("=" * 80)
    print(f"\nScheduleType.POLL.value = {ScheduleType.POLL.value}")

    test_cases = []

    try:
        test_cases.append(test_s2())
        test_cases.append(test_s3())
        test_cases.append(test_s5())
        test_cases.append(test_s6())

        run_scan()
        results = check_results(test_cases)

        print("\n" + "=" * 80)
        print("  最终总结")
        print("=" * 80)
        success_count = sum(1 for v in results.values() if v)
        total_count = len(results)
        print(f"\n✅ 通过测试: {success_count}/{total_count}")

        for test_name, success in results.items():
            status = "✅" if success else "❌"
            print(f"{status} {test_name}")

        if success_count == total_count:
            print("\n🎉 所有测试通过！")

    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
