"""
测试 Celery Worker 能否找到任务
"""
import os
from env_loader import load_service_env

# 加载环境变量
load_service_env("celery_worker")

print("\n" + "="*80)
print("测试 Celery 能否找到 pipeline.eri.celery.tasks.execute")
print("="*80)

# 验证环境变量
print("\n[1] 环境变量检查:")
print(f"  BKFLOW_MODULE_TYPE: {os.environ.get('BKFLOW_MODULE_TYPE')}")
print(f"  DJANGO_SETTINGS_MODULE: {os.environ.get('DJANGO_SETTINGS_MODULE')}")
print(f"  CELERY_BROKER_URL: {os.environ.get('CELERY_BROKER_URL')}")

# 初始化 Django 和 Celery
print("\n[2] 初始化 Django...")
import django
django.setup()

print("\n[3] 导入 Celery App...")
from config import celery_app

print("\n[4] 检查任务注册:")
target_task = 'pipeline.eri.celery.tasks.execute'
if target_task in celery_app.tasks:
    print(f"  OK: {target_task} 已注册")
else:
    print(f"  ERROR: {target_task} 未注册")
    print(f"  已注册的任务数: {len(celery_app.tasks)}")

print("\n[5] 模拟 Worker 查找任务:")
try:
    task = celery_app.tasks[target_task]
    print(f"  OK: Worker 可以找到任务: {task}")
except KeyError as e:
    print(f"  ERROR: Worker 无法找到任务: {e}")

print("\n" + "="*80)
