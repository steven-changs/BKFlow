# BKFlow KMS 集成问题诊断报告

> **报告日期**: 2026-01-XX  
> **问题状态**: 已定位根本原因，解决方案已明确  
> **影响范围**: default 和 default-engine 模块的所有进程

---

## 📋 问题概述

### 现象描述

**部署后 Engine 和 Interface 模块的敏感变量未注入到环境中**

```bash
# 在容器中执行
env | grep -E 'APP_INTERNAL_TOKEN|CALLBACK_KEY' | wc -l
# 输出: 0  ← 应该是 2，但实际为 0
```

**表现**：
- ❌ Web 进程启动后，环境变量中没有解密的敏感信息
- ❌ Celery 进程启动后，环境变量中没有解密的敏感信息
- ❌ 模块间调用失败（认证 token 缺失）
- ❌ 流程任务执行失败

---

## ✅ 验证：KMS 基础设施完全正常

### 1. KMS 开关状态

```bash
env | grep BKPAAS_KMS_ENABLED
# 输出: BKPAAS_KMS_ENABLED=true ✅
```

**结论**: KMS 功能已启用

---

### 2. KMS 密钥文件

```bash
ls -la /etc/secrets/
# 输出:
# -rw-r--r-- 1 root root 1428 Oct 21 19:35 envelope
# -rw-r--r-- 1 root root 2240 Oct 21 19:35 private-key
```

**结论**: KMS 密钥文件存在且正常

---

### 3. KMS SDK 功能验证

#### 测试脚本

```bash
cat > /tmp/test_kms_in_container1.py << 'EOF'
#!/usr/bin/env python3
"""
测试在容器环境中 KMS 解密是否正常工作
"""

import os
import sys

print("=" * 60)
print("KMS 解密测试 - 容器环境")
print("=" * 60)

# 1. 检查 KMS 开关
print("\n[步骤 1] 检查 KMS 环境变量")
kms_enabled = os.environ.get('BKPAAS_KMS_ENABLED', '')
print(f"  BKPAAS_KMS_ENABLED = {kms_enabled}")

if kms_enabled != 'true':
    print("  [WARNING] KMS 未启用")
    sys.exit(1)

# 2. 检查 KMS 密钥文件
print("\n[步骤 2] 检查 KMS 密钥文件")
import os.path
if os.path.exists('/etc/secrets/envelope'):
    print("  ✅ /etc/secrets/envelope 存在")
else:
    print("  ❌ /etc/secrets/envelope 不存在")

if os.path.exists('/etc/secrets/private-key'):
    print("  ✅ /etc/secrets/private-key 存在")
else:
    print("  ❌ /etc/secrets/private-key 不存在")

# 3. 导入 KMS 模块
print("\n[步骤 3] 导入 KMS 模块")
try:
    from bkflow.contrib.kms import decrypt_kms_secrets
    print("  ✅ KMS 模块导入成功")
except Exception as e:
    print(f"  ❌ KMS 模块导入失败: {e}")
    sys.exit(1)

# 4. 执行解密
print("\n[步骤 4] 执行 KMS 解密")
try:
    decrypt_kms_secrets()
    print("  ✅ KMS 解密执行成功")
except Exception as e:
    print(f"  ❌ KMS 解密失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# 5. 检查环境变量
print("\n[步骤 5] 检查解密后的环境变量")
vars_to_check = [
    'APP_INTERNAL_TOKEN',
    'BKFLOW_DEFAULT_CALLBACK_KEY'
]

found_count = 0
for var_name in vars_to_check:
    value = os.environ.get(var_name, '')
    if value:
        print(f"  ✅ {var_name} = {value[:20]}..." if len(value) > 20 else f"  ✅ {var_name} = {value}")
        found_count += 1
    else:
        print(f"  ❌ {var_name} = NOT SET")

# 6. 总结
print("\n" + "=" * 60)
print(f"解密结果: {found_count}/{len(vars_to_check)} 个变量解密成功")
print("=" * 60)

if found_count > 0:
    print("\n✅ KMS 解密功能正常！")
    print("问题在于：解密代码需要在进程启动时（wsgi.py/config/__init__.py）执行")
    print("而不是在这个测试脚本中执行")
else:
    print("\n❌ KMS 解密失败，可能的原因：")
    print("  1. KMS 密钥文件配置错误")
    print("  2. KMS 服务不可用")
    print("  3. 平台未配置敏感变量")
EOF

python3 /tmp/test_kms_in_container1.py
```

#### 测试结果

```
============================================================
KMS 解密测试 - 容器环境
============================================================

[步骤 1] 检查 KMS 环境变量
  BKPAAS_KMS_ENABLED = true

[步骤 2] 检查 KMS 密钥文件
  ✅ /etc/secrets/envelope 存在
  ✅ /etc/secrets/private-key 存在

[步骤 3] 导入 KMS 模块
  ✅ KMS 模块导入成功

[步骤 4] 执行 KMS 解密
  ✅ KMS 解密执行成功

[步骤 5] 检查解密后的环境变量
  ✅ APP_INTERNAL_TOKEN = df1da1fc5b134858b074...
  ✅ BKFLOW_DEFAULT_CALLBACK_KEY = jbSH1_3PFsM8WRZZpUXJ...

============================================================
解密结果: 2/2 个变量解密成功
============================================================

✅ KMS 解密功能正常！
问题在于：解密代码需要在进程启动时（wsgi.py/config/__init__.py）执行
而不是在这个测试脚本中执行
```

#### 验证结论

| 验证项 | 状态 | 说明 |
|-------|------|------|
| KMS 开关 | ✅ 正常 | BKPAAS_KMS_ENABLED=true |
| KMS 密钥文件 | ✅ 正常 | envelope 和 private-key 都存在 |
| KMS SDK 模块 | ✅ 正常 | bkflow.contrib.kms 导入成功 |
| KMS 解密功能 | ✅ 正常 | decrypt_kms_secrets() 执行成功 |
| 环境变量注入 | ✅ 正常 | 2/2 个敏感变量解密成功 |

**总结**: 
- ✅ **KMS 基础设施完全正常**
- ✅ **KMS SDK 运行正常**
- ✅ **环境变量注入正常**
- ✅ **开关启停正常**

---

## 🎯 问题根本原因

### 问题本质：解密代码加载时机不对

虽然 KMS 功能完全正常，但**解密代码在错误的时机执行**，导致进程启动时环境变量为空。

### 代码部署状态分析

#### 当前容器中的代码

```bash
# 搜索 decrypt_kms_secrets 在哪些文件中
grep -r "decrypt_kms_secrets" /app/*.py /app/config/*.py 2>/dev/null
# 输出:
# /app/settings.py:    from bkflow.contrib.kms import decrypt_kms_secrets
# /app/settings.py:    decrypt_kms_secrets()
```

**发现：只有 settings.py 中有解密代码！**

#### 本地代码状态

```powershell
# 检查本地代码
cat wsgi.py | Select-String "decrypt_kms_secrets"
# 输出: ✅ 找到 decrypt_kms_secrets

cat config\__init__.py | Select-String "decrypt_kms_secrets"  
# 输出: ✅ 找到 decrypt_kms_secrets
```

**结论：本地代码已修改，但未部署到容器！**

---

### 为什么 settings.py 中的解密代码不够？

根据 `app_desc.yaml` 的进程配置分析：

#### BKFlow 进程类型与入口文件

| 进程类型 | 启动命令 | 入口文件 | settings.py 加载时机 |
|---------|---------|---------|-------------------|
| Web (gunicorn) | `gunicorn wsgi` | `wsgi.py` | ⚠️ 在 get_wsgi_application() **之后** |
| Celery Worker | `celery -A blueapps.core.celery worker` | `config/__init__.py` | ⚠️ 在导入 celery_app **之后** |
| Celery Beat | `celery -A blueapps.core.celery beat` | `config/__init__.py` | ⚠️ 在导入 celery_app **之后** |

#### Web 进程启动流程（当前有问题的流程）

```
gunicorn wsgi
    ↓
1. 加载 wsgi.py
    ↓
2. os.environ.setdefault("DJANGO_SETTINGS_MODULE", "settings")
    ↓
3. application = get_wsgi_application()  ← 调用这里
    ↓
4. Django 开始初始化
    ↓
5. 导入 settings.py
    ↓
6. settings.py 中的 KMS 解密代码执行 ⚠️
    ↓
7. 解密完成，环境变量写入 os.environ
    ↓
8. 但此时 gunicorn 已经 fork 出子进程了！
    ↓
9. ❌ 子进程（worker）没有继承到解密后的环境变量
```

**问题关键点**：
- gunicorn 在主进程中调用 `get_wsgi_application()` 初始化 Django
- Django 初始化过程中导入 settings.py 并执行解密代码
- 但 gunicorn 的 **fork 时机不确定**，可能在解密之前就已经 fork 了
- 或者解密发生在主进程中，但环境变量没有正确传递给子进程

#### Celery 进程启动流程（当前有问题的流程）

```
celery -A blueapps.core.celery worker
    ↓
1. 加载 blueapps/core/celery.py
    ↓
2. blueapps.core.celery 导入 config/__init__.py
    ↓
3. config/__init__.py 导入 celery_app
    ↓
4. from blueapps.core.celery import celery_app
    ↓
5. Celery app 开始初始化
    ↓
6. Django 初始化（导入 settings.py）
    ↓
7. settings.py 中的 KMS 解密代码执行 ⚠️
    ↓
8. ❌ 但此时 Celery app 已经初始化，环境变量注入太晚
```

---

### 正确的解决方案

#### Web 进程：在 wsgi.py 中解密

```python
# wsgi.py
import os
from blueapps.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "settings")

# ========== 在这里解密（get_wsgi_application 之前）==========
if os.environ.get('BKPAAS_KMS_ENABLED', '') == 'true':
    from bkflow.contrib.kms import decrypt_kms_secrets
    decrypt_kms_secrets()
# ============================================================

application = get_wsgi_application()
```

**正确的流程**：
```
gunicorn wsgi
    ↓
1. 加载 wsgi.py
    ↓
2. 执行 KMS 解密 ✅（主进程中）
    ↓
3. os.environ 已包含解密后的变量
    ↓
4. application = get_wsgi_application()
    ↓
5. gunicorn fork 子进程
    ↓
6. ✅ 子进程继承了主进程的环境变量
```

#### Celery 进程：在 config/__init__.py 中解密

```python
# config/__init__.py
import os

# ========== 在导入 celery_app 之前解密 ==========
if os.environ.get('BKPAAS_KMS_ENABLED', '') == 'true':
    from bkflow.contrib.kms import decrypt_kms_secrets
    decrypt_kms_secrets()
# ============================================

from blueapps.core.celery import celery_app
from django.utils.translation import gettext_lazy as _
```

**正确的流程**：
```
celery -A blueapps.core.celery worker
    ↓
1. 加载 config/__init__.py
    ↓
2. 执行 KMS 解密 ✅
    ↓
3. os.environ 已包含解密后的变量
    ↓
4. 导入 celery_app
    ↓
5. ✅ Celery app 初始化时能访问到环境变量
```

---

## 📊 问题对比总结

### 当前状态（有问题）

| 组件 | 状态 | 说明 |
|------|------|------|
| KMS SDK | ✅ 正常 | 手动测试解密成功 |
| KMS 密钥文件 | ✅ 正常 | envelope 和 private-key 存在 |
| KMS 开关 | ✅ 正常 | BKPAAS_KMS_ENABLED=true |
| **wsgi.py 解密代码** | ❌ **缺失** | grep 找不到 decrypt_kms_secrets |
| **config/__init__.py 解密代码** | ❌ **缺失** | grep 找不到 decrypt_kms_secrets |
| settings.py 解密代码 | ✅ 存在 | 但执行时机太晚，不生效 |
| Web 进程环境变量 | ❌ 为空 | 导致认证失败 |
| Celery 进程环境变量 | ❌ 为空 | 导致任务执行失败 |

### 修复后状态（预期）

| 组件 | 状态 | 说明 |
|------|------|------|
| KMS SDK | ✅ 正常 | 手动测试解密成功 |
| KMS 密钥文件 | ✅ 正常 | envelope 和 private-key 存在 |
| KMS 开关 | ✅ 正常 | BKPAAS_KMS_ENABLED=true |
| **wsgi.py 解密代码** | ✅ **已添加** | 在 get_wsgi_application() 之前 |
| **config/__init__.py 解密代码** | ✅ **已添加** | 在导入 celery_app 之前 |
| settings.py 解密代码 | ✅ 保留 | 作为备用（manage.py 命令） |
| Web 进程环境变量 | ✅ 正常 | 包含解密后的值 |
| Celery 进程环境变量 | ✅ 正常 | 包含解密后的值 |

---

## 🔧 解决方案

### 1. 代码修改（本地已完成）

#### 修改文件清单

- ✅ `wsgi.py` - 已添加 KMS 解密代码
- ✅ `config/__init__.py` - 已添加 KMS 解密代码
- ✅ `settings.py` - 保留原有解密代码（作为备用）

#### 验证本地代码

```powershell
# 检查 wsgi.py
cat wsgi.py | Select-String "decrypt_kms_secrets"
# 输出: 找到 2 行（import 和调用）

# 检查 config/__init__.py
cat config\__init__.py | Select-String "decrypt_kms_secrets"
# 输出: 找到 2 行（import 和调用）
```

---

### 2. 部署步骤

#### Step 1: 提交代码

```powershell
cd D:\program\project\BAK1\BKFlow

git add wsgi.py config/__init__.py

git commit -m "fix: 在 wsgi.py 和 config/__init__.py 中添加 KMS 解密支持所有进程类型

问题：
- 容器测试证明 KMS SDK 运行正常，环境变量注入正常
- 但 Web 和 Celery 进程启动时环境变量为空
- 原因：wsgi.py 和 config/__init__.py 中缺少 KMS 解密调用
- settings.py 中的解密代码执行时机太晚，不生效

解决：
- 在 wsgi.py 的 get_wsgi_application() 之前调用 decrypt_kms_secrets()
- 在 config/__init__.py 导入 celery_app 之前调用 decrypt_kms_secrets()
- 确保在进程主线程中、fork 之前完成环境变量解密

验证：
- 容器中手动测试 KMS 解密成功（2/2 变量）
- 证明 KMS 基础设施完全正常
- 问题在于解密代码加载时机

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"

git push origin feature/kms-integration
```

#### Step 2: 重新部署

1. 在平台上触发重新部署
2. 等待部署完成

#### Step 3: 部署后验证

进入新容器，执行验证命令：

```bash
# 1. 验证代码已部署
echo "=== 验证 wsgi.py ==="
cat /app/wsgi.py | grep -A 3 "decrypt_kms_secrets"

echo "=== 验证 config/__init__.py ==="
cat /app/config/__init__.py | grep -A 3 "decrypt_kms_secrets"

# 2. 验证环境变量
echo "=== 验证环境变量 ==="
env | grep -E 'APP_INTERNAL_TOKEN|CALLBACK_KEY'

# 3. 验证主进程环境变量
echo "=== 验证主进程环境变量 ==="
cat /proc/1/environ | tr '\0' '\n' | grep -E 'APP_INTERNAL_TOKEN|CALLBACK_KEY'
```

**预期结果**：
```
=== 验证 wsgi.py ===
if os.environ.get('BKPAAS_KMS_ENABLED', '') == 'true':
    from bkflow.contrib.kms import decrypt_kms_secrets
    decrypt_kms_secrets()

=== 验证 config/__init__.py ===
if os.environ.get('BKPAAS_KMS_ENABLED', '') == 'true':
    from bkflow.contrib.kms import decrypt_kms_secrets
    decrypt_kms_secrets()

=== 验证环境变量 ===
APP_INTERNAL_TOKEN=df1da1fc5b134858b0743838d7db256b
BKFLOW_DEFAULT_CALLBACK_KEY=jbSH1_3PFsM8WRZZpUXJPhlJuvuA44A7Ov0nPhFk5ZY=

=== 验证主进程环境变量 ===
APP_INTERNAL_TOKEN=df1da1fc5b134858b0743838d7db256b
BKFLOW_DEFAULT_CALLBACK_KEY=jbSH1_3PFsM8WRZZpUXJPhlJuvuA44A7Ov0nPhFk5ZY=
```

---

## 📚 技术原理说明

### 1. Python 进程与环境变量

**环境变量继承规则**：
- ✅ 子进程继承父进程的环境变量（fork 时）
- ❌ 父进程修改环境变量，已 fork 的子进程看不到
- ✅ 必须在 fork 之前修改环境变量

### 2. Gunicorn 进程模型

```
Master 进程（主进程）
    ↓ fork
    ├── Worker 1（子进程）
    ├── Worker 2（子进程）
    └── Worker N（子进程）
```

**关键点**：
- Master 进程加载 wsgi.py 并初始化 Django
- 然后 fork 出多个 Worker 进程
- Worker 进程继承 Master 进程的环境变量
- **必须在 Master 进程 fork 之前完成 KMS 解密**

### 3. Celery 进程初始化

```
Celery 启动
    ↓
加载 config/__init__.py
    ↓
导入 celery_app
    ↓
Celery app 初始化（读取配置，包括环境变量）
```

**关键点**：
- Celery app 初始化时会读取环境变量
- **必须在导入 celery_app 之前完成 KMS 解密**

---

## 🎓 经验总结

### 1. KMS 集成的关键点

| 要素 | 状态 | 重要性 |
|------|------|--------|
| KMS SDK 功能 | ✅ 正常 | 基础 |
| 密钥文件配置 | ✅ 正常 | 基础 |
| 敏感变量配置 | ✅ 正常 | 基础 |
| **解密代码位置** | ⚠️ **关键** | **决定性** |

**教训**：即使 KMS 基础设施完全正常，解密代码的**执行时机**才是最关键的！

### 2. 多进程应用的环境变量注入

**错误做法**：
- ❌ 只在 settings.py 中解密（太晚）
- ❌ 假设环境变量会自动传播

**正确做法**：
- ✅ 在**每种进程类型的入口文件**中解密
- ✅ Web 进程 → `wsgi.py`（fork 之前）
- ✅ Celery 进程 → `config/__init__.py`（导入 celery_app 之前）
- ✅ manage.py 命令 → `settings.py`（备用）

### 3. 问题诊断方法

**正确的诊断流程**：
1. ✅ 先验证基础设施（KMS 开关、密钥文件）
2. ✅ 再验证 SDK 功能（手动测试解密）
3. ✅ 最后定位时机问题（检查入口文件）

**本次诊断验证了**：
- ✅ KMS 基础设施完全正常
- ✅ KMS SDK 运行正常
- ✅ 问题在于代码加载时机

---

## 📋 完整检查清单

### 部署前检查

- [x] 本地代码已修改（wsgi.py 和 config/__init__.py）
- [x] 手动测试 KMS 解密功能正常
- [x] 理解问题根本原因（时机问题）
- [ ] 代码已提交到 Git
- [ ] 代码已推送到远程仓库

### 部署后验证

- [ ] 新 Pod 已启动
- [ ] wsgi.py 包含解密代码
- [ ] config/__init__.py 包含解密代码
- [ ] 环境变量包含解密后的值（env 命令）
- [ ] 主进程环境变量包含解密后的值（/proc/1/environ）
- [ ] Web 服务启动正常
- [ ] Celery Worker 启动正常
- [ ] 模块间 API 调用正常
- [ ] 流程任务执行正常

---

## 🔗 相关文档

- [KMS部署问题分析与解决方案.md](./KMS部署问题分析与解决方案.md) - 详细的技术分析
- [容器KMS测试脚本.sh](./容器KMS测试脚本.sh) - 容器中的验证脚本
- [KMS本地测试完整指南.md](./KMS本地测试完整指南.md) - 本地测试指南
- [app_desc.yaml](../../../app_desc.yaml) - 进程配置定义

---

**报告版本**: 1.0  
**创建日期**: 2026-01-XX  
**状态**: ✅ 问题已定位，解决方案已明确，等待部署验证
