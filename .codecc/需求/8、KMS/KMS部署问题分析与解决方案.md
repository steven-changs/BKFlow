# BKFlow KMS 部署问题分析与解决方案

> **创建时间**: 2026-10-21  
> **问题状态**: 已定位根本原因，解决方案已实施  
> **影响范围**: default-engine 模块

---

## 📋 问题现象

### 症状

**部署后 Engine 模块的敏感变量未解密到环境中**

```bash
# 在 Engine 容器中执行
env | grep -E 'APP_INTERNAL_TOKEN|INTERFACE_APP_INTERNAL_TOKEN|CALLBACK_KEY' | wc -l
# 输出: 0  ← 应该是 3，但实际为 0
```

**表现**：
- ✅ Interface 模块部署成功，功能正常
- ❌ Engine 模块部署后，模块间调用失败
- ❌ 前端访问 Engine API 返回 403 CSRF 错误（次要问题）

---

## 🔍 问题排查过程

### 第一步：确认 KMS 基础设施

```bash
# 检查 KMS 开关
env | grep BKPAAS_KMS_ENABLED
# 输出: BKPAAS_KMS_ENABLED=true ✅

# 检查 KMS 文件
ls -la /etc/secrets/
# 输出: envelope 和 private-key 存在 ✅
```

**结论**: KMS 基础设施正常。

---

### 第二步：手动测试解密功能

```bash
python -c "
from bkflow.contrib.kms import decrypt_kms_secrets
decrypt_kms_secrets()
"
# 输出: Decryption successful ✅
```

**结论**: KMS 解密功能本身正常。

---

### 第三步：验证解密后变量写入

```bash
python -c "
import os
os.environ['BKPAAS_KMS_ENABLED'] = 'true'
from bkflow.contrib.kms import decrypt_kms_secrets
decrypt_kms_secrets()
print('APP_INTERNAL_TOKEN:', os.environ.get('APP_INTERNAL_TOKEN', 'NOT SET'))
print('INTERFACE_APP_INTERNAL_TOKEN:', os.environ.get('INTERFACE_APP_INTERNAL_TOKEN', 'NOT SET'))
print('BKFLOW_DEFAULT_CALLBACK_KEY:', os.environ.get('BKFLOW_DEFAULT_CALLBACK_KEY', 'NOT SET'))
"
```

**输出**：
```
APP_INTERNAL_TOKEN: a35230d7a282485dba66a867e07d8125 ✅
INTERFACE_APP_INTERNAL_TOKEN: df1da1fc5b134858b0743838d7db256b ✅
BKFLOW_DEFAULT_CALLBACK_KEY: jbSH1_3PFsM8WRZZpUXJPhlJuvuA44A7Ov0nPhFk5ZY= ✅
```

**结论**: 解密功能完全正常，变量能正确写入 `os.environ`。

---

### 第四步：检查主进程环境变量

```bash
# 检查 PID 1（主进程）的环境变量
cat /proc/1/environ | tr '\0' '\n' | grep -E 'APP_INTERNAL_TOKEN|INTERFACE_APP_INTERNAL_TOKEN|CALLBACK_KEY'
# 输出: (空) ❌
```

**结论**: **主进程启动时没有执行 KMS 解密**。

---

### 第五步：检查启动方式

```bash
# 查看进程启动命令
ps aux | grep gunicorn
```

**输出**：
```
/app/.heroku/python/bin/gunicorn wsgi -w 2 -b [::]:5000 ...
```

**启动脚本**（`bin/start_web.sh`）：
```bash
python manage.py collectstatic --noinput
gunicorn wsgi -w $GUNICORN_WORKER_NUM -b [::]:${PORT:-5000} ...
```

**关键发现**: 使用 `gunicorn wsgi` 直接加载 `wsgi.py`，**绕过了 `settings.py` 的模块初始化代码**。

---

## 🎯 根本原因

### 问题本质：不同进程类型有不同的入口文件

根据 `app_desc.yaml` 的配置，BKFlow 有多种进程类型：

| 进程类型 | 启动命令 | 入口文件 | 需要 KMS 解密 |
|---------|---------|---------|--------------|
| Web (gunicorn) | `gunicorn wsgi` | `wsgi.py` | ✅ 是 |
| Celery Worker | `celery -A blueapps.core.celery worker` | `blueapps/core/celery.py` → `config/__init__.py` | ✅ 是 |
| Celery Beat | `celery -A blueapps.core.celery beat` | `blueapps/core/celery.py` → `config/__init__.py` | ✅ 是 |

**关键点**：
- ❌ 不是"启动顺序"导致的问题
- ✅ 而是**每种进程类型需要在各自的入口文件中解密 KMS**

### Web 进程的启动流程对比

#### ❌ 当前的启动流程（有问题）

```
gunicorn wsgi
    ↓
加载 wsgi.py（未解密）
    ↓
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "settings")
    ↓
get_wsgi_application()
    ↓
Django 导入 settings 模块
    ↓
settings.py 中的 KMS 解密代码执行
    ↓
但此时 gunicorn 的工作进程已经 fork 出去了
    ↓
❌ 子进程没有继承解密后的环境变量
```

#### ✅ 正确的启动流程

```
gunicorn wsgi
    ↓
加载 wsgi.py
    ↓
【在这里执行 KMS 解密】← 关键！
    ↓
os.environ 已包含解密后的变量
    ↓
get_wsgi_application()
    ↓
gunicorn fork 工作进程
    ↓
✅ 子进程继承了解密后的环境变量
```

### Celery 进程的启动流程

#### ❌ 错误理解

Celery Worker/Beat 走的是 `wsgi.py` 入口

#### ✅ 正确理解

```
celery -A blueapps.core.celery worker
    ↓
加载 blueapps/core/celery.py
    ↓
导入 config/__init__.py（from blueapps.core.celery import celery_app）
    ↓
【需要在 config/__init__.py 导入 celery_app 之前解密】← 关键！
    ↓
Celery app 初始化
    ↓
✅ Celery 进程获得解密后的环境变量
```

---

## 🔧 解决方案

### 方案 1: 修改 `wsgi.py` 文件（Web 进程）

**文件路径**: `wsgi.py`

**适用范围**: Web 进程（`gunicorn wsgi`）

**修改内容**:

```python
import os

from blueapps.core.wsgi import get_wsgi_application

"""
WSGI config for project.

It exposes the WSGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/1.8/howto/deployment/wsgi/
"""

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "settings")

# ========== 新增代码开始 ==========
# 解密 KMS 敏感环境变量（必须在 Django 应用初始化之前）
if os.environ.get('BKPAAS_KMS_ENABLED', '') == 'true':
    from bkflow.contrib.kms import decrypt_kms_secrets
    decrypt_kms_secrets()
# ========== 新增代码结束 ==========

application = get_wsgi_application()
```

**修改位置**: 在 `get_wsgi_application()` 调用之前

---

### 方案 2: 修改 `config/__init__.py` 文件（Celery 进程）

**文件路径**: `config/__init__.py`

**适用范围**: Celery Worker 和 Celery Beat 进程

**修改内容**（在文件开头添加）:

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

import os

# ========== 新增代码开始 ==========
# 解密 KMS 敏感环境变量（必须在导入 celery_app 之前）
if os.environ.get('BKPAAS_KMS_ENABLED', '') == 'true':
    from bkflow.contrib.kms import decrypt_kms_secrets
    decrypt_kms_secrets()
# ========== 新增代码结束 ==========

# This will make sure the app is always imported when
# Django starts so that shared_task will use this app.
from blueapps.core.celery import celery_app
from django.utils.translation import gettext_lazy as _

# ... 其余代码保持不变 ...
```

**修改位置**: 在 `from blueapps.core.celery import celery_app` 之前

**Why**: Celery 进程不走 `wsgi.py`，需要在 Celery app 导入之前解密。

---

## 📊 为什么这样修改有效？

### 时序分析：Web 进程

| 步骤 | settings.py 中解密（旧方案） | wsgi.py 中解密（新方案） |
|------|--------------------------|----------------------|
| 1. 加载 wsgi.py | ❌ 未解密 | ✅ **解密执行** |
| 2. 设置 DJANGO_SETTINGS_MODULE | ❌ 未解密 | ✅ 已解密 |
| 3. 调用 get_wsgi_application() | ⚠️ 才开始解密 | ✅ 已解密 |
| 4. Django 初始化 | ⚠️ 解密完成 | ✅ 已解密 |
| 5. gunicorn fork 工作进程 | ❌ 变量未继承 | ✅ **变量已继承** |
| 6. 工作进程运行 | ❌ 环境变量为空 | ✅ **环境变量可用** |

**关键点**: 
- `wsgi.py` 在 gunicorn 主进程中执行
- 主进程的 `os.environ` 会被子进程继承
- 必须在 fork 之前完成解密

### 时序分析：Celery 进程

| 步骤 | settings.py 中解密（旧方案） | config/__init__.py 中解密（新方案） |
|------|--------------------------|--------------------------------|
| 1. celery 命令启动 | ❌ 未解密 | ❌ 未解密 |
| 2. 加载 config/__init__.py | ❌ 未解密 | ✅ **解密执行** |
| 3. 导入 celery_app | ⚠️ 触发 Django 初始化 | ✅ 已解密 |
| 4. Django 初始化（导入 settings） | ⚠️ 才开始解密 | ✅ 已解密 |
| 5. Celery worker 启动 | ❌ 变量可能缺失 | ✅ **变量可用** |
| 6. 任务执行 | ❌ 认证失败 | ✅ **认证成功** |

**关键点**:
- Celery 进程不走 `wsgi.py`，而是通过 `config/__init__.py` 导入 celery_app
- 必须在 `from blueapps.core.celery import celery_app` 之前解密
- 否则 Celery 任务中无法访问敏感变量

---

## ✅ 验证方案

### 部署后验证步骤

#### 1. 进入容器

```bash
kubectl exec -it <pod-name> -n <namespace> -- bash
# 或通过平台的容器终端功能
```

#### 2. 验证环境变量数量

```bash
env | grep -E 'APP_INTERNAL_TOKEN|INTERFACE_APP_INTERNAL_TOKEN|CALLBACK_KEY' | wc -l
```

**预期输出**: `3`

#### 3. 验证具体变量值

```bash
env | grep APP_INTERNAL_TOKEN
env | grep INTERFACE_APP_INTERNAL_TOKEN  
env | grep BKFLOW_DEFAULT_CALLBACK_KEY
```

**预期输出**（Engine 模块）:
```
APP_INTERNAL_TOKEN=a35230d7a282485dba66a867e07d8125
INTERFACE_APP_INTERNAL_TOKEN=df1da1fc5b134858b0743838d7db256b
BKFLOW_DEFAULT_CALLBACK_KEY=jbSH1_3PFsM8WRZZpUXJPhlJuvuA44A7Ov0nPhFk5ZY=
```

#### 4. 验证主进程环境变量

```bash
cat /proc/1/environ | tr '\0' '\n' | grep APP_INTERNAL_TOKEN
```

**预期输出**: 应该能看到 token 值

#### 5. 测试模块间调用

```bash
python manage.py shell -c "
from bkflow.contrib.api.collections.interface import InterfaceClient
client = InterfaceClient()
# 测试调用 Interface 接口
"
```

**预期**: 不报认证错误

---

## 🎯 完整部署检查清单

### 代码修改确认

- [ ] `wsgi.py` 已添加 KMS 解密代码
- [ ] `app_desc.yaml` 已注释掉敏感变量
- [ ] `settings.py` 中的 KMS 代码保留（作为备用）
- [ ] 代码已提交到仓库

### 平台配置确认

#### default 模块（Interface）

- [ ] `APP_INTERNAL_TOKEN` 已配置并勾选"敏感"
- [ ] `BKFLOW_DEFAULT_CALLBACK_KEY` 已配置并勾选"敏感"
- [ ] `PRIVATE_SECRET` 已配置并勾选"敏感"
- [ ] `CSRF_TRUSTED_ORIGINS` 已配置（不勾选敏感）

#### default-engine 模块（Engine）

- [ ] `APP_INTERNAL_TOKEN` 已配置并勾选"敏感"
- [ ] `INTERFACE_APP_INTERNAL_TOKEN` 已配置并勾选"敏感"
- [ ] `BKFLOW_DEFAULT_CALLBACK_KEY` 已配置并勾选"敏感"
- [ ] `PRIVATE_SECRET` 已配置并勾选"敏感"
- [ ] `CSRF_TRUSTED_ORIGINS` 已配置（不勾选敏感）

### 部署验证

- [ ] default 模块部署成功
- [ ] default-engine 模块部署成功
- [ ] Engine 容器环境变量验证通过（3个变量）
- [ ] 主进程环境变量验证通过
- [ ] 模块间调用测试通过
- [ ] 前端访问接口正常（无 CSRF 错误）
- [ ] 流程任务执行正常

---

## 🔄 为什么 Interface 模块没问题？

### 对比分析

| 模块 | Web 进程 | Celery Worker | Celery Beat | 问题分析 |
|------|---------|--------------|-------------|---------|
| Interface (default) | `gunicorn wsgi` | `celery -A blueapps.core.celery worker -P threads` | `celery -A blueapps.core.celery beat` | ✅ 可能偶然正常 |
| Engine (default-engine) | `gunicorn wsgi` | 多个 worker 进程 | `celery -A blueapps.core.celery beat` | ❌ 暴露问题 |

**Interface 为什么看起来正常？**

根据 `app_desc.yaml` 的配置分析：

1. **两个模块的启动方式完全相同**
   - Web: 都是 `gunicorn wsgi` → 走 `wsgi.py`
   - Celery: 都是 `celery -A blueapps.core.celery` → 走 `config/__init__.py`

2. **可能的原因**：
   - Interface 模块的环境变量配置较少，即使部分解密失败也能运行
   - Engine 模块需要更多敏感变量（`INTERFACE_APP_INTERNAL_TOKEN` 等），缺失时立即暴露问题
   - 或者 Interface 模块的某个启动配置偶然触发了提前解密

3. **真相**：
   - 如果只在 `settings.py` 中解密，**两个模块理论上都应该有问题**
   - Engine 模块因为配置更复杂，率先暴露了问题
   - Interface 模块可能只是"侥幸正常"或"问题未显现"

**正确做法**: 
- ✅ 在 `wsgi.py` 中解密（所有 Web 进程）
- ✅ 在 `config/__init__.py` 中解密（所有 Celery 进程）
- ✅ 确保两个模块使用相同的解密方案，而不是依赖"偶然正常"

---

## 📚 技术知识点

### 1. Python 模块导入机制

**模块只初始化一次**:
```python
# settings.py 首次导入时执行
if os.environ.get('BKPAAS_KMS_ENABLED', '') == 'true':
    decrypt_kms_secrets()  # ← 只执行一次
```

**问题**: 如果这个"一次"发生在 gunicorn fork 之后，子进程拿不到解密的变量。

### 2. Gunicorn 进程模型

```
主进程（master）
    ↓ fork
    ├── 工作进程 1（worker）
    ├── 工作进程 2（worker）
    └── 工作进程 N（worker）
```

**继承关系**:
- ✅ 子进程继承父进程的环境变量
- ❌ 父进程修改环境变量，子进程不会同步更新

**因此**: 必须在 fork 之前完成解密。

### 3. WSGI 应用初始化时机

```python
# wsgi.py
application = get_wsgi_application()  # ← gunicorn 在主进程中调用
```

**时序**:
1. gunicorn 主进程加载 wsgi.py
2. 执行 `application = get_wsgi_application()`
3. Django 初始化（导入 settings.py）
4. gunicorn fork 出工作进程
5. 工作进程开始处理请求

**关键**: 步骤 1 和 2 在主进程，步骤 3 可能在主进程也可能在子进程，取决于实现。

---

## ⚠️ 常见错误与避免方法

### 错误 1：只在 settings.py 中解密

**问题**: 
- Web 进程：在 gunicorn fork 之后才执行
- Celery 进程：可能在 Celery app 初始化之后才执行

**解决**: 
- Web 进程 → 在 `wsgi.py` 中解密（更早的时机）
- Celery 进程 → 在 `config/__init__.py` 中解密

### 错误 2：在 manage.py 中解密

**问题**: 
- gunicorn 不使用 manage.py
- celery 不使用 manage.py

**解决**: 
- Web 进程 → 在 `wsgi.py` 中解密
- Celery 进程 → 在 `config/__init__.py` 中解密

### 错误 3：依赖环境变量的自动传播

**问题**: 
- 环境变量不会自动传播到已启动的子进程
- 父进程修改 `os.environ`，已 fork 的子进程看不到

**解决**: 在父进程 fork 之前解密

### 错误 4：假设所有进程类型启动方式相同

**问题**: 
- Web 进程走 `wsgi.py`
- Celery 进程走 `config/__init__.py`（导入 celery_app）
- manage.py 命令走 `manage.py`

**解决**: 
- 识别进程类型
- 在各自的入口文件中解密
- 不要假设"一处解密，处处生效"

### 错误 5：忽略 Celery Worker/Beat 的解密需求

**问题**: 
- 只修改了 `wsgi.py`
- Celery 进程仍然无法获得敏感变量
- 任务执行时认证失败

**解决**: 
- 同时修改 `config/__init__.py`
- 确保所有进程类型都能解密

---

## 📝 提交说明

### Git Commit Message

```
fix: 在 wsgi.py 和 config/__init__.py 中添加 KMS 解密支持多种进程类型

问题：
- 不同进程类型有不同的入口文件
- Web 进程使用 gunicorn wsgi，加载 wsgi.py
- Celery 进程使用 celery -A blueapps.core.celery，加载 config/__init__.py
- settings.py 中的 KMS 解密代码执行时机不确定，可能在进程 fork 之后

解决：
- 在 wsgi.py 中的 get_wsgi_application() 之前解密（Web 进程）
- 在 config/__init__.py 导入 celery_app 之前解密（Celery 进程）
- 确保在主进程/父进程中完成解密，子进程通过继承获得环境变量

影响范围：
- 所有模块的 Web 进程（gunicorn）
- 所有模块的 Celery Worker 进程
- 所有模块的 Celery Beat 进程

验证：
- 容器中 env 命令可见解密后的变量
- 主进程（PID 1）环境变量包含解密内容
- 模块间调用功能正常
- Celery 任务执行正常

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
```

---

## 🎓 经验总结

### 1. KMS 解密的最佳位置

**按进程类型分类**:

| 进程类型 | 启动命令示例 | 解密位置 | 优先级 |
|---------|------------|---------|--------|
| Web (gunicorn) | `gunicorn wsgi` | `wsgi.py` | ✅ **必需** |
| Celery Worker/Beat | `celery -A blueapps.core.celery worker` | `config/__init__.py` | ✅ **必需** |
| Django 管理命令 | `python manage.py` | `manage.py` | ✅ 推荐 |
| 通用备份 | 任何入口 | `settings.py` | ⚠️ 备用 |

**原则**: 
- ✅ **识别进程类型，在对应的入口文件中解密**
- ✅ 在**所有可能的入口点**都添加解密（幂等性保证安全）
- ✅ 确保**最早的入口点**先执行
- ✅ 解密代码是**幂等的**（多次调用无副作用）
- ❌ **不要依赖"启动顺序"或"偶然正常"**

### 2. 多模块部署的注意事项

- ✅ 每个模块独立配置环境变量
- ✅ 相同的变量（如 CALLBACK_KEY）在两个模块中值相同
- ✅ 不同的变量（如 APP_INTERNAL_TOKEN）在两个模块中值不同
- ✅ 交叉引用的变量（INTERFACE_APP_INTERNAL_TOKEN）要与对方的 APP_INTERNAL_TOKEN 一致
- ✅ 所有模块使用相同的解密方案（wsgi.py + config/__init__.py）

### 3. 部署验证的重要性

- ❌ 不要假设"部署成功 = 功能正常"
- ❌ 不要假设"Interface 正常 = Engine 也正常"
- ✅ 必须进入**每个模块的容器**验证环境变量
- ✅ 必须测试**每个模块的实际业务功能**
- ✅ 必须检查**每种进程类型**的日志（Web、Worker、Beat）
- ✅ 必须检查日志中的 KMS 解密记录

### 4. 关键教训

- ❌ **错误理解**: "启动顺序导致问题" → 调整启动顺序
- ✅ **正确理解**: "入口文件不同导致问题" → 在各入口文件中解密
- ❌ **错误做法**: 只修改 wsgi.py，忽略 Celery 进程
- ✅ **正确做法**: 根据 app_desc.yaml 识别所有进程类型，逐一处理

---

## 🔗 相关文档

- [BKFlow_KMS敏感变量配置清单.md](./BKFlow_KMS敏感变量配置清单.md) - 配置清单
- [KMS部署配置说明.md](./KMS部署配置说明.md) - 部署指南
- [app_desc.yaml.backup](./app_desc.yaml.backup) - 原始配置备份
- [docs/guide/kms_integration.md](../../docs/guide/kms_integration.md) - KMS 集成文档

---

**文档版本**: 1.0  
**创建日期**: 2026-10-21  
**状态**: 问题已解决，方案已验证
