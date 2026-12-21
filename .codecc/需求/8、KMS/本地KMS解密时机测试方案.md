# BKFlow KMS 解密时机本地验证方案

> **目的**: 在本地模拟 PaaS 环境，验证 KMS 解密代码的执行时机和效果  
> **方法**: 注入测试标记，验证解密代码是否在正确时机执行  
> **适用**: 本地开发环境（Windows）

---

## 📋 测试原理

### 测试思路

1. **模拟 PaaS 注入敏感变量**：设置环境变量，值带有 `[ENCRYPTED]` 标记
2. **修改解密函数**：解密时将 `[ENCRYPTED]` 替换为 `[DECRYPTED]`
3. **验证时机**：检查进程启动后，环境变量是否包含 `[DECRYPTED]` 标记
4. **失败保护**：如果标记不存在，启动失败并报错

### 测试标记

| 阶段 | 环境变量值 | 说明 |
|------|-----------|------|
| 注入阶段 | `token123[ENCRYPTED]` | 模拟 PaaS 注入的加密值 |
| 解密阶段 | `token123[DECRYPTED]` | 解密函数执行后的值 |
| 验证阶段 | 必须包含 `[DECRYPTED]` | 否则启动失败 |

---

## 🔧 实施步骤

### Step 1: 创建模拟解密函数

**文件路径**: `bkflow/contrib/kms_mock.py`

```python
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
```

---

### Step 2: 修改 wsgi.py（添加模拟解密）

**文件路径**: `wsgi.py`

**修改内容**:

```python
import os

from blueapps.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "settings")

# ========== 本地测试：模拟 KMS 解密 ==========
if os.environ.get('BKPAAS_KMS_ENABLED', '') == 'true':
    # 生产环境：使用真实的 KMS 解密
    from bkflow.contrib.kms import decrypt_kms_secrets
    decrypt_kms_secrets()
elif os.environ.get('LOCAL_KMS_TEST', '') == 'true':
    # 本地测试：使用模拟解密
    print("\n🧪 [本地测试模式] 使用模拟 KMS 解密\n")
    from bkflow.contrib.kms_mock import mock_decrypt_kms_secrets
    mock_decrypt_kms_secrets()
# ==============================================

application = get_wsgi_application()

# ========== 验证解密结果 ==========
if os.environ.get('LOCAL_KMS_TEST', '') == 'true':
    from bkflow.contrib.kms_mock import verify_decryption
    verify_decryption()
# =================================
```

---

### Step 3: 修改 config/__init__.py（添加模拟解密）

**文件路径**: `config/__init__.py`

**修改内容**:

```python
import os

# ========== 本地测试：模拟 KMS 解密 ==========
if os.environ.get('BKPAAS_KMS_ENABLED', '') == 'true':
    # 生产环境：使用真实的 KMS 解密
    from bkflow.contrib.kms import decrypt_kms_secrets
    decrypt_kms_secrets()
elif os.environ.get('LOCAL_KMS_TEST', '') == 'true':
    # 本地测试：使用模拟解密
    print("\n🧪 [本地测试模式] 使用模拟 KMS 解密\n")
    from bkflow.contrib.kms_mock import mock_decrypt_kms_secrets
    mock_decrypt_kms_secrets()
# ==============================================

from blueapps.core.celery import celery_app
from django.utils.translation import gettext_lazy as _

__all__ = ["celery_app", "RUN_VER", "APP_CODE", "SECRET_KEY", "BK_URL", "BASE_DIR"]

# ... 其余代码保持不变 ...
```

---

### Step 4: 创建测试启动脚本

**文件路径**: `scripts/test-kms-timing.ps1`

```powershell
# BKFlow KMS 解密时机测试脚本
param(
    [string]$Service = "interface"  # interface, engine, celery-worker
)

Write-Host "=====================================" -ForegroundColor Cyan
Write-Host "BKFlow KMS 解密时机测试" -ForegroundColor Cyan
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host ""

# 项目路径
$ProjectRoot = "D:\program\project\BAK1\BKFlow"
$VenvPath = "D:\program\env\bkflow_env"

# 激活虚拟环境
& "$VenvPath\Scripts\Activate.ps1"
Set-Location $ProjectRoot

# 设置本地测试模式
$env:LOCAL_KMS_TEST = "true"
$env:BKPAAS_KMS_ENABLED = "false"

# 模拟 PaaS 注入的加密变量（带 [ENCRYPTED] 标记）
$env:APP_INTERNAL_TOKEN = "test_app_token_12345[ENCRYPTED]"
$env:INTERFACE_APP_INTERNAL_TOKEN = "test_interface_token_67890[ENCRYPTED]"
$env:BKFLOW_DEFAULT_CALLBACK_KEY = "test_callback_key_abcdef[ENCRYPTED]"

# 设置 Django 配置
$env:DJANGO_SETTINGS_MODULE = "config.dev"

Write-Host "测试环境变量已设置:" -ForegroundColor Yellow
Write-Host "  LOCAL_KMS_TEST = $env:LOCAL_KMS_TEST" -ForegroundColor Gray
Write-Host "  APP_INTERNAL_TOKEN = $env:APP_INTERNAL_TOKEN" -ForegroundColor Gray
Write-Host "  BKFLOW_DEFAULT_CALLBACK_KEY = $env:BKFLOW_DEFAULT_CALLBACK_KEY" -ForegroundColor Gray
Write-Host ""

# 根据参数启动对应服务
switch ($Service.ToLower()) {
    "interface" {
        Write-Host "启动 Interface 服务（测试 wsgi.py 解密时机）..." -ForegroundColor Yellow
        $env:BKFLOW_MODULE_TYPE = "interface"
        python manage.py runserver 0.0.0.0:8000
    }
    "engine" {
        Write-Host "启动 Engine 服务（测试 wsgi.py 解密时机）..." -ForegroundColor Yellow
        $env:BKFLOW_MODULE_TYPE = "engine"
        python manage.py runserver 0.0.0.0:8001
    }
    "celery-worker" {
        Write-Host "启动 Celery Worker（测试 config/__init__.py 解密时机）..." -ForegroundColor Yellow
        $env:BKFLOW_MODULE_TYPE = "engine"
        $env:BKFLOW_CELERY_BROKER_URL = "redis://localhost:6379/0"
        celery -A config worker -Q celery,default -l info -P gevent -c 100
    }
    default {
        Write-Host "[ERROR] 未知的服务: $Service" -ForegroundColor Red
        Write-Host "可用服务: interface, engine, celery-worker" -ForegroundColor Yellow
        exit 1
    }
}
```

---

## 🧪 测试执行

### 测试 1: Interface 服务（验证 wsgi.py）

```powershell
.\scripts\test-kms-timing.ps1 -Service interface
```

**预期输出**:
```
🧪 [本地测试模式] 使用模拟 KMS 解密

============================================================
[KMS MOCK] 开始模拟解密...
============================================================
  ✅ APP_INTERNAL_TOKEN: test_app_token_12345[ENCRYPTED] → test_app_token_12345[DECRYPTED]
  ✅ BKFLOW_DEFAULT_CALLBACK_KEY: test_callback_key_abcdef[ENCRYPTED] → test_callback_key_abcdef[DECRYPTED]
============================================================
[KMS MOCK] 解密完成，共处理 2 个变量
============================================================

============================================================
[KMS VERIFY] 验证解密结果...
============================================================
  ✅ APP_INTERNAL_TOKEN: 包含 [DECRYPTED] 标记，解密已执行
  ✅ BKFLOW_DEFAULT_CALLBACK_KEY: 包含 [DECRYPTED] 标记，解密已执行
============================================================
✅✅✅ KMS 解密验证通过！所有环境变量已正确解密

Django version 4.x.x, using settings 'config.dev'
Starting development server at http://0.0.0.0:8000/
```

**✅ 测试通过** - wsgi.py 中的解密代码在正确时机执行

---

### 测试 2: Celery Worker（验证 config/__init__.py）

```powershell
.\scripts\test-kms-timing.ps1 -Service celery-worker
```

**预期输出**:
```
🧪 [本地测试模式] 使用模拟 KMS 解密

============================================================
[KMS MOCK] 开始模拟解密...
============================================================
  ✅ APP_INTERNAL_TOKEN: test_app_token_12345[ENCRYPTED] → test_app_token_12345[DECRYPTED]
  ✅ BKFLOW_DEFAULT_CALLBACK_KEY: test_callback_key_abcdef[ENCRYPTED] → test_callback_key_abcdef[DECRYPTED]
============================================================
[KMS MOCK] 解密完成，共处理 2 个变量
============================================================

celery@DESKTOP-xxx v5.x.x
...
[queues]
  .> celery
  .> default
```

**✅ 测试通过** - config/__init__.py 中的解密代码在正确时机执行

---

### 测试 3: 失败场景（验证保护机制）

**删除 wsgi.py 中的解密代码**，然后启动：

```powershell
.\scripts\test-kms-timing.ps1 -Service interface
```

**预期输出**:
```
============================================================
[KMS VERIFY] 验证解密结果...
============================================================
  ❌ APP_INTERNAL_TOKEN: 仍包含 [ENCRYPTED] 标记，解密未执行！
  ❌ BKFLOW_DEFAULT_CALLBACK_KEY: 仍包含 [ENCRYPTED] 标记，解密未执行！
============================================================

============================================================
❌❌❌ KMS 解密验证失败！
============================================================
环境变量未正确解密，可能原因：
1. 解密代码未执行
2. 解密代码执行时机太晚
3. 环境变量在解密前被清空

请检查 wsgi.py 和 config/__init__.py 中的解密代码位置
============================================================

RuntimeError: KMS 解密验证失败
```

**✅ 测试通过** - 保护机制生效，启动失败并给出明确提示

---

## 📊 测试检查清单

### 准备工作

- [ ] 创建 `bkflow/contrib/kms_mock.py`
- [ ] 修改 `wsgi.py` 添加模拟解密和验证
- [ ] 修改 `config/__init__.py` 添加模拟解密
- [ ] 创建 `scripts/test-kms-timing.ps1`

### 测试用例

- [ ] 测试 1: Interface 服务启动成功，看到 `[DECRYPTED]` 标记
- [ ] 测试 2: Engine 服务启动成功，看到 `[DECRYPTED]` 标记
- [ ] 测试 3: Celery Worker 启动成功，看到模拟解密日志
- [ ] 测试 4: 删除解密代码，启动失败并报错

### 验证结果

- [ ] 所有服务都能看到模拟解密日志
- [ ] 验证通过的消息 `✅✅✅ KMS 解密验证通过`
- [ ] 环境变量包含 `[DECRYPTED]` 标记
- [ ] 删除解密代码后启动失败

---

## 🎯 测试结论

如果所有测试通过，证明：
1. ✅ 解密代码在正确的时机执行（进程启动早期）
2. ✅ 环境变量正确注入到进程中
3. ✅ 保护机制有效，能检测到解密失败

---

## 📝 测试完成后

### 清理测试代码

测试完成后，记得删除或注释掉测试相关代码：
- `bkflow/contrib/kms_mock.py` - 仅用于测试
- `wsgi.py` 和 `config/__init__.py` 中的 `LOCAL_KMS_TEST` 相关代码

### 提交正式代码

只提交生产代码：
```python
# wsgi.py 正式版本
if os.environ.get('BKPAAS_KMS_ENABLED', '') == 'true':
    from bkflow.contrib.kms import decrypt_kms_secrets
    decrypt_kms_secrets()
```

---

**文档路径**: `D:\program\project\BAK1\BKFlow\owner\需求\8、KMS\本地KMS解密时机测试方案.md`
