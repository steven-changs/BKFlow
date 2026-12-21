# BKFlow PaaS 容器部署 KMS 解密问题分析与解决方案

> **问题**: 在未添加 KMS 解密代码到 `manage.py`、`wsgi.py`、`config/__init__.py` 的情况下，部署到 PaaS 容器后服务启动失败，访问报 500 错误
> 
> **根因**: PaaS 容器注入的敏感变量是加密状态，但应用启动时未解密，导致配置错误或服务启动失败
> 
> **文档版本**: v1.0 - 2026-10-22

---

## 📋 问题分析

### 1. PaaS 容器中的 KMS 工作流程

```
┌─────────────────────────────────────────────────────────────────┐
│ PaaS 容器启动流程                                                │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  1. PaaS 平台注入环境变量（加密状态）                             │
│     ├─ APP_INTERNAL_TOKEN = "base64_encrypted_content..."      │
│     ├─ BKFLOW_DEFAULT_CALLBACK_KEY = "base64_encrypted..."     │
│     └─ INTERFACE_APP_INTERNAL_TOKEN = "base64_encrypted..."    │
│                                                                 │
│  2. 应用进程启动                                                │
│     ├─ WSGI: gunicorn wsgi:application                         │
│     ├─ Django: manage.py runserver / migrate                   │
│     └─ Celery: celery -A config worker                         │
│                                                                 │
│  3. 如果没有解密代码 ❌                                          │
│     ├─ Django 读取加密的环境变量                               │
│     ├─ 配置初始化失败（无法解析加密内容）                        │
│     └─ 服务启动失败 → 500 错误                                 │
│                                                                 │
│  4. 如果有解密代码 ✅                                            │
│     ├─ 在 Django 初始化前调用 KMS SDK 解密                     │
│     ├─ 环境变量被替换为明文                                    │
│     └─ Django 正常读取配置 → 服务启动成功                      │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

### 2. 三个关键文件的作用

| 文件 | 作用场景 | 启动命令 | 是否必需 |
|------|---------|---------|---------|
| `wsgi.py` | WSGI 服务器启动 | `gunicorn wsgi:application` | ✅ 必需 |
| `manage.py` | Django 管理命令 | `python manage.py runserver/migrate/...` | ✅ 必需 |
| `config/__init__.py` | Celery Worker 启动 | `celery -A config worker` | ✅ 必需 |

**结论**: 三个文件都需要添加 KMS 解密代码，确保所有启动方式都能正确解密。

---

## 🚨 PaaS 部署失败的具体原因

### 问题 1: Interface/Engine 服务 500 错误

**原因分析**:
```python
# PaaS 容器中的环境变量（加密状态）
os.environ['APP_INTERNAL_TOKEN'] = "AgBkb2ZsYXNoY2FyZDEyMzQ1Njc4..."  # base64 加密内容

# 如果 wsgi.py 没有解密代码
# Django 启动时直接读取加密内容
from config.default import APP_INTERNAL_TOKEN
# APP_INTERNAL_TOKEN = "AgBkb2ZsYXNoY2FyZDEyMzQ1Njc4..."  ❌ 加密内容

# 其他服务调用时使用加密的 token
requests.post(url, headers={"X-Bkapi-Authorization": APP_INTERNAL_TOKEN})
# ❌ 认证失败 → 500 错误
```

### 问题 2: Celery Worker 无法连接或任务失败

**原因分析**:
```python
# 如果 config/__init__.py 没有解密代码
# Celery 启动时使用加密的配置
BROKER_URL = os.environ['CELERY_BROKER_URL']  # 可能包含加密的密码
# ❌ 连接 Redis/RabbitMQ 失败

# 或者任务执行时调用加密的 token
# ❌ 任务执行失败
```

---

## ✅ 解决方案

### 方案 1: 标准部署（推荐）

在三个关键文件中都添加 KMS 解密代码：

#### 1.1 修改 `wsgi.py`

```python
# wsgi.py
import os
from blueapps.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "settings")

# ========== KMS 解密（生产环境必需）==========
if os.environ.get('BKPAAS_KMS_ENABLED', '') == 'true':
    from bkflow.contrib.kms import decrypt_kms_secrets
    decrypt_kms_secrets()
# ==============================================

application = get_wsgi_application()
```

**作用**: 确保 gunicorn/uwsgi 启动的 Interface/Engine 服务能正确解密。

#### 1.2 修改 `manage.py`

```python
# manage.py
import os
import sys

if __name__ == "__main__":
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "settings")

    # ========== KMS 解密（生产环境必需）==========
    if os.environ.get('BKPAAS_KMS_ENABLED', '') == 'true':
        from bkflow.contrib.kms import decrypt_kms_secrets
        decrypt_kms_secrets()
    # ==============================================

    from django.core.management import execute_from_command_line
    execute_from_command_line(sys.argv)
```

**作用**: 确保数据库迁移（`migrate`）和其他管理命令能正确解密。

#### 1.3 修改 `config/__init__.py`

```python
# config/__init__.py
import os

# ========== KMS 解密（生产环境必需）==========
if os.environ.get('BKPAAS_KMS_ENABLED', '') == 'true':
    from bkflow.contrib.kms import decrypt_kms_secrets
    decrypt_kms_secrets()
# ==============================================

from blueapps.core.celery import celery_app
# ... 其余代码 ...
```

**作用**: 确保 Celery Worker 启动时能正确解密。

---

## 🧪 本地验证

### 验证方法 1: 使用测试脚本（快速）

我们已经创建的测试脚本可以验证解密时机：

```powershell
# 位置: D:\program\project\BAK1\BKFlow\test_kms_timing_complete.ps1
.\test_kms_timing_complete.ps1
```

**预期输出**:
```
Verification Results:
  [PASS] KMS decryption code executed
  [PASS] APP_INTERNAL_TOKEN decrypted successfully
  [PASS] BKFLOW_DEFAULT_CALLBACK_KEY decrypted successfully
```

### 验证方法 2: 完整服务启动测试

#### 测试 Interface 服务

```powershell
# 设置测试环境
$env:LOCAL_KMS_TEST = "true"
$env:APP_INTERNAL_TOKEN = "test_token[ENCRYPTED]"

# 启动服务（应该看到解密日志）
python manage.py runserver 0.0.0.0:8000

# 预期日志:
# 🧪 [本地测试模式] 使用模拟 KMS 解密
# [KMS MOCK] 开始模拟解密...
#   ✅ APP_INTERNAL_TOKEN: test_token[ENCRYPTED] → test_token[DECRYPTED]
```

#### 测试 Celery Worker

```powershell
$env:LOCAL_KMS_TEST = "true"
$env:APP_INTERNAL_TOKEN = "test_token[ENCRYPTED]"

celery -A config worker -Q celery,default -l info -P gevent -c 100

# 预期日志: 同样应该看到解密日志
```

---

## 🔍 本地是否存在同样问题？

### 回答: **本地不存在此问题**

**原因**:

1. **本地环境变量是明文**
   ```
   # 本地 .env 文件
   APP_INTERNAL_TOKEN=local-dev-token  # ✅ 明文，无需解密
   ```

2. **PaaS 环境变量是密文**
   ```
   # PaaS 容器注入
   APP_INTERNAL_TOKEN=AgBkb2ZsYXNoY2FyZDEyMzQ1Njc4...  # ❌ 密文，必须解密
   ```

3. **本地测试需要模拟**
   - 我们创建了 `kms_mock.py` 来模拟 PaaS 的加密/解密流程
   - 通过 `[ENCRYPTED]` → `[DECRYPTED]` 标记验证解密时机
   - 但本地实际运行时不需要解密（环境变量本来就是明文）

### 对比表

| 环境 | 环境变量状态 | 是否需要解密 | 如何验证 |
|------|------------|-------------|---------|
| 本地开发 | 明文 | ❌ 不需要 | 服务正常启动即可 |
| PaaS 容器 | 密文（base64） | ✅ 必须 | 添加解密代码后才能启动 |
| 本地测试 | 模拟密文 `[ENCRYPTED]` | ✅ 用于测试 | 验证解密代码是否执行 |

---

## 📝 部署检查清单

### 部署前检查

- [ ] `bkflow/contrib/kms.py` 存在且包含 `decrypt_kms_secrets()` 函数
- [ ] `wsgi.py` 已添加 KMS 解密代码
- [ ] `manage.py` 已添加 KMS 解密代码
- [ ] `config/__init__.py` 已添加 KMS 解密代码
- [ ] 已安装 `bk_kms_sdk` 依赖包
- [ ] `app_desc.yaml` 中已配置敏感变量

### 部署后验证

- [ ] Interface 服务启动成功（无 500 错误）
- [ ] Engine 服务启动成功
- [ ] Celery Worker 启动成功
- [ ] 查看容器日志，确认没有 KMS 解密错误
- [ ] 测试 API 调用，确认 token 认证正常

---

## 🐛 常见错误排查

### 错误 1: 服务启动失败，日志显示 "KMS SDK not found"

**原因**: 缺少 `bk_kms_sdk` 依赖

**解决**:
```bash
pip install bk_kms_sdk-1.0.0-py3-none-any.whl
```

### 错误 2: 服务启动失败，日志显示 "Module 'bkflow.contrib.kms' not found"

**原因**: `kms.py` 文件不存在或路径错误

**解决**:
```bash
# 确认文件存在
ls bkflow/contrib/kms.py

# 确认 __init__.py 存在
ls bkflow/contrib/__init__.py
```

### 错误 3: 服务启动成功，但 API 调用认证失败

**原因**: 解密代码未执行或解密失败

**排查**:
```python
# 在容器中检查环境变量
import os
print(os.environ.get('APP_INTERNAL_TOKEN'))
# 如果仍然是 base64 内容，说明解密失败
```

### 错误 4: Celery Worker 任务执行失败

**原因**: `config/__init__.py` 未添加解密代码

**解决**: 确认 `config/__init__.py` 第一行就是 KMS 解密代码

---

## 📚 相关文档

- **本地测试方案**: `D:\program\project\BAK1\BKFlow\owner\需求\8、KMS\本地KMS解密时机测试方案.md`
- **KMS 集成文档**: `docs/KMS_INTEGRATION.md`
- **测试脚本位置**: 
  - `test_kms_timing_complete.ps1` - 完整验证测试
  - `test_kms_manage.py` - 单元测试
  - `scripts/test-kms-timing.ps1` - 服务启动测试

---

## 🎯 总结

### 核心要点

1. **PaaS 容器必须添加 KMS 解密代码**，否则服务启动失败
2. **三个文件都需要修改**: `wsgi.py`、`manage.py`、`config/__init__.py`
3. **本地开发不需要解密**，但可以通过测试脚本验证解密逻辑
4. **解密必须在 Django/Celery 初始化之前执行**

### 快速修复步骤

```bash
# 1. 确认 kms.py 存在
ls bkflow/contrib/kms.py

# 2. 修改三个文件（添加解密代码）
# - wsgi.py
# - manage.py  
# - config/__init__.py

# 3. 本地测试验证
.\test_kms_timing_complete.ps1

# 4. 提交代码
git add wsgi.py manage.py config/__init__.py
git commit -m "feat: 添加 KMS 解密逻辑到所有启动入口"
git push

# 5. 重新部署到 PaaS
# 6. 验证服务启动和 API 调用
```

---

**文档路径**: `D:\program\project\BAK1\BKFlow\owner\需求\8、KMS\PaaS部署KMS解密问题分析与解决方案.md`

**最后更新**: 2026-10-22
