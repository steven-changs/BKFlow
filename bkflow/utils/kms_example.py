"""
TencentBlueKing is pleased to support the open source community by making
蓝鲸流程引擎服务 (BlueKing Flow Engine Service) available.
Copyright (C) 2024 THL A29 Limited,
a Tencent company. All rights reserved.
Licensed under the MIT License (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at http://opensource.org/licenses/MIT
Unless required by applicable law or agreed to in writing,
software distributed under the License is distributed on
an "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND,
either express or implied. See the License for the
specific language governing permissions and limitations under the License.

We undertake not to change the open source license (MIT license) applicable

to the current version of the project delivered to anyone in the future.
"""

"""
KMS SDK 使用示例

本文件展示如何在 BKFlow 项目中使用 KMS 凭证管理服务
"""

from bkflow.utils.kms import decrypt_credential, get_kms_decryptor, safe_decrypt_credential


def example_decrypt_database_password():
    """
    示例1: 解密数据库密码

    假设从 KMS 获取到的加密密码信封存储在环境变量或配置中
    """
    # 模拟从环境变量或配置中获取加密的数据库密码
    encrypted_password_envelope = "eyJhc3ltbWV0cmljX3R5cGUiOiJSU0EiLCJzeW1tZXRyaWNfdHlwZSI6IkFFUyIsInN5bW1ldHJpY19tb2RlIjoiQ0JDIiwiZW5jcnlwdGVkX2tleSI6IkJBU0U2NF9FTkNSWVBURURfS0VZIiwiY2lwaGVydGV4dCI6IkJBU0U2NF9DSVBIRVJURVhUIn0="

    try:
        # 解密密码
        plain_password = decrypt_credential(encrypted_password_envelope)
        print(f"Database password decrypted successfully")
        return plain_password
    except Exception as e:
        print(f"Failed to decrypt database password: {e}")
        raise


def example_safe_decrypt_api_key():
    """
    示例2: 安全解密 API Key（失败时返回默认值）

    适用于非关键凭证，解密失败时可以使用默认值
    """
    encrypted_api_key_envelope = "SOME_ENCRYPTED_ENVELOPE"

    # 使用安全解密，失败时返回空字符串
    api_key = safe_decrypt_credential(encrypted_api_key_envelope, default="")

    if api_key:
        print("API Key decrypted successfully")
    else:
        print("API Key decryption failed, using default value")

    return api_key


def example_batch_decrypt_credentials():
    """
    示例3: 批量解密多个凭证

    适用于需要同时解密多个凭证信息的场景
    """
    credentials = {
        "db_password": "ENCRYPTED_DB_PASSWORD_ENVELOPE",
        "redis_password": "ENCRYPTED_REDIS_PASSWORD_ENVELOPE",
        "api_secret": "ENCRYPTED_API_SECRET_ENVELOPE",
    }

    decryptor = get_kms_decryptor()

    if not decryptor.is_kms_enabled():
        print("KMS is not enabled, cannot decrypt credentials")
        return {}

    decrypted_credentials = {}

    for key, encrypted_envelope in credentials.items():
        try:
            decrypted_credentials[key] = decryptor.decrypt(encrypted_envelope)
            print(f"Successfully decrypted: {key}")
        except Exception as e:
            print(f"Failed to decrypt {key}: {e}")
            decrypted_credentials[key] = None

    return decrypted_credentials


def example_conditional_decrypt():
    """
    示例4: 条件解密

    根据配置决定是否使用 KMS 解密
    """
    # 模拟配置中的密码，可能是明文或加密信封
    password_config = "MAYBE_ENCRYPTED_PASSWORD"

    decryptor = get_kms_decryptor()

    # 判断是否启用了 KMS
    if decryptor.is_kms_enabled():
        # 启用了 KMS，尝试解密
        try:
            password = decryptor.decrypt(password_config)
            print("Using KMS decrypted password")
        except Exception as e:
            print(f"KMS decryption failed, using plain password: {e}")
            password = password_config
    else:
        # 未启用 KMS，直接使用明文
        password = password_config
        print("Using plain password (KMS not enabled)")

    return password


def example_django_settings_integration():
    """
    示例5: 在 Django settings 中集成 KMS

    展示如何在配置文件中使用 KMS 解密敏感配置
    """
    import os
    from django.conf import settings

    # 在 settings.py 或 local_settings.py 中使用
    # 注意：这个示例需要在 Django settings 加载后执行

    if hasattr(settings, 'BKAPP_ENABLE_KMS') and settings.BKAPP_ENABLE_KMS:
        from bkflow.utils.kms import safe_decrypt_credential

        # 解密数据库密码
        encrypted_db_password = os.getenv("ENCRYPTED_DATABASE_PASSWORD", "")
        if encrypted_db_password:
            plain_password = safe_decrypt_credential(
                encrypted_db_password,
                default=os.getenv("DATABASE_PASSWORD", "")
            )
            # 更新数据库配置
            print("Database password decrypted from KMS")
            return plain_password

    # 未启用 KMS，使用环境变量中的明文密码
    return os.getenv("DATABASE_PASSWORD", "")


# 在实际使用中的典型场景
def get_decrypted_database_config():
    """
    实际使用场景：获取解密后的数据库配置
    """
    import os
    from django.conf import settings

    db_config = {
        "ENGINE": "django.db.backends.mysql",
        "NAME": os.getenv("DATABASE_NAME", "bkflow"),
        "USER": os.getenv("DATABASE_USER", "root"),
        "HOST": os.getenv("DATABASE_HOST", "localhost"),
        "PORT": os.getenv("DATABASE_PORT", "3306"),
    }

    # 密码可能是 KMS 加密的
    password_envelope = os.getenv("DATABASE_PASSWORD_ENVELOPE", "")

    if password_envelope and hasattr(settings, 'BKAPP_ENABLE_KMS') and settings.BKAPP_ENABLE_KMS:
        # 使用 KMS 解密
        try:
            db_config["PASSWORD"] = decrypt_credential(password_envelope)
            print("Using KMS decrypted database password")
        except Exception as e:
            print(f"KMS decryption failed, falling back to plain password: {e}")
            db_config["PASSWORD"] = os.getenv("DATABASE_PASSWORD", "")
    else:
        # 使用明文密码
        db_config["PASSWORD"] = os.getenv("DATABASE_PASSWORD", "")

    return db_config


if __name__ == "__main__":
    print("KMS SDK Usage Examples")
    print("=" * 50)

    print("\n1. Basic decrypt example:")
    # example_decrypt_database_password()

    print("\n2. Safe decrypt example:")
    # example_safe_decrypt_api_key()

    print("\n3. Batch decrypt example:")
    # example_batch_decrypt_credentials()

    print("\n4. Conditional decrypt example:")
    # example_conditional_decrypt()

    print("\nNote: Uncomment the examples above to run them with real encrypted envelopes")
