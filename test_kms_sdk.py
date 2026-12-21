"""
KMS SDK 测试脚本

用于测试 bk-kms-sdk 是否正确安装和配置
"""

import os
import sys

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def test_kms_sdk_import():
    """测试 KMS SDK 是否可以正确导入"""
    print("=" * 60)
    print("测试 1: KMS SDK 导入")
    print("-" * 60)

    try:
        import bk_kms
        print("✓ bk_kms 模块导入成功")
        print(f"  版本: {bk_kms.__version__}")
        print(f"  位置: {bk_kms.__file__}")

        # 检查可用的函数和类
        available = [name for name in dir(bk_kms) if not name.startswith('_')]
        print(f"  可用接口: {', '.join(available)}")

        return True
    except ImportError as e:
        print(f"✗ bk_kms 模块导入失败: {e}")
        return False


def test_kms_exceptions():
    """测试 KMS SDK 异常类"""
    print("\n" + "=" * 60)
    print("测试 2: KMS SDK 异常类")
    print("-" * 60)

    try:
        from bk_kms.exceptions import (
            BKMSException,
            CryptoBackendUnavailableError,
            CryptoError,
            EnvelopeDecodeError
        )

        print("✓ 异常类导入成功:")
        print("  - BKMSException")
        print("  - CryptoBackendUnavailableError")
        print("  - CryptoError")
        print("  - EnvelopeDecodeError")

        return True
    except ImportError as e:
        print(f"✗ 异常类导入失败: {e}")
        return False


def test_kms_decrypt_function():
    """测试 KMS SDK decrypt 函数"""
    print("\n" + "=" * 60)
    print("测试 3: KMS SDK decrypt 函数")
    print("-" * 60)

    try:
        import bk_kms

        # 检查 decrypt 函数是否存在
        if hasattr(bk_kms, 'decrypt'):
            print("✓ decrypt 函数存在")
            print(f"  函数签名: {bk_kms.decrypt.__doc__}")
        else:
            print("✗ decrypt 函数不存在")
            return False

        return True
    except Exception as e:
        print(f"✗ 测试失败: {e}")
        return False


def test_django_settings():
    """测试 Django settings 配置"""
    print("\n" + "=" * 60)
    print("测试 4: Django KMS 配置")
    print("-" * 60)

    try:
        # 设置 Django settings
        os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'settings')

        import django
        django.setup()

        from django.conf import settings

        # 检查 KMS 配置
        has_enable_kms = hasattr(settings, 'BKAPP_ENABLE_KMS')
        has_private_key = hasattr(settings, 'BKAPP_KMS_PRIVATE_KEY')

        print(f"{'✓' if has_enable_kms else '✗'} BKAPP_ENABLE_KMS 配置: {getattr(settings, 'BKAPP_ENABLE_KMS', '未配置')}")
        print(f"{'✓' if has_private_key else '✗'} BKAPP_KMS_PRIVATE_KEY 配置: {'已配置' if getattr(settings, 'BKAPP_KMS_PRIVATE_KEY', '') else '未配置'}")

        return has_enable_kms and has_private_key
    except Exception as e:
        print(f"✗ Django 配置测试失败: {e}")
        return False


def test_kms_decryptor_class():
    """测试 KMS 解密器类"""
    print("\n" + "=" * 60)
    print("测试 5: KMS 解密器类")
    print("-" * 60)

    try:
        # 设置 Django settings
        os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'settings')

        import django
        django.setup()

        from bkflow.utils.kms import KMSDecryptor, get_kms_decryptor

        print("✓ KMSDecryptor 类导入成功")

        # 创建解密器实例
        decryptor = get_kms_decryptor()
        print("✓ 解密器实例创建成功")

        # 检查是否启用
        is_enabled = decryptor.is_kms_enabled()
        print(f"  KMS 启用状态: {is_enabled}")

        # 测试方法
        print("  可用方法:")
        print("    - is_kms_enabled()")
        print("    - decrypt(envelope)")
        print("    - safe_decrypt(envelope, default)")

        return True
    except Exception as e:
        print(f"✗ 解密器类测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_decrypt_with_invalid_envelope():
    """测试无效信封的解密（预期失败）"""
    print("\n" + "=" * 60)
    print("测试 6: 无效信封解密（异常处理测试）")
    print("-" * 60)

    try:
        import bk_kms

        # 使用无效的信封测试异常处理
        invalid_envelope = "invalid_envelope_data"
        fake_private_key = "LS0tLS1CRUdJTiBSU0EgUFJJVkFURSBLRVktLS0tLQpGQUtFIEtFWQotLS0tLUVORCBSU0EgUFJJVkFURSBLRVktLS0tLQ=="

        try:
            bk_kms.decrypt(invalid_envelope, fake_private_key)
            print("✗ 应该抛出异常但没有抛出")
            return False
        except bk_kms.EnvelopeDecodeError as e:
            print(f"✓ 正确捕获 EnvelopeDecodeError: {e}")
            return True
        except Exception as e:
            print(f"✓ 捕获到异常: {type(e).__name__}: {e}")
            return True

    except Exception as e:
        print(f"✗ 测试失败: {e}")
        return False


def test_bkcrypto_dependency():
    """测试 bk-crypto-python-sdk 依赖"""
    print("\n" + "=" * 60)
    print("测试 7: bk-crypto-python-sdk 依赖")
    print("-" * 60)

    try:
        import bkcrypto
        print("✓ bkcrypto 模块导入成功")

        from bkcrypto.asymmetric.ciphers import RSAAsymmetricCipher
        from bkcrypto.symmetric.ciphers import AESSymmetricCipher
        print("✓ RSA 和 AES 加密类导入成功")

        # 检查版本
        if hasattr(bkcrypto, '__version__'):
            print(f"  版本: {bkcrypto.__version__}")

        return True
    except ImportError as e:
        print(f"✗ bkcrypto 导入失败: {e}")
        return False


def main():
    """运行所有测试"""
    print("\n")
    print("╔" + "=" * 58 + "╗")
    print("║" + " " * 58 + "║")
    print("║" + "BKFlow KMS SDK 测试套件".center(58) + "║")
    print("║" + " " * 58 + "║")
    print("╚" + "=" * 58 + "╝")

    tests = [
        ("KMS SDK 导入", test_kms_sdk_import),
        ("KMS 异常类", test_kms_exceptions),
        ("KMS decrypt 函数", test_kms_decrypt_function),
        ("bk-crypto 依赖", test_bkcrypto_dependency),
        ("Django KMS 配置", test_django_settings),
        ("KMS 解密器类", test_kms_decryptor_class),
        ("异常处理", test_decrypt_with_invalid_envelope),
    ]

    results = []

    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"\n✗ 测试 '{test_name}' 执行失败: {e}")
            import traceback
            traceback.print_exc()
            results.append((test_name, False))

    # 输出总结
    print("\n" + "=" * 60)
    print("测试总结")
    print("=" * 60)

    passed = sum(1 for _, result in results if result)
    total = len(results)

    for test_name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status}: {test_name}")

    print("-" * 60)
    print(f"通过: {passed}/{total}")
    print("=" * 60)

    if passed == total:
        print("\n🎉 所有测试通过！KMS SDK 已正确安装和配置。")
        return 0
    else:
        print(f"\n⚠️  {total - passed} 个测试失败，请检查配置。")
        return 1


if __name__ == "__main__":
    sys.exit(main())
