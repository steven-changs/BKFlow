# BKFlow 项目 KMS 集成问题分析

> **问题日期**: 2026-01-XX  
> **问题状态**: 已定位根本原因，解决方案已明确  
> **影响范围**: default 和 default-engine 模块的所有进程

---

## 📋 问题描述

### 现象

**部署后 Web 和 Celery 进程的环境变量为空**

```bash
# 在容器中执行
env | grep -E 'APP_INTERNAL_TOKEN|CALLBACK_KEY' | wc -l
# 输出: 0  ← 应该是 2，但实际为 0
```

### 影响

- ❌ Web 进程启动后，环境变量中没有解密的敏感信息
- ❌ Celery 进程启动后，环境变量中没有解密的敏感信息
- ❌ 模块间调用失败（认证 token 缺失）
- ❌ 流程任务执行失败（环境变量缺失）

### 前置验证

根据 [KMS_SDK功能验证报告.md](./KMS_SDK功能验证报告.md)，已确认：
- ✅ KMS SDK 功能正常
- ✅ 密钥文件正常
- ✅ 环境变量注入正常
- ✅ 手动执行解密成功

**结论：KMS 基础设施完全正常，问题在项目集成层面。**

---

## 🎯 根本原因

### 问题定位：解密代码加载时机错误

虽然 KMS SDK 功能正常，但**解密代码在错误的时机执行**，导致进程启动时环境变量未注入。

---

## 🔍 代码部署状态分析

### 容器中的代码

```bash
# 搜索 decrypt_kms_secrets 在哪些文件中
grep -r "decrypt_kms_secrets" /app/*.py /app/config/*.py 2>/dev/null
```

**输出**：
```
/app/settings.py:    from bkflow.contrib.kms import decrypt_kms_secrets
/app/settings.py:    decrypt_kms_secrets()
```

**发现**：
- ✅ `settings.py` 中有解密代码
- ❌ `wsgi.py` 中**没有**解密代码
- ❌ `config/__init__.py` 中**没有**解密代码

### 本地代码

```powershell
# 检查本地代码
cat wsgi.py | Select-String "decrypt_kms_secrets"
# 输出: ✅ 找到 decrypt_kms_secrets

cat config\__init__.py | Select-String "decrypt_kms_secrets"  
# 输出: ✅ 找到 decrypt_kms_secrets
```

### 结论

**本地代码已修改，但未部署到容器！**

---

## 📊 BKFlow 进程类型与入口文件分析

根据 `app_desc.yaml` 的配置：

### 进程启动方式

| 进程类型 | 启动命令 | 入口文件 | settings.py 加载时机 |
|---------|---------|---------|-------------------|
| **Web** (gunicorn) | `gunicorn wsgi` | `wsgi.py` | ⚠️ 在 `get_wsgi_application()` **之后** |
| **Celery Worker** | `celery -A blueapps.core.celery worker` | `config/__init__.py` | ⚠️ 在导入 `celery_app` **之后** |
| **Celery Beat** | `celery -A blueapps.core.celery beat` | `config/__init__.py` | ⚠️ 在导入 `celery_app` **之后** |
| manage.py 命令 | `python manage.py <command>` | `settings.py` | ✅ 直接加载 |

### 关键发现

不同进程类型有不同的入口文件：
- Web 进程不走 `manage.py`，走 `wsgi.py`
- Celery 进程不走 `manage.py`，走 `config/__init__.py`
- 只在 `settings.py` 中解密，**无法覆盖所有进程类型**

---

## ⚠️ 为什么 settings.py 中的解密代码不生效？

### Web 进程启动流程（当前问题流程）

```
gunicorn wsgi
    ↓
1. 主进程加载 wsgi.py
    ↓
2. os.environ.setdefault("DJANGO_SETTINGS_MODULE", "settings")
    ↓
3. application = get_wsgi_application()  ← 调用
    ↓
4. Django 开始初始化
    ↓
5. 导入 settings.py
    ↓
6. settings.py 中的 KMS 解密代码执行 ⚠️
    ↓
7. 解密完成，环境变量写入 os.environ
    ↓
8. ❌ 但此时 gunicorn 已经 fork 出子进程！
    ↓
9. ❌ 子进程（worker）没有继承到解密后的环境变量
```

**问题关键**：
- gunicorn 在主进程中调用 `get_wsgi_application()` 初始化 Django
- Django 初始化过程中导入 `settings.py` 并执行解密代码
- 但 gunicorn 的 **fork 时机不确定**
- 可能在解密之前就已经 fork 了
- 或者环境变量在主进程中，但没有正确传递给子进程

### Celery 进程启动流程（当前问题流程）

```
celery -A blueapps.core.celery worker
    ↓
1. 加载 blueapps/core/celery.py
    ↓
2. blueapps.core.celery 导入 config/__init__.py
    ↓
3. config/__init__.py 执行: from blueapps.core.celery import celery_app
    ↓
4. Celery app 开始初始化
    ↓
5. Django 初始化（导入 settings.py）
    ↓
6. settings.py 中的 KMS 解密代码执行 ⚠️
    ↓
7. ❌ 但此时 Celery app 已经初始化，环境变量注入太晚
```

**问题关键**：
- Celery app 在 `config/__init__.py` 中导入
- 导入时会初始化 Celery，读取配置（包括环境变量）
- settings.py 的解密代码在 Django 初始化时才执行
- 对于 Celery 来说，这个时机太晚了

---

## ✅ 正确的解决方案

### 原则

**在每种进程类型的入口文件中，尽早执行 KMS 解密**

| 进程类型 | 入口文件 | 解密位置 | 时机 |
|---------|---------|---------|------|
| Web | `wsgi.py` | `get_wsgi_application()` **之前** | gunicorn fork **之前** |
| Celery | `config/__init__.py` | 导入 `celery_app` **之前** | Celery app 初始化**之前** |
| manage.py | `settings.py` | 模块加载时 | 备用保障 |

---

### 方案 1: 修改 wsgi.py（Web 进程）

**文件路径**: `wsgi.py`

**修改前**:
```python
import os
from blueapps.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "settings")

application = get_wsgi_application()  # ❌ settings.py 的解密在这之后
```

**修改后**:
```python
import os
from blueapps.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "settings")

# ========== 在 get_wsgi_application() 之前解密 ==========
if os.environ.get('BKPAAS_KMS_ENABLED', '') == 'true':
    from bkflow.contrib.kms import decrypt_kms_secrets
    decrypt_kms_secrets()
# ======================================================

application = get_wsgi_application()
```

**正确流程**:
```
gunicorn wsgi
    ↓
1. 主进程加载 wsgi.py
    ↓
2. ✅ 执行 KMS 解密（在主进程中）
    ↓
3. os.environ 已包含解密后的变量
    ↓
4. application = get_wsgi_application()
    ↓
5. gunicorn fork 子进程
    ↓
6. ✅ 子进程继承了主进程的环境变量
```

---

### 方案 2: 修改 config/__init__.py（Celery 进程）

**文件路径**: `config/__init__.py`

**修改前**:
```python
import os

# This will make sure the app is always imported when
# Django starts so that shared_task will use this app.
from blueapps.core.celery import celery_app  # ❌ settings.py 的解密在这之后
from django.utils.translation import gettext_lazy as _
```

**修改后**:
```python
import os

# ========== 在导入 celery_app 之前解密 ==========
if os.environ.get('BKPAAS_KMS_ENABLED', '') == 'true':
    from bkflow.contrib.kms import decrypt_kms_secrets
    decrypt_kms_secrets()
# ==============================================

# This will make sure the app is always imported when
# Django starts so that shared_task will use this app.
from blueapps.core.celery import celery_app
from django.utils.translation import gettext_lazy as _
```

**正确流程**:
```
celery -A blueapps.core.celery worker
    ↓
1. 加载 config/__init__.py
    ↓
2. ✅ 执行 KMS 解密
    ↓
3. os.environ 已包含解密后的变量
    ↓
4. 导入 celery_app
    ↓
5. ✅ Celery app 初始化时能访问到环境变量
```

---

### 方案 3: 保留 settings.py（备用）

**文件路径**: `settings.py`

**保持不变**（已存在）:
```python
# 解密 KMS 敏感环境变量（必须在 Django 配置加载之前）
if os.environ.get('BKPAAS_KMS_ENABLED', '') == 'true':
    from bkflow.contrib.kms import decrypt_kms_secrets
    decrypt_kms_secrets()
```

**作用**：
- ✅ 为 `manage.py` 命令提供解密支持
- ✅ 作为多层防护的备用方案
- ✅ 由于 KMS 解密具有幂等性，多次调用安全

---

## 📊 问题对比

### 当前状态（有问题）

| 组件 | 状态 | 说明 |
|------|------|------|
| KMS SDK | ✅ 正常 | 手动测试解密成功 |
| KMS 密钥文件 | ✅ 正常 | 存在且可读 |
| KMS 开关 | ✅ 正常 | BKPAAS_KMS_ENABLED=true |
| **wsgi.py 解密代码** | ❌ **缺失** | grep 找不到 |
| **config/__init__.py 解密代码** | ❌ **缺失** | grep 找不到 |
| settings.py 解密代码 | ✅ 存在 | 但时机太晚 |
| **Web 进程环境变量** | ❌ **为空** | 导致认证失败 |
| **Celery 进程环境变量** | ❌ **为空** | 导致任务失败 |

### 修复后状态（预期）

| 组件 | 状态 | 说明 |
|------|------|------|
| KMS SDK | ✅ 正常 | 手动测试解密成功 |
| KMS 密钥文件 | ✅ 正常 | 存在且可读 |
| KMS 开关 | ✅ 正常 | BKPAAS_KMS_ENABLED=true |
| **wsgi.py 解密代码** | ✅ **已添加** | 在 get_wsgi_application() 之前 |
| **config/__init__.py 解密代码** | ✅ **已添加** | 在导入 celery_app 之前 |
| settings.py 解密代码 | ✅ 保留 | 作为备用 |
| **Web 进程环境变量** | ✅ **正常** | 包含解密后的值 |
| **Celery 进程环境变量** | ✅ **正常** | 包含解密后的值 |

---

## 🔧 实施步骤

### Step 1: 提交代码

```powershell
cd D:\program\project\BAK1\BKFlow

# 添加修改的文件
git add wsgi.py config/__init__.py

# 提交
git commit -m "fix: 在 wsgi.py 和 config/__init__.py 中添加 KMS 解密支持所有进程类型

问题：
- KMS SDK 功能正常，但 Web 和 Celery 进程环境变量为空
- 原因：wsgi.py 和 config/__init__.py 中缺少 KMS 解密调用
- settings.py 中的解密代码执行时机太晚，无法覆盖所有进程

解决：
- 在 wsgi.py 的 get_wsgi_application() 之前调用 decrypt_kms_secrets()
- 在 config/__init__.py 导入 celery_app 之前调用 decrypt_kms_secrets()
- 确保在进程主线程、fork 之前完成环境变量解密

验证：
- 容器中手动测试 KMS 解密成功（2/2 变量）
- 证明 KMS 基础设施完全正常
- 问题在于代码加载时机

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"

# 推送
git push origin feature/kms-integration
```

---

### Step 2: 重新部署

1. 在平台上触发重新部署
2. 等待部署完成

---

### Step 3: 部署后验证

#### 验证脚本

```bash
#!/bin/bash
echo "========================================"
echo "BKFlow KMS 部署验证"
echo "========================================"

# 1. 验证代码已部署
echo ""
echo "[检查 1] 验证 wsgi.py 是否包含解密代码"
if cat /app/wsgi.py | grep -q "decrypt_kms_secrets"; then
    echo "  ✅ wsgi.py 包含 decrypt_kms_secrets"
    cat /app/wsgi.py | grep -A 3 "decrypt_kms_secrets"
else
    echo "  ❌ wsgi.py 不包含 decrypt_kms_secrets"
fi

echo ""
echo "[检查 2] 验证 config/__init__.py 是否包含解密代码"
if cat /app/config/__init__.py | grep -q "decrypt_kms_secrets"; then
    echo "  ✅ config/__init__.py 包含 decrypt_kms_secrets"
    cat /app/config/__init__.py | grep -A 3 "decrypt_kms_secrets"
else
    echo "  ❌ config/__init__.py 不包含 decrypt_kms_secrets"
fi

# 2. 验证环境变量
echo ""
echo "[检查 3] 验证当前环境变量"
count=$(env | grep -E 'APP_INTERNAL_TOKEN|CALLBACK_KEY' | wc -l)
echo "  找到 $count 个敏感变量"
if [ "$count" -ge 2 ]; then
    echo "  ✅ 环境变量正常"
    env | grep -E 'APP_INTERNAL_TOKEN|CALLBACK_KEY'
else
    echo "  ❌ 环境变量缺失"
fi

# 3. 验证主进程环境变量
echo ""
echo "[检查 4] 验证主进程环境变量"
count=$(cat /proc/1/environ | tr '\0' '\n' | grep -E 'APP_INTERNAL_TOKEN|CALLBACK_KEY' | wc -l)
echo "  找到 $count 个敏感变量"
if [ "$count" -ge 2 ]; then
    echo "  ✅ 主进程环境变量正常"
    cat /proc/1/environ | tr '\0' '\n' | grep -E 'APP_INTERNAL_TOKEN|CALLBACK_KEY'
else
    echo "  ❌ 主进程环境变量缺失"
fi

echo ""
echo "========================================"
echo "验证完成"
echo "========================================"
```

#### 预期输出

```
========================================
BKFlow KMS 部署验证
========================================

[检查 1] 验证 wsgi.py 是否包含解密代码
  ✅ wsgi.py 包含 decrypt_kms_secrets
if os.environ.get('BKPAAS_KMS_ENABLED', '') == 'true':
    from bkflow.contrib.kms import decrypt_kms_secrets
    decrypt_kms_secrets()

[检查 2] 验证 config/__init__.py 是否包含解密代码
  ✅ config/__init__.py 包含 decrypt_kms_secrets
if os.environ.get('BKPAAS_KMS_ENABLED', '') == 'true':
    from bkflow.contrib.kms import decrypt_kms_secrets
    decrypt_kms_secrets()

[检查 3] 验证当前环境变量
  找到 2 个敏感变量
  ✅ 环境变量正常
APP_INTERNAL_TOKEN=df1da1fc5b134858b0743838d7db256b
BKFLOW_DEFAULT_CALLBACK_KEY=jbSH1_3PFsM8WRZZpUXJPhlJuvuA44A7Ov0nPhFk5ZY=

[检查 4] 验证主进程环境变量
  找到 2 个敏感变量
  ✅ 主进程环境变量正常
APP_INTERNAL_TOKEN=df1da1fc5b134858b0743838d7db256b
BKFLOW_DEFAULT_CALLBACK_KEY=jbSH1_3PFsM8WRZZpUXJPhlJuvuA44A7Ov0nPhFk5ZY=

========================================
验证完成
========================================
```

---

## 🎓 经验总结

### 1. 多进程应用的 KMS 集成要点

| 关键点 | 说明 |
|-------|------|
| **入口文件识别** | 不同进程类型有不同的入口文件 |
| **时机选择** | 必须在进程初始化的早期阶段解密 |
| **多层防护** | 在所有可能的入口点都添加解密代码 |
| **幂等性** | KMS 解密函数支持多次调用，安全无副作用 |

### 2. 问题诊断方法

**正确的诊断流程**：
1. ✅ 先验证 KMS 基础设施（开关、密钥文件）
2. ✅ 再验证 SDK 功能（手动测试解密）
3. ✅ 最后定位时机问题（检查入口文件）

**本次问题验证了**：
- ✅ KMS 基础设施完全正常
- ✅ KMS SDK 运行正常
- ❌ 问题在于代码加载时机错误

### 3. 关键教训

**错误假设**：
- ❌ "只要有解密代码就行"
- ❌ "settings.py 是配置文件，在那里解密就够了"
- ❌ "所有进程都会加载 settings.py"

**正确理解**：
- ✅ 解密代码的**执行时机**比位置更重要
- ✅ 不同进程类型需要在**各自的入口文件**中解密
- ✅ 必须在进程 **fork 之前**、**app 初始化之前**解密

---

## 📋 部署检查清单

### 部署前

- [x] 本地代码已修改（wsgi.py 和 config/__init__.py）
- [x] 理解问题根本原因（时机问题）
- [x] 手动测试 KMS 功能正常
- [ ] 代码已提交到 Git
- [ ] 代码已推送到远程仓库

### 部署后

- [ ] 新 Pod 已启动
- [ ] wsgi.py 包含解密代码
- [ ] config/__init__.py 包含解密代码
- [ ] 环境变量包含解密后的值
- [ ] 主进程环境变量包含解密后的值
- [ ] Web 服务启动正常
- [ ] Celery Worker 启动正常
- [ ] 模块间 API 调用正常
- [ ] 流程任务执行正常

---

## 🔗 相关文档

- [KMS_SDK功能验证报告.md](./KMS_SDK功能验证报告.md) - KMS 基础设施验证
- [KMS部署问题分析与解决方案.md](./KMS部署问题分析与解决方案.md) - 详细技术分析
- [容器KMS测试脚本.sh](./容器KMS测试脚本.sh) - 验证脚本
- [app_desc.yaml](../../../app_desc.yaml) - 进程配置定义

---

**报告版本**: 1.0  
**问题日期**: 2026-01-XX  
**状态**: ✅ 问题已定位，解决方案已明确，等待部署验证
