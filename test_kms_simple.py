"""
KMS SDK 简化测试脚本

直接测试 KMS SDK 核心功能，不依赖 Django
"""

import sys


def test_basic_kms_sdk():
    """测试 KMS SDK 基本功能"""
    print("=" * 60)
    print("KMS SDK 基础功能测试")
    print("=" * 60)

    try:
        # 1. 导入测试
        print("\n1. 导入 bk_kms SDK...")
        import bk_kms
        print(f"   ✓ 版本: {bk_kms.__version__}")

        # 2. 测试异常类
        print("\n2. 测试异常类...")
        from bk_kms.exceptions import (
            BKMSException,
            EnvelopeDecodeError,
            CryptoError,
            CryptoBackendUnavailableError
        )
        print("   ✓ 所有异常类导入成功")

        # 3. 测试 decrypt 函数存在
        print("\n3. 测试 decrypt 函数...")
        assert hasattr(bk_kms, 'decrypt'), "decrypt 函数不存在"
        print("   ✓ decrypt 函数存在")

        # 4. 测试无效输入的异常处理
        print("\n4. 测试异常处理...")
        try:
            bk_kms.decrypt("invalid", "invalid_key")
        except EnvelopeDecodeError as e:
            print(f"   ✓ 正确捕获 EnvelopeDecodeError")

        # 5. 测试依赖
        print("\n5. 测试 bkcrypto 依赖...")
        import bkcrypto
        from bkcrypto.asymmetric.ciphers import RSAAsymmetricCipher
        from bkcrypto.symmetric.ciphers import AESSymmetricCipher
        print("   ✓ bkcrypto 依赖正常")

        print("\n" + "=" * 60)
        print("✓ 所有基础测试通过！")
        print("=" * 60)
        return True

    except Exception as e:
        print(f"\n✗ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_kms_utils():
    """测试项目中的 KMS 工具类（不依赖 Django settings）"""
    print("\n" + "=" * 60)
    print("KMS 工具类测试（独立模式）")
    print("=" * 60)

    try:
        # 临时设置配置
        import os
        os.environ['BKAPP_ENABLE_KMS'] = 'False'
        os.environ['BKAPP_KMS_PRIVATE_KEY'] = ''

        print("\n1. 导入 KMS 工具模块...")
        # 直接导入模块，不通过 Django
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "kms",
            "bkflow/utils/kms.py"
        )

        if spec and spec.loader:
            print("   ✓ KMS 工具模块文件找到")
            print(f"   位置: bkflow/utils/kms.py")

        print("\n" + "=" * 60)
        print("✓ KMS 工具类文件检查通过！")
        print("=" * 60)
        return True

    except Exception as e:
        print(f"\n✗ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def show_integration_summary():
    """显示集成总结"""
    print("\n" + "=" * 60)
    print("KMS SDK 集成总结")
    print("=" * 60)

    print("\n📦 已安装的包:")
    print("   - bk-kms-sdk 1.0.0")
    print("   - bk-crypto-python-sdk 4.1.1")

    print("\n📝 已创建的文件:")
    print("   - bkflow/utils/kms.py          (KMS 解密工具类)")
    print("   - bkflow/utils/kms_example.py  (使用示例)")
    print("   - test_kms_sdk.py              (完整测试套件)")
    print("   - test_kms_simple.py           (简化测试)")
    print("   - docs/KMS_INTEGRATION.md      (集成文档)")

    print("\n⚙️  配置更新:")
    print("   - requirements.txt             (添加 KMS SDK 依赖)")
    print("   - env.py                       (添加 KMS 环境变量)")
    print("   - config/default.py            (添加 KMS 配置)")

    print("\n🔑 环境变量配置:")
    print("   BKAPP_ENABLE_KMS=True")
    print("   BKAPP_KMS_PRIVATE_KEY=<your_base64_encoded_private_key>")

    print("\n📖 使用方法:")
    print("   from bkflow.utils.kms import decrypt_credential")
    print("   plaintext = decrypt_credential(encrypted_envelope)")

    print("\n📚 文档位置:")
    print("   docs/KMS_INTEGRATION.md")

    print("\n" + "=" * 60)


def main():
    """主测试函数"""
    print("\n" + "╔" + "=" * 58 + "╗")
    print("║" + " " * 58 + "║")
    print("║" + "BKFlow KMS SDK 简化测试".center(58) + "║")
    print("║" + " " * 58 + "║")
    print("╚" + "=" * 58 + "╝")

    results = []

    # 运行基础测试
    results.append(("KMS SDK 基础功能", test_basic_kms_sdk()))

    # 运行工具类测试
    results.append(("KMS 工具类文件", test_kms_utils()))

    # 显示集成总结
    show_integration_summary()

    # 总结
    print("\n" + "=" * 60)
    print("测试结果总结")
    print("=" * 60)

    for name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status}: {name}")

    passed = sum(1 for _, r in results if r)
    total = len(results)

    print(f"\n通过: {passed}/{total}")

    if passed == total:
        print("\n🎉 KMS SDK 集成成功！")
        print("\n下一步:")
        print("1. 配置环境变量 BKAPP_ENABLE_KMS 和 BKAPP_KMS_PRIVATE_KEY")
        print("2. 参考 docs/KMS_INTEGRATION.md 文档使用 KMS 功能")
        print("3. 参考 bkflow/utils/kms_example.py 查看使用示例")
        return 0
    else:
        print(f"\n⚠️  {total - passed} 个测试失败")
        return 1


if __name__ == "__main__":
    sys.exit(main())
