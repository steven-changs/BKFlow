"""
测试管理员用户名随机化配置
验证多租户和单租户模式下的默认值
"""

import os
import sys

# 测试场景1：单租户模式 + 未配置 → 默认 "admin"
print("=" * 60)
print("测试场景1：单租户模式 + 未配置")
print("=" * 60)
os.environ.pop("BKPAAS_MULTI_TENANT_MODE", None)
os.environ.pop("ENABLE_MULTI_TENANT_MODE", None)
os.environ.pop("BK_ADMIN_USERNAME", None)
os.environ.pop("BKPAAS_ADMIN_USERNAME", None)

# 重新加载env模块
if "env" in sys.modules:
    del sys.modules["env"]
import env

print(f"ENABLE_MULTI_TENANT_MODE: {env.ENABLE_MULTI_TENANT_MODE}")
print(f"BK_ADMIN_USERNAME: {env.BK_ADMIN_USERNAME}")
print(f"预期值: admin")
print(f"结果: {'✅ 通过' if env.BK_ADMIN_USERNAME == 'admin' else '❌ 失败'}")
print()

# 测试场景2：多租户模式 + 未配置 → 默认 "bk_admin"
print("=" * 60)
print("测试场景2：多租户模式 + 未配置")
print("=" * 60)
os.environ["BKPAAS_MULTI_TENANT_MODE"] = "true"
os.environ.pop("BK_ADMIN_USERNAME", None)
os.environ.pop("BKPAAS_ADMIN_USERNAME", None)

if "env" in sys.modules:
    del sys.modules["env"]
import env

print(f"ENABLE_MULTI_TENANT_MODE: {env.ENABLE_MULTI_TENANT_MODE}")
print(f"BK_ADMIN_USERNAME: {env.BK_ADMIN_USERNAME}")
print(f"预期值: bk_admin")
print(f"结果: {'✅ 通过' if env.BK_ADMIN_USERNAME == 'bk_admin' else '❌ 失败'}")
print()

# 测试场景3：单租户模式 + 配置随机化 → 使用配置值
print("=" * 60)
print("测试场景3：单租户模式 + 配置随机化")
print("=" * 60)
os.environ.pop("BKPAAS_MULTI_TENANT_MODE", None)
os.environ.pop("ENABLE_MULTI_TENANT_MODE", None)
os.environ["BKPAAS_ADMIN_USERNAME"] = "bk_admin_xyz789"

if "env" in sys.modules:
    del sys.modules["env"]
import env

print(f"ENABLE_MULTI_TENANT_MODE: {env.ENABLE_MULTI_TENANT_MODE}")
print(f"BK_ADMIN_USERNAME: {env.BK_ADMIN_USERNAME}")
print(f"预期值: bk_admin_xyz789")
print(f"结果: {'✅ 通过' if env.BK_ADMIN_USERNAME == 'bk_admin_xyz789' else '❌ 失败'}")
print()

# 测试场景4：多租户模式 + 已配置 → 使用配置值
print("=" * 60)
print("测试场景4：多租户模式 + 已配置")
print("=" * 60)
os.environ["BKPAAS_MULTI_TENANT_MODE"] = "true"
os.environ["BKPAAS_ADMIN_USERNAME"] = "bk_admin_abc123"

if "env" in sys.modules:
    del sys.modules["env"]
import env

print(f"ENABLE_MULTI_TENANT_MODE: {env.ENABLE_MULTI_TENANT_MODE}")
print(f"BK_ADMIN_USERNAME: {env.BK_ADMIN_USERNAME}")
print(f"预期值: bk_admin_abc123")
print(f"结果: {'✅ 通过' if env.BK_ADMIN_USERNAME == 'bk_admin_abc123' else '❌ 失败'}")
print()

# 测试场景5：BK_ADMIN_USERNAME（大写）优先级更高
print("=" * 60)
print("测试场景5：BK_ADMIN_USERNAME 优先级测试")
print("=" * 60)
os.environ["BK_ADMIN_USERNAME"] = "priority_admin"
os.environ["BKPAAS_ADMIN_USERNAME"] = "lower_priority"

if "env" in sys.modules:
    del sys.modules["env"]
import env

print(f"BK_ADMIN_USERNAME 环境变量: priority_admin")
print(f"BKPAAS_ADMIN_USERNAME 环境变量: lower_priority")
print(f"实际值: {env.BK_ADMIN_USERNAME}")
print(f"预期值: priority_admin")
print(f"结果: {'✅ 通过' if env.BK_ADMIN_USERNAME == 'priority_admin' else '❌ 失败'}")
print()

print("=" * 60)
print("所有测试完成！")
print("=" * 60)
