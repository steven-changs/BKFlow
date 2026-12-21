"""
本地测试用的 KMS 模拟解密函数
"""
import os


def mock_decrypt_kms_secrets():
    """
    模拟 KMS 解密功能（用于本地测试）

    将环境变量中的 [ENCRYPTED] 标记替换为 [DECRYPTED]
    """
    print("=" * 60)
    print("[KMS MOCK] 开始模拟解密...")
    print("=" * 60)

    # 需要处理的环境变量
    vars_to_decrypt = [
        'APP_INTERNAL_TOKEN',
        'INTERFACE_APP_INTERNAL_TOKEN',
        'BKFLOW_DEFAULT_CALLBACK_KEY',
    ]

    decrypted_count = 0

    for var_name in vars_to_decrypt:
        original_value = os.environ.get(var_name, '')

        if original_value:
            # 检查是否包含 [ENCRYPTED] 标记
            if '[ENCRYPTED]' in original_value:
                # 模拟解密：将 [ENCRYPTED] 替换为 [DECRYPTED]
                decrypted_value = original_value.replace('[ENCRYPTED]', '[DECRYPTED]')
                os.environ[var_name] = decrypted_value
                decrypted_count += 1
                print(f"  ✅ {var_name}: {original_value} → {decrypted_value}")
            else:
                print(f"  ⚠️  {var_name}: 已存在但无 [ENCRYPTED] 标记")
        else:
            print(f"  ❌ {var_name}: 未设置")

    print("=" * 60)
    print(f"[KMS MOCK] 解密完成，共处理 {decrypted_count} 个变量")
    print("=" * 60)


def verify_decryption():
    """
    验证解密是否成功执行

    检查环境变量是否包含 [DECRYPTED] 标记
    如果不包含，抛出异常阻止启动
    """
    print("\n" + "=" * 60)
    print("[KMS VERIFY] 验证解密结果...")
    print("=" * 60)

    vars_to_check = [
        'APP_INTERNAL_TOKEN',
        'BKFLOW_DEFAULT_CALLBACK_KEY',
    ]

    all_valid = True

    for var_name in vars_to_check:
        value = os.environ.get(var_name, '')

        if not value:
            print(f"  ❌ {var_name}: 未设置")
            all_valid = False
        elif '[ENCRYPTED]' in value:
            print(f"  ❌ {var_name}: 仍包含 [ENCRYPTED] 标记，解密未执行！")
            all_valid = False
        elif '[DECRYPTED]' in value:
            print(f"  ✅ {var_name}: 包含 [DECRYPTED] 标记，解密已执行")
        else:
            print(f"  ⚠️  {var_name}: 已设置但无标记（可能是真实值）")

    print("=" * 60)

    if not all_valid:
        raise RuntimeError(
            "\n\n"
            "=" * 60 + "\n"
            "❌❌❌ KMS 解密验证失败！\n"
            "=" * 60 + "\n"
            "环境变量未正确解密，可能原因：\n"
            "1. 解密代码未执行\n"
            "2. 解密代码执行时机太晚\n"
            "3. 环境变量在解密前被清空\n\n"
            "请检查 wsgi.py 和 config/__init__.py 中的解密代码位置\n"
            "=" * 60
        )

    print("✅✅✅ KMS 解密验证通过！所有环境变量已正确解密\n")
