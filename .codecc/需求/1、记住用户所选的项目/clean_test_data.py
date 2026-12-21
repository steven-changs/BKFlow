# -*- coding: utf-8 -*-
"""
清理用户偏好设置中的测试数据
"""
import os
import sys
import django

# 设置控制台编码为 UTF-8
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# 设置 Django 环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.dev')
django.setup()

from bkflow.interface.models import UserPreference

def clean_test_data():
    print("=" * 60)
    print("清理用户偏好设置中的测试数据")
    print("=" * 60)

    # 获取 admin 用户的偏好设置
    try:
        preference = UserPreference.objects.get(username="admin")
        print(f"\n当前数据:")
        print(f"  用户名: {preference.username}")
        print(f"  空间ID: {preference.last_selected_space_id}")
        print(f"  preferences: {preference.preferences}")

        # 清理 preferences 字段，保留 last_selected_space_id
        preference.preferences = {}
        preference.save()

        print(f"\n✓ 清理成功！")
        print(f"  用户名: {preference.username}")
        print(f"  空间ID: {preference.last_selected_space_id}")
        print(f"  preferences: {preference.preferences}")

    except UserPreference.DoesNotExist:
        print("✗ 未找到 admin 用户的偏好设置")

    print("\n" + "=" * 60)

if __name__ == '__main__':
    clean_test_data()
