"""
简单功能验证脚本 - 不需要完整 Django 环境
"""
import os
import sys

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# 模拟 Django settings
class MockSettings:
    BK_ADMIN_USERNAME = "admin"

# 替换 django.conf.settings
class MockConf:
    settings = MockSettings()

sys.modules['django.conf'] = MockConf()

# 导入我们的函数
from bkflow.utils.admin import get_admin_username, is_admin_username

print("=" * 60)
print("内置 admin 随机化功能验证")
print("=" * 60)

# 测试1：默认值
print("\n【测试1】get_admin_username() - 默认配置")
result = get_admin_username()
print(f"  结果: {result}")
print(f"  预期: admin")
print(f"  状态: {'✅ 通过' if result == 'admin' else '❌ 失败'}")

# 测试2：is_admin_username - 当前配置
print("\n【测试2】is_admin_username('admin') - 当前管理员")
result = is_admin_username('admin')
print(f"  结果: {result}")
print(f"  预期: True")
print(f"  状态: {'✅ 通过' if result is True else '❌ 失败'}")

# 测试3：is_admin_username - 历史遗留值 admin
print("\n【测试3】is_admin_username('admin') - 历史遗留")
result = is_admin_username('admin')
print(f"  结果: {result}")
print(f"  预期: True")
print(f"  状态: {'✅ 通过' if result is True else '❌ 失败'}")

# 测试4：is_admin_username - 历史遗留值 bk_admin
print("\n【测试4】is_admin_username('bk_admin') - 历史遗留")
result = is_admin_username('bk_admin')
print(f"  结果: {result}")
print(f"  预期: True")
print(f"  状态: {'✅ 通过' if result is True else '❌ 失败'}")

# 测试5：is_admin_username - 普通用户
print("\n【测试5】is_admin_username('zhangsan') - 普通用户")
result = is_admin_username('zhangsan')
print(f"  结果: {result}")
print(f"  预期: False")
print(f"  状态: {'✅ 通过' if result is False else '❌ 失败'}")

# 测试6：is_admin_username - None
print("\n【测试6】is_admin_username(None) - 空值")
result = is_admin_username(None)
print(f"  结果: {result}")
print(f"  预期: False")
print(f"  状态: {'✅ 通过' if result is False else '❌ 失败'}")

# 测试7：is_admin_username - 空字符串
print("\n【测试7】is_admin_username('') - 空字符串")
result = is_admin_username('')
print(f"  结果: {result}")
print(f"  预期: False")
print(f"  状态: {'✅ 通过' if result is False else '❌ 失败'}")

# 测试8：配置值变化
print("\n【测试8】模拟配置 BK_ADMIN_USERNAME=bk_admin_xyz")
MockSettings.BK_ADMIN_USERNAME = "bk_admin_xyz"
result = get_admin_username()
print(f"  结果: {result}")
print(f"  预期: bk_admin_xyz")
print(f"  状态: {'✅ 通过' if result == 'bk_admin_xyz' else '❌ 失败'}")

# 测试9：新配置下的管理员判断
print("\n【测试9】is_admin_username('bk_admin_xyz') - 新配置的管理员")
result = is_admin_username('bk_admin_xyz')
print(f"  结果: {result}")
print(f"  预期: True")
print(f"  状态: {'✅ 通过' if result is True else '❌ 失败'}")

# 测试10：新配置下仍然兼容历史值
print("\n【测试10】is_admin_username('admin') - 新配置下仍兼容历史值")
result = is_admin_username('admin')
print(f"  结果: {result}")
print(f"  预期: True")
print(f"  状态: {'✅ 通过' if result is True else '❌ 失败'}")

# 测试11：环境变量名验证
print("\n【测试11】验证环境变量名使用 BKPAAS_ADMIN_USERNAME（驼峰命名）")
import env as env_module
# 检查源码中使用的环境变量名
import inspect
source = inspect.getsource(env_module)
if 'os.getenv("BKPAAS_ADMIN_USERNAME"' in source:
    print("  结果: 使用 BKPAAS_ADMIN_USERNAME（驼峰命名）")
    print("  预期: 符合平台约定")
    print("  状态: ✅ 通过")
elif 'os.getenv("BK_ADMIN_USERNAME"' in source:
    print("  结果: 使用 BK_ADMIN_USERNAME（大写下划线）")
    print("  预期: BKPAAS_ADMIN_USERNAME（驼峰命名）")
    print("  状态: ❌ 失败 - 不符合平台约定！")
else:
    print("  结果: 未找到环境变量读取")
    print("  状态: ⚠️ 警告")

print("\n" + "=" * 60)
print("✅ 所有测试完成")
print("=" * 60)

