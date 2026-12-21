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
import logging

from django.conf import settings

logger = logging.getLogger("root")


class KMSDecryptor:
    """
    KMS 凭证解密工具类
    用于解密从蓝鲸凭证管理服务(KMS)获取的加密凭证信息
    """

    def __init__(self):
        """初始化 KMS 解密器"""
        self.enabled = getattr(settings, "BKAPP_ENABLE_KMS", False)
        self.private_key = getattr(settings, "BKAPP_KMS_PRIVATE_KEY", "")

        if self.enabled and not self.private_key:
            logger.warning("KMS is enabled but BKAPP_KMS_PRIVATE_KEY is not configured")

    def is_kms_enabled(self) -> bool:
        """
        检查 KMS 服务是否启用

        :return: KMS 是否启用
        """
        return self.enabled and bool(self.private_key)

    def decrypt(self, envelope: str) -> str:
        """
        解密 KMS 加密信封

        :param envelope: Base64 编码的加密信封字符串
        :return: 解密后的明文字符串
        :raises ValueError: 当 KMS 未启用或配置不正确时
        :raises Exception: 解密失败时
        """
        if not self.is_kms_enabled():
            raise ValueError("KMS service is not enabled or not properly configured")

        try:
            import bk_kms

            plaintext = bk_kms.decrypt(envelope=envelope, private_key=self.private_key)
            return plaintext
        except bk_kms.EnvelopeDecodeError as e:
            logger.error(f"Failed to decode KMS envelope: {e}")
            raise ValueError(f"Invalid KMS envelope format: {e}") from e
        except bk_kms.CryptoError as e:
            logger.error(f"Failed to decrypt KMS envelope: {e}")
            raise ValueError(f"Failed to decrypt KMS envelope: {e}") from e
        except bk_kms.CryptoBackendUnavailableError as e:
            logger.error(f"KMS crypto backend unavailable: {e}")
            raise RuntimeError(f"KMS crypto backend unavailable: {e}") from e
        except Exception as e:
            logger.error(f"Unexpected error during KMS decryption: {e}")
            raise

    def safe_decrypt(self, envelope: str, default: str = "") -> str:
        """
        安全解密 KMS 加密信封，失败时返回默认值

        :param envelope: Base64 编码的加密信封字符串
        :param default: 解密失败时返回的默认值
        :return: 解密后的明文字符串，失败时返回默认值
        """
        if not envelope:
            return default

        if not self.is_kms_enabled():
            logger.warning("KMS service is not enabled, returning default value")
            return default

        try:
            return self.decrypt(envelope)
        except Exception as e:
            logger.error(f"Safe decrypt failed, returning default value: {e}")
            return default


# 全局单例
_kms_decryptor = None


def get_kms_decryptor() -> KMSDecryptor:
    """
    获取全局 KMS 解密器单例

    :return: KMS 解密器实例
    """
    global _kms_decryptor
    if _kms_decryptor is None:
        _kms_decryptor = KMSDecryptor()
    return _kms_decryptor


def decrypt_credential(envelope: str) -> str:
    """
    解密 KMS 凭证信封的便捷函数

    :param envelope: Base64 编码的加密信封字符串
    :return: 解密后的明文字符串
    """
    return get_kms_decryptor().decrypt(envelope)


def safe_decrypt_credential(envelope: str, default: str = "") -> str:
    """
    安全解密 KMS 凭证信封的便捷函数

    :param envelope: Base64 编码的加密信封字符串
    :param default: 解密失败时返回的默认值
    :return: 解密后的明文字符串，失败时返回默认值
    """
    return get_kms_decryptor().safe_decrypt(envelope, default)
