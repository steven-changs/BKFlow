# KMS SDK 快速入门指南

## 🎉 集成完成

KMS SDK 已成功集成到 BKFlow 项目中！

## ✅ 已完成的工作

### 1. SDK 安装
- ✅ bk-kms-sdk 1.0.0 已安装
- ✅ bk-crypto-python-sdk 已升级到 4.1.1
- ✅ 所有依赖已更新到 requirements.txt

### 2. 代码集成
- ✅ 创建 KMS 解密工具类 (`bkflow/utils/kms.py`)
- ✅ 添加配置支持 (`env.py`, `config/default.py`)
- ✅ 创建使用示例 (`bkflow/utils/kms_example.py`)

### 3. 测试验证
- ✅ KMS SDK 核心功能测试通过
- ✅ 异常处理测试通过
- ✅ 依赖包测试通过

## 🚀 立即开始使用

### 第一步：配置环境变量

在您的 `.env` 文件或系统环境变量中添加：

```bash
# 启用 KMS 服务
BKAPP_ENABLE_KMS=True

# KMS 私钥（从蓝鲸 KMS 服务获取）
BKAPP_KMS_PRIVATE_KEY=LS0tLS1CRUdJTi4uLg==
```

### 第二步：使用 KMS 解密凭证

#### 最简单的用法

```python
from bkflow.utils.kms import decrypt_credential

# 解密一个 KMS 加密信封
encrypted_password = "eyJhc3ltbWV0cmljX3R5cGUiOiJSU0EiLCJzeW1tZXRyaWNf..."
plain_password = decrypt_credential(encrypted_password)
```

#### 安全解密（带默认值）

```python
from bkflow.utils.kms import safe_decrypt_credential

# 解密失败时返回默认值，不会抛出异常
plain_password = safe_decrypt_credential(
    encrypted_password,
    default="default_password"
)
```

### 第三步：在项目中应用

#### 示例 1: 在 local_settings.py 中解密数据库密码

```python
# local_settings.py
import os
from django.conf import settings

if hasattr(settings, 'BKAPP_ENABLE_KMS') and settings.BKAPP_ENABLE_KMS:
    from bkflow.utils.kms import safe_decrypt_credential
    
    # 从环境变量获取加密的数据库密码
    encrypted_db_pwd = os.getenv('DATABASE_PASSWORD_ENVELOPE', '')
    
    if encrypted_db_pwd:
        DATABASES['default']['PASSWORD'] = safe_decrypt_credential(
            encrypted_db_pwd,
            default=os.getenv('DATABASE_PASSWORD', '')
        )
```

#### 示例 2: 解密 Redis 密码

```python
from bkflow.utils.kms import get_kms_decryptor

decryptor = get_kms_decryptor()

if decryptor.is_kms_enabled():
    redis_password_envelope = os.getenv('REDIS_PASSWORD_ENVELOPE')
    if redis_password_envelope:
        try:
            redis_password = decryptor.decrypt(redis_password_envelope)
        except Exception as e:
            logger.error(f"Failed to decrypt Redis password: {e}")
            redis_password = os.getenv('REDIS_PASSWORD', '')
else:
    redis_password = os.getenv('REDIS_PASSWORD', '')
```

## 📖 完整文档

详细的集成文档请查看：`docs/KMS_INTEGRATION.md`

包含以下内容：
- API 参考手册
- 完整使用示例
- 安全注意事项
- 故障排查指南
- 最佳实践

## 📝 使用示例

更多使用示例请查看：`bkflow/utils/kms_example.py`

包含以下场景：
1. 解密数据库密码
2. 安全解密 API Key
3. 批量解密多个凭证
4. 条件解密
5. Django settings 集成

## 🔍 测试验证

运行测试脚本验证集成：

```bash
# 激活虚拟环境
D:\program\env\bkflow_env\Scripts\Activate.ps1

# 运行简化测试
python test_kms_simple.py

# 运行完整测试（需要 Django 配置）
python test_kms_sdk.py
```

## 📋 API 快速参考

### 便捷函数

```python
from bkflow.utils.kms import (
    decrypt_credential,           # 解密凭证
    safe_decrypt_credential,      # 安全解密（带默认值）
    get_kms_decryptor            # 获取解密器实例
)

# 解密
plaintext = decrypt_credential(envelope)

# 安全解密
plaintext = safe_decrypt_credential(envelope, default="")

# 使用解密器
decryptor = get_kms_decryptor()
if decryptor.is_kms_enabled():
    plaintext = decryptor.decrypt(envelope)
```

### 原生 SDK

```python
import bk_kms

# 直接使用 bk_kms SDK
plaintext = bk_kms.decrypt(
    envelope="BASE64_ENVELOPE",
    private_key="BASE64_PRIVATE_KEY"
)
```

## ⚠️ 注意事项

### 安全要求

1. **私钥保护**
   - ❌ 不要将私钥硬编码在代码中
   - ❌ 不要将私钥提交到版本控制系统
   - ✅ 使用环境变量或密钥管理系统

2. **日志安全**
   - KMS 工具类已配置为不记录明文密码
   - 确保日志中的敏感信息已被过滤

3. **错误处理**
   - 解密失败时使用 `safe_decrypt_credential` 返回默认值
   - 或使用 try-except 捕获异常

### 兼容性说明

- 支持 RSA 和 AES 加密（推荐）
- 支持 SM2 和 SM4 国密算法（需要特定平台支持）
- Python 3.11+ 兼容

## 🎯 下一步行动

1. **配置 KMS 私钥**
   - 从蓝鲸 KMS 服务获取私钥
   - 配置到环境变量 `BKAPP_KMS_PRIVATE_KEY`

2. **识别敏感凭证**
   - 数据库密码
   - Redis 密码
   - API 密钥
   - 其他敏感配置

3. **在 KMS 中加密凭证**
   - 使用蓝鲸 KMS 服务加密敏感信息
   - 获取加密信封

4. **更新项目配置**
   - 使用加密信封替换明文配置
   - 使用 `decrypt_credential` 解密

5. **测试验证**
   - 在开发环境测试
   - 验证服务正常启动
   - 验证功能正常运行

## 📞 获取帮助

- 完整文档：`docs/KMS_INTEGRATION.md`
- 使用示例：`bkflow/utils/kms_example.py`
- 工具类源码：`bkflow/utils/kms.py`
- SDK 源码：`D:\program\env\bkflow_env\Lib\site-packages\bk_kms\`

## ✨ 功能特性

- ✅ 简单易用的 API
- ✅ 完善的异常处理
- ✅ 支持安全解密（带默认值）
- ✅ 全局单例模式
- ✅ 详细的日志记录
- ✅ 完整的类型提示
- ✅ 支持条件解密
- ✅ 兼容旧配置（平滑迁移）

---

**SDK 版本**: bk-kms-sdk 1.0.0  
**状态**: ✅ 就绪
