================================================================
容器内 KMS 解密诊断方案
================================================================

【问题分析】
- INTERFACE_APP_INTERNAL_TOKEN1 在容器的 os.environ 中不存在
- 根据代码，这个变量应该通过 KMS 解密后注入到 os.environ
- wsgi.py 中有 KMS 解密逻辑，但似乎没有执行或执行失败

【KMS 解密流程】
1. PaaS 平台注入：/etc/secrets/envelope 和 /etc/secrets/private-key
2. wsgi.py 启动时调用 decrypt_kms_secrets()
3. 从文件读取信封和私钥
4. 使用 bk_kms.decrypt() 解密
5. 解密后的 JSON 中 env 字段的内容写入 os.environ

【诊断步骤】

## 步骤1：检查 KMS 相关文件是否存在

cat > /tmp/check_kms_files.sh << 'EOF'
#!/bin/bash
echo "====== 检查 KMS 文件 ======"
echo ""
echo "1. 检查 /etc/secrets 目录:"
ls -la /etc/secrets/ 2>&1

echo ""
echo "2. 检查 envelope 文件:"
if [ -f /etc/secrets/envelope ]; then
    echo "✅ envelope 文件存在"
    echo "文件大小: $(stat -c%s /etc/secrets/envelope) bytes"
    echo "文件前100字符: $(head -c 100 /etc/secrets/envelope)"
else
    echo "❌ envelope 文件不存在"
fi

echo ""
echo "3. 检查 private-key 文件:"
if [ -f /etc/secrets/private-key ]; then
    echo "✅ private-key 文件存在"
    echo "文件大小: $(stat -c%s /etc/secrets/private-key) bytes"
else
    echo "❌ private-key 文件不存在"
fi
EOF

chmod +x /tmp/check_kms_files.sh
/tmp/check_kms_files.sh

## 步骤2：手动测试 KMS 解密

cat > /tmp/test_kms_decrypt.py << 'EOF'
#!/usr/bin/env python
# -*- coding: utf-8 -*-
import os
import json
from pathlib import Path

print("=" * 70)
print("手动测试 KMS 解密")
print("=" * 70)

# 检查 KMS 是否启用
kms_enabled = os.environ.get('BKPAAS_KMS_ENABLED', '')
print(f"\n1. BKPAAS_KMS_ENABLED = {kms_enabled}")

if kms_enabled != 'true':
    print("⚠️  KMS 未启用，解密不会执行")
    exit(0)

# 检查文件
secrets_root = Path("/etc/secrets")
envelope_file = secrets_root / "envelope"
private_key_file = secrets_root / "private-key"

print(f"\n2. 检查文件:")
print(f"   envelope: {envelope_file.exists()}")
print(f"   private-key: {private_key_file.exists()}")

if not envelope_file.exists() or not private_key_file.exists():
    print("❌ KMS 文件不存在，无法解密")
    exit(1)

# 尝试解密
try:
    from bk_kms import decrypt
    print("\n3. ✅ bk_kms 模块导入成功")
    
    envelope = envelope_file.read_text(encoding="utf-8").strip()
    private_key = private_key_file.read_text(encoding="utf-8").strip()
    
    print(f"\n4. 读取文件:")
    print(f"   envelope 长度: {len(envelope)}")
    print(f"   private_key 长度: {len(private_key)}")
    
    # 解密
    plaintext = decrypt(envelope=envelope, private_key=private_key)
    print("\n5. ✅ 解密成功")
    
    # 解析 JSON
    config = json.loads(plaintext)
    print(f"\n6. ✅ JSON 解析成功")
    
    # 查看结构
    print(f"\n7. 解密后的配置结构:")
    print(f"   顶层键: {list(config.keys())}")
    
    env_vars = config.get("env", {})
    print(f"\n8. env 字段中的变量 ({len(env_vars)} 个):")
    for key in sorted(env_vars.keys()):
        value = env_vars[key]
        display = value[:10] + "..." if len(value) > 10 else value
        print(f"   - {key} = {display}")
    
    # 检查目标变量
    print(f"\n9. 检查目标变量:")
    target = "INTERFACE_APP_INTERNAL_TOKEN1"
    if target in env_vars:
        print(f"   ✅ {target} 存在于解密结果中")
        print(f"   值: {env_vars[target][:20]}...")
    else:
        print(f"   ❌ {target} 不存在于解密结果中")
        print(f"   可用的变量: {list(env_vars.keys())}")
    
except ImportError as e:
    print(f"\n❌ 无法导入 bk_kms: {e}")
except Exception as e:
    print(f"\n❌ 解密失败: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 70)
EOF

python /tmp/test_kms_decrypt.py

## 步骤3：检查 wsgi.py 是否执行了解密

cat > /tmp/check_wsgi_execution.py << 'EOF'
#!/usr/bin/env python
# -*- coding: utf-8 -*-
import os

print("=" * 70)
print("检查 wsgi.py 中的解密逻辑")
print("=" * 70)

print("\n1. 检查触发条件:")
kms_enabled = os.environ.get('BKPAAS_KMS_ENABLED', '')
local_test = os.environ.get('LOCAL_KMS_TEST', '')

print(f"   BKPAAS_KMS_ENABLED = '{kms_enabled}'")
print(f"   LOCAL_KMS_TEST = '{local_test}'")

if kms_enabled == 'true':
    print("\n   ✅ 应该执行生产环境 KMS 解密")
    print("   执行代码: from bkflow.contrib.kms import decrypt_kms_secrets; decrypt_kms_secrets()")
elif local_test == 'true':
    print("\n   ✅ 应该执行本地模拟解密")
else:
    print("\n   ❌ 两个条件都不满足，不会执行解密")

print("\n2. 测试导入和执行解密:")
if kms_enabled == 'true':
    try:
        from bkflow.contrib.kms import decrypt_kms_secrets
        print("   ✅ 成功导入 decrypt_kms_secrets")
        
        # 注意：这里不实际执行，因为可能已经执行过了
        print("   提示: 如果要重新执行解密，需要重启应用")
    except Exception as e:
        print(f"   ❌ 导入失败: {e}")

print("\n" + "=" * 70)
EOF

python /tmp/check_wsgi_execution.py

================================================================
预期结果
================================================================

【情况1】/etc/secrets 文件不存在
→ PaaS 平台 KMS 未正确配置
→ 需要联系平台管理员检查 KMS 配置

【情况2】文件存在，但解密失败
→ 检查 bk_kms SDK 是否正确安装
→ 检查私钥和信封是否匹配

【情况3】解密成功，但 INTERFACE_APP_INTERNAL_TOKEN1 不在结果中
→ PaaS 平台配置的环境变量中没有这个变量
→ 需要在 PaaS 平台的"环境变量"中添加并标记为"敏感"

【情况4】解密成功且变量存在，但 os.environ 中没有
→ wsgi.py 的解密逻辑没有执行
→ 需要检查应用启动方式和日志

================================================================
