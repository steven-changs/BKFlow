#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
修复 Process 13 的时间问题
"""
import os
import sys
from datetime import timedelta

project_root = r'D:\program\project\BAK1\BKFLOW-KMS\BKFlow'
sys.path.insert(0, project_root)

# 加载 .env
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

from pipeline.eri.models import Process, State
from pipeline.contrib.diagnostics.models import DiagnosticScanCursor

print("修复 Process 13 的时间...")
print()

try:
    # 获取 Process 13
    p = Process.objects.get(id=13)
    state = State.objects.get(node_id=p.current_node_id)

    print(f"修复前:")
    print(f"  Heartbeat: {p.last_heartbeat}")
    print(f"  Archived: {state.archived_time}")
    print(f"  Heartbeat < Archived: {p.last_heartbeat < state.archived_time}")
    print()

    # 让 heartbeat 早于 archived_time
    new_heartbeat = state.archived_time - timedelta(seconds=20)
    p.last_heartbeat = new_heartbeat
    p.save()

    print(f"修复后:")
    print(f"  Heartbeat: {new_heartbeat}")
    print(f"  Archived: {state.archived_time}")
    print(f"  Heartbeat < Archived: {new_heartbeat < state.archived_time}")
    print()

    # 删除扫描游标
    deleted = DiagnosticScanCursor.objects.all().delete()
    print(f"✅ 已删除 {deleted[0]} 个扫描游标")
    print()

    # 触发扫描
    print("触发扫描...")
    from pipeline.contrib.diagnostics.signature_scan import scan_signatures
    result = scan_signatures()
    print("✅ 扫描完成")
    print()

    # 检查结果
    from pipeline.contrib.diagnostics.models import DiagnosticCase
    cases = DiagnosticCase.objects.filter(
        root_pipeline_id=p.root_pipeline_id,
        stuck_type='execute_dispatch_lost'
    )

    if cases.exists():
        print(f"🎉 成功检测到 {cases.count()} 个 S1 案例!")
        for case in cases:
            print(f"  Case #{case.id}: {case.message}")
    else:
        print("⚠️  未检测到 S1")

except Exception as e:
    print(f"❌ 错误: {e}")
    import traceback
    traceback.print_exc()
