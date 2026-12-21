# PR #962 修复指南

## 📋 概述

本文档是 PR #962 代码评审意见的完整修复方案。修复内容包括依赖冲突解决、重复代码清理和代码优化。

---

## 🔍 评审问题总结

### 1. 依赖冲突
- `bk-crypto-python-sdk==2.0.1` 与 `bk-kms-sdk` 要求的 `bk-crypto-python-sdk==4.1.1` 冲突
- `cryptography==42.0.4` 不满足 `bk-crypto-python-sdk==4.1.1` 的要求（需要 ≥44.0.0）

### 2. 重复调用
- `manage.py` 和 `wsgi.py` 中重复调用 `decrypt_kms_secrets()`
- `settings.py` 中重复调用

### 3. 代码冗余
- `kms.py` 中不必要的 ImportError 检查
- `kms.py` 中冗余的文件存在性检查
- `is_kms_enabled()` 函数只在 example 中使用
- `contrib/kms_example.py` 位置不当

---

## 🛠️ 修复步骤

### 步骤 1：修复依赖冲突 (requirements.txt)

**文件路径**: `D:\program\project\BAK1\BKFlow\requirements.txt`

**定位**: 第 28-30 行

**原内容**:
```python
cryptography==42.0.4
bk-crypto-python-sdk==2.0.1
bk-kms-sdk[gm]==1.0.0
```

**修改为**:
```python
cryptography==50.0.2
bk-kms-sdk[gm]==1.0.0
```

**说明**:
- 升级 `cryptography` 从 42.0.4 → 50.0.2
- 删除 `bk-crypto-python-sdk==2.0.1`（bk-kms-sdk 会自动安装 4.1.1）
- ✅ 已验证：cryptography 升级不影响现有功能（项目仅使用 Fernet API，完全兼容）

---

### 步骤 2：删除 manage.py 中的重复调用

**文件路径**: `D:\program\project\BAK1\BKFlow\manage.py`

**定位**: 第 24-26 行

**删除内容**:
```python
    # 解密 KMS 敏感环境变量（必须在 Django 初始化之前）
    from bkflow.contrib.kms import decrypt_kms_secrets
    decrypt_kms_secrets()
```

**修改后的 manage.py**:
```python
# -*- coding: utf-8 -*-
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
import os
import sys

if __name__ == "__main__":
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "settings")

    from django.core.management import execute_from_command_line

    execute_from_command_line(sys.argv)
```

---

### 步骤 3：检查并修复 wsgi.py

**可能的文件路径**:
- `D:\program\project\BAK1\BKFlow\runtime\wsgi.py`
- `D:\program\project\BAK1\BKFlow\wsgi.py`

**操作**:
1. 先读取文件检查是否存在
2. 如果存在，查找并删除以下内容:

```python
# 删除这些行
# 解密 KMS 敏感环境变量（必须在 Django 初始化之前）
from bkflow.contrib.kms import decrypt_kms_secrets
decrypt_kms_secrets()
```

**如果文件不存在，跳过此步骤**

---

### 步骤 4：修复 settings.py 重复调用

**文件路径**: `D:\program\project\BAK1\BKFlow\config\settings.py`

**操作**:
1. 读取文件找到 KMS 相关代码
2. 删除无条件调用的 `decrypt_kms_secrets()`
3. 只保留带环境变量检查的版本

**需要保留的正确代码**:
```python
# 只保留这个带检查的版本
if os.environ.get('BKPAAS_KMS_ENABLED','') == 'true':
    from bkflow.contrib.kms import decrypt_kms_secrets
    decrypt_kms_secrets()
```

**需要删除的错误代码**（如果存在）:
```python
# 删除这种无条件调用
from bkflow.contrib.kms import decrypt_kms_secrets
decrypt_kms_secrets()
```

---

### 步骤 5：优化 kms.py 代码

**文件路径**: `D:\program\project\BAK1\BKFlow\bkflow\contrib\kms.py`

**完整替换为以下内容**:

```python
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
KMS 敏感变量解密模块

根据蓝鲸 PaaS 平台 KMS 规范，从 /etc/secrets 读取加密信封和私钥，
解密后将敏感变量写回进程环境变量。

使用方式：
    from bkflow.contrib.kms import decrypt_kms_secrets

    # 在应用入口处调用
    decrypt_kms_secrets()
"""

import json
import logging
import os
from pathlib import Path

logger = logging.getLogger(__name__)


def decrypt_kms_secrets():
    """
    解密 KMS 加密的敏感环境变量

    平台开启 KMS 后，容器内会提供：
    - BKPAAS_KMS_ENABLED=true (开关)
    - /etc/secrets/envelope (加密后的敏感配置)
    - /etc/secrets/private-key (解密用的私钥)

    解密后的变量会写回 os.environ，业务代码可以正常读取环境变量。
    """
    # 检查是否启用 KMS
    kms_enabled = os.environ.get("BKPAAS_KMS_ENABLED", "").lower() == "true"

    if not kms_enabled:
        logger.info("KMS not enabled (BKPAAS_KMS_ENABLED != true), skipping decryption")
        return

    logger.info("KMS enabled, starting to decrypt secrets...")

    # 导入 bk-kms-sdk
    from bk_kms import decrypt

    # 读取信封和私钥
    secrets_root = Path("/etc/secrets")
    envelope_file = secrets_root / "envelope"
    private_key_file = secrets_root / "private-key"

    try:
        # 读取文件内容
        envelope = envelope_file.read_text(encoding="utf-8").strip()
        private_key = private_key_file.read_text(encoding="utf-8").strip()

        logger.info(f"Read envelope from {envelope_file}")
        logger.info(f"Read private key from {private_key_file}")

        # 解密信封
        plaintext = decrypt(envelope=envelope, private_key=private_key)

        # 解析 JSON
        config = json.loads(plaintext)

        # 提取敏感变量（只使用 env 字段）
        env_vars = config.get("env", {})

        if not env_vars:
            logger.warning("No environment variables found in decrypted config")
            return

        # 写回环境变量
        os.environ.update(env_vars)

        # 记录成功解密的变量名（不记录值）
        var_names = list(env_vars.keys())
        logger.info(f"Successfully decrypted and loaded {len(var_names)} environment variables: {', '.join(var_names)}")

    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse decrypted config as JSON: {e}")
        raise
    except Exception as e:
        logger.error(f"Failed to decrypt KMS secrets: {e}")
        raise
```

**优化说明**:
- ✅ 删除了不必要的 ImportError 检查（requirements.txt 已包含依赖）
- ✅ 删除了冗余的文件存在性检查（`read_text()` 会自动抛出 FileNotFoundError）
- ✅ 删除了 `is_kms_enabled()` 函数（只在 example 中使用，且已删除 example）

---

### 步骤 6：删除示例文件

**文件路径**: `D:\program\project\BAK1\BKFlow\bkflow\contrib\kms_example.py`

**操作**: 直接删除整个文件（如果存在）

**原因**: contrib 目录不适合放置示例文件

---

### 步骤 7：清理临时文件

**文件路径**: `D:\program\project\BAK1\BKFlow\test_requirements.txt`

**操作**: 删除此临时测试文件

---

## 🚫 不要修改的文件

以下文件按用户要求**保持不动**:

1. `D:\program\project\BAK1\BKFlow\config\dev.py`
   - 保留 `setup_middleware()` 调用（本地开发用）

2. `D:\program\project\BAK1\BKFlow\docs\KMS_FINAL_SUMMARY.md`
   - 保持原样

---

## ✅ 验证步骤

修复完成后，按以下顺序验证：

### 1. 检查依赖冲突
```powershell
D:\program\env\bkflow_env\Scripts\python.exe -m pip check
```

### 2. 重新安装依赖
```powershell
D:\program\env\bkflow_env\Scripts\python.exe -m pip install -r requirements.txt
```

### 3. 验证关键包版本
```powershell
D:\program\env\bkflow_env\Scripts\python.exe -m pip show cryptography bk-crypto-python-sdk bk-kms-sdk
```

**期望输出**:
- `cryptography==50.0.2`
- `bk-crypto-python-sdk==4.1.1`
- `bk-kms-sdk==1.0.0`

### 4. 启动服务测试
按照项目启动手册启动服务，确认无报错

---

## 📝 提交信息

```
fix(deps): 修复 KMS 集成依赖冲突并优化代码

- 升级 cryptography 42.0.4 → 50.0.2（满足 bk-kms-sdk 要求）
- 移除 bk-crypto-python-sdk（由 bk-kms-sdk 自动安装 4.1.1）
- 删除 manage.py 和 wsgi.py 中重复的 KMS 解密调用
- 修复 settings.py 重复调用问题
- 优化 kms.py：移除冗余检查和未使用函数
- 删除 contrib 目录下的示例文件

解决 PR #962 评审意见

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
```

---

## 📊 修改汇总

| 文件 | 操作 | 说明 |
|------|------|------|
| `requirements.txt` | 修改 | 升级 cryptography，删除 bk-crypto-python-sdk |
| `manage.py` | 删除代码 | 删除重复的 KMS 解密调用 |
| `runtime/wsgi.py` 或 `wsgi.py` | 删除代码 | 删除重复的 KMS 解密调用（如存在） |
| `config/settings.py` | 删除代码 | 删除无条件的 KMS 解密调用 |
| `bkflow/contrib/kms.py` | 重写 | 简化代码，删除冗余检查 |
| `bkflow/contrib/kms_example.py` | 删除文件 | 移除示例文件 |
| `test_requirements.txt` | 删除文件 | 清理临时文件 |

---

## 📚 背景信息

### 依赖冲突原因
- `bk-kms-sdk==1.0.0` 锁定了 `bk-crypto-python-sdk==4.1.1`
- `bk-crypto-python-sdk==4.1.1` 要求 `cryptography>=44.0.0,<51.0.0`
- 原有的 `cryptography==42.0.4` 不满足要求

### 依赖历史
- `cryptography==42.0.4` 由 dengyh 于 2025-07-23 提交
- `bk-crypto-python-sdk==2.0.1` 由 dengyh 于 2026-09-17 提交
- 两者在当时是兼容的，但 KMS 集成需要更新版本

### 升级安全性
✅ 项目中只使用 `cryptography.fernet.Fernet` API
✅ Fernet API 在 cryptography 42.x → 50.x 之间完全兼容
✅ 不影响现有加密功能（回调 URL 和 token 加密）

---

## 🎯 快速执行命令（新会话中使用）

将以下命令复制到新会话中执行：

```markdown
请按照 D:\program\project\BAK1\BKFlow\PR962_FIX_GUIDE.md 文档修复 PR #962 的所有问题
```

---

## ❓ 常见问题

### Q1: 为什么要删除 bk-crypto-python-sdk 行？
A: bk-kms-sdk 依赖 bk-crypto-python-sdk==4.1.1，pip 会自动安装正确版本。显式指定 2.0.1 会导致冲突。

### Q2: cryptography 升级会影响功能吗？
A: 不会。项目只使用 Fernet API，该 API 在 42.x 到 50.x 之间完全兼容。

### Q3: 为什么要删除多处 decrypt_kms_secrets() 调用？
A: 只需在 settings.py 中调用一次即可。manage.py 和 wsgi.py 都会加载 settings.py，重复调用是冗余的。

### Q4: wsgi.py 文件找不到怎么办？
A: 如果文件不存在，跳过该步骤即可。可能项目结构中没有这个文件。

---

**文档创建时间**: 2024
**适用 PR**: #962
**项目**: BKFlow (TencentBlueKing)
