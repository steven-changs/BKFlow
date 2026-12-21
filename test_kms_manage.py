"""测试 manage.py 中的 KMS 解密时机"""
import os
import sys

# 设置测试环境变量
os.environ['LOCAL_KMS_TEST'] = 'true'
os.environ['APP_INTERNAL_TOKEN'] = 'test_token[ENCRYPTED]'
os.environ['BKFLOW_DEFAULT_CALLBACK_KEY'] = 'test_key[ENCRYPTED]'
os.environ['DJANGO_SETTINGS_MODULE'] = 'config.dev'

print("=" * 60)
print("测试 KMS 解密时机")
print("=" * 60)
print(f"初始 APP_INTERNAL_TOKEN: {os.environ.get('APP_INTERNAL_TOKEN')}")
print()

# 导入 KMS mock 模块测试
try:
    from bkflow.contrib.kms_mock import mock_decrypt_kms_secrets
    print("✅ 成功导入 kms_mock 模块")
    mock_decrypt_kms_secrets()
    print()
    print(f"解密后 APP_INTERNAL_TOKEN: {os.environ.get('APP_INTERNAL_TOKEN')}")

    if '[DECRYPTED]' in os.environ.get('APP_INTERNAL_TOKEN', ''):
        print("✅ 解密成功！")
    else:
        print("❌ 解密失败！")
except Exception as e:
    print(f"❌ 导入或执行失败: {e}")
    import traceback
    traceback.print_exc()
