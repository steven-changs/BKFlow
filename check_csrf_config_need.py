"""
CSRF_TRUSTED_ORIGINS 配置决策分析
各环境是否需要配置的判断依据
"""

print("="*70)
print("各环境配置需求分析")
print("="*70)

environments = {
    'config/dev.py': {
        '用途': '本地开发环境',
        '运行方式': 'python manage.py runserver',
        '访问方式': 'http://localhost:8000 或 http://127.0.0.1:8000',
        '是否跨域': '通常不跨域（前后端同域）',
        '是否需要': '❓ 取决于开发场景',
        '建议': '如果本地前端独立运行（如 Vue/React dev server），需要配置',
        '配置示例': '''
CSRF_TRUSTED_ORIGINS = [
    "http://localhost:8080",  # 前端 dev server
    "http://127.0.0.1:8080",
]
'''
    },

    'config/stag.py': {
        '用途': '预发布环境（测试环境）',
        '运行方式': 'PaaS 容器部署',
        '访问方式': 'https://apps.paas3-dev.bktencent.com',
        '是否跨域': '✅ 是（前端页面请求后端 API）',
        '是否需要': '✅ 必须配置',
        '建议': '必须添加，否则容器部署后报 403',
        '配置示例': '''
CSRF_TRUSTED_ORIGINS = [
    "https://apps.paas3-dev.bktencent.com",
    "http://apps.paas3-dev.bktencent.com",
]
'''
    },

    'config/prod.py': {
        '用途': '生产环境',
        '运行方式': 'PaaS 容器部署',
        '访问方式': 'https://apps.paas3.bktencent.com',
        '是否跨域': '✅ 是（前端页面请求后端 API）',
        '是否需要': '✅ 必须配置',
        '建议': '必须添加，否则生产环境报 403',
        '配置示例': '''
CSRF_TRUSTED_ORIGINS = [
    "https://apps.paas3.bktencent.com",
    "http://apps.paas3.bktencent.com",
]
'''
    },
}

for config_file, info in environments.items():
    print(f"\n{'='*70}")
    print(f"配置文件: {config_file}")
    print('='*70)
    for key, value in info.items():
        if key != '配置示例':
            print(f"{key:12s}: {value}")

    if '配置示例' in info:
        print(f"\n配置示例:")
        print(info['配置示例'])

print("\n" + "="*70)
print("总结建议")
print("="*70)

summary = """
✅ 必须配置：
  - config/stag.py   (预发布环境)
  - config/prod.py   (生产环境)
  → 原因: PaaS 容器部署，前端和后端通过反向代理，必有 Origin 头

🟡 视情况配置：
  - config/dev.py    (本地开发)
  → 场景1: 前后端一起运行（manage.py runserver）→ 不需要
  → 场景2: 前端独立开发服务器（npm run dev）→ 需要
  → 场景3: 使用 Postman/curl 测试 → 不需要

推荐做法：
  1. stag.py 和 prod.py → 立即添加（已添加 ✓）
  2. dev.py → 按需添加：
     - 如果你本地开发时前端独立运行 → 添加
     - 如果你只用 Django 渲染模板或 API 测试 → 不需要

检查方法：
  如果你在本地看到类似的 403 CSRF 错误 → 需要添加
  如果本地开发一切正常 → 不需要添加
"""

print(summary)

print("\n" + "="*70)
print("当前状态检查")
print("="*70)

import os
import re

config_files = ['config/dev.py', 'config/stag.py', 'config/prod.py']

for config_file in config_files:
    if not os.path.exists(config_file):
        print(f"{config_file:20s}: ✗ 文件不存在")
        continue

    with open(config_file, 'r', encoding='utf-8') as f:
        content = f.read()

    has_config = 'CSRF_TRUSTED_ORIGINS' in content and '# CSRF_TRUSTED_ORIGINS' not in content

    if has_config:
        print(f"{config_file:20s}: ✅ 已配置")
    else:
        print(f"{config_file:20s}: ✗ 未配置")
