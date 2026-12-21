#!/bin/bash
# 容器中 KMS 解密测试脚本
# 用途：在容器中测试 KMS 解密功能是否正常

# 创建 Python 测试脚本
cat > /tmp/test_kms_in_container1.py << 'EOF'
#!/usr/bin/env python3
"""
测试在容器环境中 KMS 解密是否正常工作
"""

import os
import sys

print("=" * 60)
print("KMS 解密测试 - 容器环境")
print("=" * 60)

# 1. 检查 KMS 开关
print("\n[步骤 1] 检查 KMS 环境变量")
kms_enabled = os.environ.get('BKPAAS_KMS_ENABLED', '')
print(f"  BKPAAS_KMS_ENABLED = {kms_enabled}")

if kms_enabled != 'true':
    print("  [WARNING] KMS 未启用")
    sys.exit(1)

# 2. 检查 KMS 密钥文件
print("\n[步骤 2] 检查 KMS 密钥文件")
import os.path
if os.path.exists('/etc/secrets/envelope'):
    print("  ✅ /etc/secrets/envelope 存在")
else:
    print("  ❌ /etc/secrets/envelope 不存在")

if os.path.exists('/etc/secrets/private-key'):
    print("  ✅ /etc/secrets/private-key 存在")
else:
    print("  ❌ /etc/secrets/private-key 不存在")

# 3. 导入 KMS 模块
print("\n[步骤 3] 导入 KMS 模块")
try:
    from bkflow.contrib.kms import decrypt_kms_secrets
    print("  ✅ KMS 模块导入成功")
except Exception as e:
    print(f"  ❌ KMS 模块导入失败: {e}")
    sys.exit(1)

# 4. 执行解密
print("\n[步骤 4] 执行 KMS 解密")
try:
    decrypt_kms_secrets()
    print("  ✅ KMS 解密执行成功")
except Exception as e:
    print(f"  ❌ KMS 解密失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# 5. 检查环境变量
print("\n[步骤 5] 检查解密后的环境变量")
vars_to_check = [
    'APP_INTERNAL_TOKEN',
    'BKFLOW_DEFAULT_CALLBACK_KEY'
]

found_count = 0
for var_name in vars_to_check:
    value = os.environ.get(var_name, '')
    if value:
        print(f"  ✅ {var_name} = {value[:20]}..." if len(value) > 20 else f"  ✅ {var_name} = {value}")
        found_count += 1
    else:
        print(f"  ❌ {var_name} = NOT SET")

# 6. 总结
print("\n" + "=" * 60)
print(f"解密结果: {found_count}/{len(vars_to_check)} 个变量解密成功")
print("=" * 60)

if found_count > 0:
    print("\n✅ KMS 解密功能正常！")
    print("问题在于：解密代码需要在进程启动时（wsgi.py/config/__init__.py）执行")
    print("而不是在这个测试脚本中执行")
else:
    print("\n❌ KMS 解密失败，可能的原因：")
    print("  1. KMS 密钥文件配置错误")
    print("  2. KMS 服务不可用")
    print("  3. 平台未配置敏感变量")
EOF

# 运行测试脚本
python3 /tmp/test_kms_in_container1.py
