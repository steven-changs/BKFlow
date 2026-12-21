"""
检查 Celery 任务注册情况
"""
import os
import sys

# 加载 .env 文件
from env_loader import load_service_env
load_service_env('engine')

# 初始化 Django
import django
django.setup()

from django.conf import settings
from config import celery_app

print('=' * 80)
print('Celery 任务注册检查')
print('=' * 80)

# 1. 检查 INSTALLED_APPS
print('\n[1] 检查 INSTALLED_APPS 中的 pipeline 相关应用:')
print('-' * 80)
pipeline_apps = [app for app in settings.INSTALLED_APPS if 'pipeline' in app or 'bamboo' in app]
if pipeline_apps:
    for app in pipeline_apps:
        print(f'  OK: {app}')
else:
    print('  ERROR: 没有找到 pipeline 相关应用！')

# 2. 检查注册的任务
print('\n[2] 检查 Celery 注册的任务:')
print('-' * 80)
all_tasks = list(celery_app.tasks.keys())
pipeline_tasks = [t for t in all_tasks if 'pipeline' in t]

print(f'  总任务数: {len(all_tasks)}')
print(f'  Pipeline 任务数: {len(pipeline_tasks)}')

# 3. 检查关键任务是否存在
print('\n[3] 检查关键任务:')
print('-' * 80)
critical_tasks = [
    'pipeline.eri.celery.tasks.execute',
    'pipeline.eri.celery.tasks.schedule',
    'pipeline.engine.tasks.start',
    'pipeline.engine.tasks.dispatch',
]

for task in critical_tasks:
    if task in all_tasks:
        print(f'  OK: {task}')
    else:
        print(f'  ERROR: {task} - 未注册！')

# 4. 显示所有 pipeline 任务
if pipeline_tasks:
    print('\n[4] 所有 Pipeline 相关任务:')
    print('-' * 80)
    for task in sorted(pipeline_tasks):
        print(f'  - {task}')
else:
    print('\n[4] ERROR: 没有找到任何 Pipeline 任务！')

print('\n' + '=' * 80)
