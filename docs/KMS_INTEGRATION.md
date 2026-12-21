# BKFlow KMS SDK 集成文档

## 概述

本文档说明如何在 BKFlow 项目中集成和使用蓝鲸凭证管理服务 (KMS) SDK。

## 一、安装

### 1.1 SDK 安装

KMS SDK 已通过 wheel 包安装：

```bash
pip install .\bk_kms_sdk-1.0.0-py3-none-any.whl
```

### 1.2 依赖更新

`requirements.txt` 已更新，添加了以下依赖：

```text
bk-crypto-python-sdk==4.1.1
bk-kms-sdk==1.0.0
```

注意：SDK 依赖 `bk-crypto-python-sdk>=4.1.1`，已从 2.0.1 升级到 4.1.1。

## 二、配置

### 2.1 环境变量配置

在环境变量或 `.env` 文件中添加以下配置：

```bash
# 启用 KMS 服务
BKAPP_ENABLE_KMS=True

# KMS 私钥（Base64 编码的 PEM 格式 RSA 私钥）
BKAPP_KMS_PRIVATE_KEY=LS0tLS1CRUdJTi...YOUR_PRIVATE_KEY...LS0tCg==
```

### 2.2 Django Settings 配置

配置已添加到以下文件：

- `env.py`: 环境变量读取
- `config/default.py`: Django settings 配置

```python
# KMS 凭证管理服务配置
BKAPP_KMS_PRIVATE_KEY = env.BKAPP_KMS_PRIVATE_KEY
BKAPP_ENABLE_KMS = env.BKAPP_ENABLE_KMS
```

## 三、使用方法

### 3.1 基本使用

#### 导入 KMS 工具

```python
from bkflow.utils.kms import (
    KMSDecryptor,
    get_kms_decryptor,
    decrypt_credential,
    safe_decrypt_credential
)
```

#### 解密凭证信封

```python
# 方法 1: 使用便捷函数
encrypted_envelope = "eyJhc3ltbWV0cmljX3R5cGUiOi..."
plaintext = decrypt_credential(encrypted_envelope)

# 方法 2: 使用解密器实例
decryptor = get_kms_decryptor()
if decryptor.is_kms_enabled():
    plaintext = decryptor.decrypt(encrypted_envelope)
```

#### 安全解密（带默认值）

```python
# 解密失败时返回默认值，不会抛出异常
plaintext = safe_decrypt_credential(encrypted_envelope, default="")
```

### 3.2 典型使用场景

#### 场景 1: 解密数据库密码

```python
import os
from django.conf import settings
from bkflow.utils.kms import safe_decrypt_credential

# 在 local_settings.py 或配置文件中
if settings.BKAPP_ENABLE_KMS:
    encrypted_password = os.getenv("DATABASE_PASSWORD_ENVELOPE", "")
    if encrypted_password:
        db_password = safe_decrypt_credential(
            encrypted_password,
            default=os.getenv("DATABASE_PASSWORD", "")
        )
        
        # 更新数据库配置
        DATABASES['default']['PASSWORD'] = db_password
```

#### 场景 2: 解密 API 密钥

```python
from bkflow.utils.kms import decrypt_credential

def get_api_client():
    """获取带解密凭证的 API 客户端"""
    encrypted_api_key = os.getenv("API_KEY_ENVELOPE")
    
    if encrypted_api_key:
        api_key = decrypt_credential(encrypted_api_key)
    else:
        api_key = os.getenv("API_KEY")
    
    return APIClient(api_key=api_key)
```

#### 场景 3: 批量解密多个凭证

```python
from bkflow.utils.kms import get_kms_decryptor

decryptor = get_kms_decryptor()

credentials = {
    'db_password': os.getenv('DB_PASSWORD_ENVELOPE'),
    'redis_password': os.getenv('REDIS_PASSWORD_ENVELOPE'),
    'api_secret': os.getenv('API_SECRET_ENVELOPE'),
}

decrypted = {}
for key, envelope in credentials.items():
    if envelope and decryptor.is_kms_enabled():
        try:
            decrypted[key] = decryptor.decrypt(envelope)
        except Exception as e:
            logger.error(f"Failed to decrypt {key}: {e}")
            decrypted[key] = None
    else:
        decrypted[key] = os.getenv(key.upper())
```

### 3.3 条件解密（兼容模式）

```python
from bkflow.utils.kms import get_kms_decryptor

def get_password(config_value):
    """
    智能获取密码：如果启用 KMS 则解密，否则使用明文
    """
    decryptor = get_kms_decryptor()
    
    if decryptor.is_kms_enabled():
        try:
            return decryptor.decrypt(config_value)
        except Exception:
            # 解密失败，可能是明文密码
            return config_value
    else:
        # KMS 未启用，使用明文
        return config_value
```

## 四、KMS SDK API 参考

### 4.1 KMSDecryptor 类

#### 方法

- `is_kms_enabled() -> bool`
  - 检查 KMS 服务是否启用并正确配置
  - 返回：True 如果 KMS 已启用且私钥已配置

- `decrypt(envelope: str) -> str`
  - 解密 KMS 加密信封
  - 参数：`envelope` - Base64 编码的加密信封字符串
  - 返回：解密后的明文字符串
  - 异常：
    - `ValueError`: KMS 未启用或信封格式无效
    - `RuntimeError`: 加密后端不可用

- `safe_decrypt(envelope: str, default: str = "") -> str`
  - 安全解密，失败时返回默认值
  - 参数：
    - `envelope` - Base64 编码的加密信封字符串
    - `default` - 解密失败时返回的默认值
  - 返回：解密后的明文或默认值

### 4.2 便捷函数

- `get_kms_decryptor() -> KMSDecryptor`
  - 获取全局 KMS 解密器单例

- `decrypt_credential(envelope: str) -> str`
  - 解密凭证信封的便捷函数

- `safe_decrypt_credential(envelope: str, default: str = "") -> str`
  - 安全解密凭证信封的便捷函数

### 4.3 bk_kms SDK 原生 API

```python
import bk_kms

# 解密信封
plaintext = bk_kms.decrypt(
    envelope="BASE64_ENCODED_ENVELOPE",
    private_key="BASE64_ENCODED_RSA_PRIVATE_KEY"
)
```

#### 支持的加密算法

- **非对称加密**：RSA, SM2
- **对称加密**：AES (CBC/CTR), SM4 (CBC/CTR)

#### 异常类

- `bk_kms.BKMSException`: 基础异常类
- `bk_kms.EnvelopeDecodeError`: 信封解码错误
- `bk_kms.CryptoError`: 加密/解密错误
- `bk_kms.CryptoBackendUnavailableError`: 加密后端不可用（如 SM2/SM4）

## 五、测试

### 5.1 运行测试脚本

```bash
# 激活虚拟环境
D:\program\env\bkflow_env\Scripts\Activate.ps1

# 运行 KMS SDK 测试
python test_kms_sdk.py
```

测试项目包括：
1. KMS SDK 导入测试
2. 异常类导入测试
3. decrypt 函数测试
4. bk-crypto 依赖测试
5. Django KMS 配置测试
6. KMS 解密器类测试
7. 异常处理测试

### 5.2 测试 KMS 功能

```python
# 测试 KMS 是否正确配置
from bkflow.utils.kms import get_kms_decryptor

decryptor = get_kms_decryptor()
print(f"KMS Enabled: {decryptor.is_kms_enabled()}")
```

## 六、安全注意事项

### 6.1 私钥管理

- **不要**将私钥硬编码在代码中
- **不要**将私钥提交到版本控制系统
- 使用环境变量或密钥管理系统存储私钥
- 私钥应该是 Base64 编码的 PEM 格式

### 6.2 信封格式

KMS 加密信封是一个 Base64 编码的 JSON 对象，包含：

```json
{
  "asymmetric_type": "RSA",      // 非对称加密算法
  "symmetric_type": "AES",        // 对称加密算法
  "symmetric_mode": "CBC",        // 对称加密模式
  "encrypted_key": "...",         // 加密的数据密钥（Base64）
  "ciphertext": "..."             // 加密的数据（Base64）
}
```

### 6.3 日志安全

- KMS 解密器会记录错误日志，但不会记录明文密码
- 确保 Django 日志配置中包含敏感信息过滤

## 七、故障排查

### 7.1 常见问题

**问题 1: ModuleNotFoundError: No module named 'bk_kms'**

解决方案：
```bash
pip install .\bk_kms_sdk-1.0.0-py3-none-any.whl --force-reinstall
```

**问题 2: KMS is not enabled**

检查配置：
- 确认 `BKAPP_ENABLE_KMS=True`
- 确认 `BKAPP_KMS_PRIVATE_KEY` 已设置

**问题 3: Failed to decrypt credential envelope**

可能原因：
- 私钥不匹配（使用错误的私钥）
- 信封格式错误
- 信封数据损坏

**问题 4: CryptoBackendUnavailableError**

原因：尝试使用 SM2/SM4 但系统不支持

解决方案：
- 使用 RSA/AES 加密（推荐）
- 或安装 GM 加密后端支持

### 7.2 调试模式

启用详细日志：

```python
import logging

logging.getLogger('root').setLevel(logging.DEBUG)
```

## 八、文件清单

本次集成创建/修改的文件：

### 新增文件
- `bkflow/utils/kms.py` - KMS 解密工具类
- `bkflow/utils/kms_example.py` - 使用示例
- `test_kms_sdk.py` - 测试脚本
- `docs/KMS_INTEGRATION.md` - 本文档

### 修改文件
- `requirements.txt` - 添加 KMS SDK 依赖
- `env.py` - 添加 KMS 环境变量配置
- `config/default.py` - 添加 KMS Django settings

## 九、下一步

### 9.1 应用集成建议

1. **识别敏感凭证**：找出项目中所有需要保护的敏感信息
   - 数据库密码
   - Redis 密码
   - 第三方 API 密钥
   - 内部服务 Token

2. **迁移到 KMS**：
   - 在 KMS 服务中创建加密凭证
   - 获取加密信封
   - 更新配置使用加密信封
   - 使用 `safe_decrypt_credential` 确保兼容性

3. **测试验证**：
   - 在开发环境测试 KMS 解密
   - 验证服务启动正常
   - 验证功能正常运行

4. **部署上线**：
   - 在生产环境配置 KMS 私钥
   - 更新环境变量
   - 监控服务运行状态

### 9.2 最佳实践

- 使用 `safe_decrypt_credential` 进行平滑迁移
- 保留明文配置作为后备方案
- 定期轮换密钥和私钥
- 监控 KMS 解密失败告警

## 十、参考资料

- BK-KMS SDK 源码：`D:\program\env\bkflow_env\Lib\site-packages\bk_kms\`
- BK-Crypto SDK 文档：查看 bk-crypto-python-sdk 文档
- 使用示例：`bkflow/utils/kms_example.py`

---

**版本**: 1.0.0  
**更新日期**: 2024  
**维护者**: BKFlow Team
