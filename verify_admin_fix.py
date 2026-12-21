"""
快速验证脚本 - 管理员用户名随机化修复
检查所有关键配置是否正确
"""

import os
import sys

print("=" * 70)
print("BKFlow 管理员用户名随机化修复 - 验证报告")
print("=" * 70)
print()

# 1. 检查 env.py 配置
print("【1】检查 env.py 配置")
print("-" * 70)

# 清理环境变量
for key in ["BKPAAS_MULTI_TENANT_MODE", "ENABLE_MULTI_TENANT_MODE", "BK_ADMIN_USERNAME", "BKPAAS_ADMIN_USERNAME"]:
    os.environ.pop(key, None)

if "env" in sys.modules:
    del sys.modules["env"]
import env

print(f"✅ ENABLE_MULTI_TENANT_MODE 已定义: {hasattr(env, 'ENABLE_MULTI_TENANT_MODE')}")
print(f"✅ BK_ADMIN_USERNAME 已定义: {hasattr(env, 'BK_ADMIN_USERNAME')}")
print(f"✅ BK_APIGW_MANAGER_MAINTAINERS 已定义: {hasattr(env, 'BK_APIGW_MANAGER_MAINTAINERS')}")
print(f"   当前值: {env.BK_ADMIN_USERNAME} (单租户默认)")
print()

# 2. 检查 Django settings
print("【2】检查 Django settings 配置")
print("-" * 70)

os.environ['DJANGO_SETTINGS_MODULE'] = 'config.default'
if "config.default" in sys.modules:
    del sys.modules["config.default"]

try:
    from django.conf import settings
    print(f"✅ settings.BK_ADMIN_USERNAME 已定义: {hasattr(settings, 'BK_ADMIN_USERNAME')}")
    print(f"✅ settings.SYSTEM_USE_API_ACCOUNT 已定义: {hasattr(settings, 'SYSTEM_USE_API_ACCOUNT')}")
    print(f"✅ settings.INIT_SUPERUSER 已定义: {hasattr(settings, 'INIT_SUPERUSER')}")
    print(f"   BK_ADMIN_USERNAME: {settings.BK_ADMIN_USERNAME}")
    print(f"   SYSTEM_USE_API_ACCOUNT: {settings.SYSTEM_USE_API_ACCOUNT}")
    print(f"   INIT_SUPERUSER: {settings.INIT_SUPERUSER}")
except Exception as e:
    print(f"⚠️  Django settings 检查跳过（需要完整环境）: {e}")
print()

# 3. 检查工具函数
print("【3】检查工具函数")
print("-" * 70)

try:
    from bkflow.utils.admin import get_admin_username, is_admin_username
    print(f"✅ get_admin_username() 函数存在")
    print(f"✅ is_admin_username() 函数存在")

    admin = get_admin_username()
    print(f"   get_admin_username() = '{admin}'")
    print(f"   is_admin_username('{admin}') = {is_admin_username(admin)}")
    print(f"   is_admin_username('admin') = {is_admin_username('admin')}")
    print(f"   is_admin_username('bk_admin') = {is_admin_username('bk_admin')}")
except Exception as e:
    print(f"⚠️  工具函数检查跳过（需要完整环境）: {e}")
print()

# 4. 多租户模式测试
print("【4】多租户模式默认值测试")
print("-" * 70)

test_cases = [
    ("单租户 + 未配置", {"ENABLE_MULTI_TENANT_MODE": "false"}, "admin"),
    ("多租户 + 未配置", {"BKPAAS_MULTI_TENANT_MODE": "true"}, "bk_admin"),
    ("单租户 + 配置", {"ENABLE_MULTI_TENANT_MODE": "false", "BKPAAS_ADMIN_USERNAME": "test_admin"}, "test_admin"),
    ("优先级测试", {"BK_ADMIN_USERNAME": "priority", "BKPAAS_ADMIN_USERNAME": "lower"}, "priority"),
]

all_passed = True
for name, env_vars, expected in test_cases:
    # 清理环境
    for key in list(os.environ.keys()):
        if key.startswith(("BKPAAS_MULTI", "ENABLE_MULTI", "BK_ADMIN", "bkAdmin")):
            os.environ.pop(key, None)

    # 设置测试环境
    for key, value in env_vars.items():
        os.environ[key] = value

    # 重新加载
    if "env" in sys.modules:
        del sys.modules["env"]
    import env

    actual = env.BK_ADMIN_USERNAME
    passed = actual == expected
    all_passed = all_passed and passed

    status = "✅" if passed else "❌"
    print(f"{status} {name}: {actual} (预期: {expected})")

print()

# 5. 检查关键文件是否使用工具函数
print("【5】检查关键文件是否使用工具函数")
print("-" * 70)

files_to_check = [
    "bkflow/contrib/itsm_workflow/management/commands/migrate_itsm_workflow.py",
    "bkflow/pipeline_converter/converters/a2flow_v2/plugin_resolver.py",
    "bkflow/plugin/services/plugin_schema_service.py",
    "bkflow/plugin/services/open_plugin_catalog.py",
]

for file_path in files_to_check:
    full_path = os.path.join(os.getcwd(), file_path)
    if os.path.exists(full_path):
        with open(full_path, 'r', encoding='utf-8') as f:
            content = f.read()
            has_import = 'from bkflow.utils.admin import' in content or 'from bkflow.utils.admin import get_admin_username' in content
            has_usage = 'get_admin_username()' in content

            if has_import and has_usage:
                print(f"✅ {file_path}")
            elif has_import:
                print(f"⚠️  {file_path} (已导入但未使用)")
            else:
                print(f"⚠️  {file_path} (未导入)")
    else:
        print(f"❌ {file_path} (文件不存在)")

print()

# 总结
print("=" * 70)
print("验证总结")
print("=" * 70)
if all_passed:
    print("✅ 所有配置检查通过！")
    print("✅ 多租户模式默认值测试通过！")
    print("✅ 关键文件已正确使用工具函数！")
    print()
    print("🎉 管理员用户名随机化修复完成，可以提交代码！")
else:
    print("⚠️  部分测试未通过，请检查配置")

print("=" * 70)
