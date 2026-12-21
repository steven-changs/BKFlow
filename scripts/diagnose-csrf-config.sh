#!/bin/bash
# 容器内诊断脚本 - 检查 CSRF 配置是否生效

echo "========================================================================"
echo "CSRF 配置诊断脚本"
echo "========================================================================"

echo ""
echo "1. 检查环境变量"
echo "------------------------------------------------------------------------"
echo "BKPAAS_URL: ${BKPAAS_URL:-未设置}"
echo "BKAPP_CSRF_TRUSTED_ORIGINS: ${BKAPP_CSRF_TRUSTED_ORIGINS:-未设置}"
echo "BKAPP_ALLOWED_HOSTS: ${BKAPP_ALLOWED_HOSTS:-未设置}"
echo "BKPAAS_ENVIRONMENT: ${BKPAAS_ENVIRONMENT:-未设置}"
echo "DJANGO_SETTINGS_MODULE: ${DJANGO_SETTINGS_MODULE:-未设置}"

echo ""
echo "2. 检查配置文件是否存在新代码"
echo "------------------------------------------------------------------------"
echo "检查 config/stag.py 中是否包含环境变量读取代码:"
grep -A 3 "BKAPP_CSRF_TRUSTED_ORIGINS" /app/config/stag.py | head -5

echo ""
echo "3. 检查 Django 配置加载情况"
echo "------------------------------------------------------------------------"
# 尝试加载 Django 配置
python << 'PYTHON_EOF'
import os
import sys

# 设置环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.stag')

try:
    import django
    django.setup()
    from django.conf import settings

    print("✓ Django 配置加载成功")
    print(f"Django Version: {django.get_version()}")
    print(f"Settings Module: {settings.SETTINGS_MODULE}")

    # 检查 CSRF_TRUSTED_ORIGINS
    if hasattr(settings, 'CSRF_TRUSTED_ORIGINS'):
        print(f"\n✓ CSRF_TRUSTED_ORIGINS 已配置:")
        for origin in settings.CSRF_TRUSTED_ORIGINS:
            print(f"  - {origin}")
    else:
        print("\n✗ CSRF_TRUSTED_ORIGINS 未配置")

    # 检查 ALLOWED_HOSTS
    if hasattr(settings, 'ALLOWED_HOSTS'):
        print(f"\n✓ ALLOWED_HOSTS 已配置:")
        for host in settings.ALLOWED_HOSTS:
            print(f"  - {host}")
    else:
        print("\n✗ ALLOWED_HOSTS 未配置")

except Exception as e:
    print(f"✗ Django 配置加载失败: {e}")
    import traceback
    traceback.print_exc()
PYTHON_EOF

echo ""
echo "========================================================================"
echo "诊断完成"
echo "========================================================================"
