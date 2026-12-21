# -*- coding: utf-8 -*-
"""
测试用户偏好设置功能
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

def test_user_preference():
    print("=" * 60)
    print("测试用户偏好设置功能")
    print("=" * 60)

    # 测试数据
    test_username = "admin"
    test_space_id = 1

    # 1. 测试创建用户偏好
    print("\n[测试1] 创建用户偏好设置")
    preference, created = UserPreference.objects.update_or_create(
        username=test_username,
        defaults={"last_selected_space_id": test_space_id}
    )
    print(f"✓ {'创建' if created else '更新'}成功")
    print(f"  用户名: {preference.username}")
    print(f"  空间ID: {preference.last_selected_space_id}")
    print(f"  创建时间: {preference.create_at}")
    print(f"  更新时间: {preference.update_at}")

    # 2. 测试获取用户偏好
    print("\n[测试2] 获取用户偏好设置")
    try:
        preference = UserPreference.objects.get(username=test_username)
        print(f"✓ 获取成功")
        print(f"  用户名: {preference.username}")
        print(f"  空间ID: {preference.last_selected_space_id}")
    except UserPreference.DoesNotExist:
        print("✗ 用户偏好设置不存在")

    # 3. 测试更新用户偏好
    print("\n[测试3] 更新用户偏好设置")
    new_space_id = 2
    preference, created = UserPreference.objects.update_or_create(
        username=test_username,
        defaults={"last_selected_space_id": new_space_id}
    )
    print(f"✓ 更新成功")
    print(f"  用户名: {preference.username}")
    print(f"  旧空间ID: {test_space_id}")
    print(f"  新空间ID: {preference.last_selected_space_id}")

    # 4. 测试查询所有用户偏好
    print("\n[测试4] 查询所有用户偏好设置")
    all_preferences = UserPreference.objects.all()
    print(f"✓ 共有 {all_preferences.count()} 条记录")
    for pref in all_preferences:
        print(f"  - {pref.username}: 空间ID={pref.last_selected_space_id}")

    # 5. 测试 preferences JSON 字段
    print("\n[测试5] 测试 preferences JSON 字段")
    preference.preferences = {
        "theme": "dark",
        "language": "zh-cn"
    }
    preference.save()
    print(f"✓ JSON 字段保存成功")
    print(f"  preferences: {preference.preferences}")

    # 重新获取验证
    preference = UserPreference.objects.get(username=test_username)
    print(f"✓ JSON 字段读取成功")
    print(f"  preferences: {preference.preferences}")

    print("\n" + "=" * 60)
    print("所有测试完成！")
    print("=" * 60)

if __name__ == '__main__':
    test_user_preference()
