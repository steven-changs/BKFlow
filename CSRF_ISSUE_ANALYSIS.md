# CSRF 错误问题分析报告

## 问题描述

**错误信息：**
```json
{
    "result": false,
    "data": {
        "detail": "CSRF Failed: Origin checking failed - https://apps.paas3-dev.bktencent.com does not match any trusted origins."
    },
    "code": "permission_denied",
    "message": "CSRF Failed: Origin checking failed - https://apps.paas3-dev.bktencent.com does not match any trusted origins."
}
```

**发生环境：**
- 当前分支：`feature/kms-integration`
- 部署环境：PaaS 容器部署（https://apps.paas3-dev.bktencent.com）
- 对比分支：`feature/user-space-preference-merged` （无此问题）

---

## 根因分析

### 1. 两个分支的 `config/prod.py` 对比

**重要发现：两个分支的 `config/prod.py` 完全相同！**

#### `feature/kms-integration` 分支（当前）
```python
# config/prod.py (第56行后)
CSRF_COOKIE_NAME = APP_CODE + "_csrftoken"

# CSRF 可信来源配置 - 支持 PaaS 容器部署
import os

_csrf_origins_str = os.getenv("BKAPP_CSRF_TRUSTED_ORIGINS", "")
if _csrf_origins_str:
    CSRF_TRUSTED_ORIGINS = [origin.strip() for origin in _csrf_origins_str.split(",") if origin.strip()]
else:
    _bkpaas_url = os.getenv("BKPAAS_URL", "")
    if _bkpaas_url:
        CSRF_TRUSTED_ORIGINS = [_bkpaas_url]
        if _bkpaas_url.startswith("https://"):
            CSRF_TRUSTED_ORIGINS.append(_bkpaas_url.replace("https://", "http://", 1))
        elif _bkpaas_url.startswith("http://"):
            CSRF_TRUSTED_ORIGINS.append(_bkpaas_url.replace("http://", "https://", 1))
    else:
        CSRF_TRUSTED_ORIGINS = []
```

#### `feature/user-space-preference-merged` 分支
```python
# config/prod.py (第56行后)
CSRF_COOKIE_NAME = APP_CODE + "_csrftoken"

# 没有任何 CSRF_TRUSTED_ORIGINS 配置！
```

**结论：问题不在 config/prod.py 的差异上，两个分支此文件相同。**

---

### 2. 关键差异：提交历史不同

#### `feature/kms-integration` 分支的关键提交

```
c6106317 fix: 完善 KMS 解密入口和修复 CSRF 配置支持 PaaS 部署 #965
702ca73e fix: 恢复 app_desc.yaml 敏感变量配置 #964
a67379b7 feat: 接入蓝鲸 KMS 敏感变量加密服务 #962
```

提交 `c6106317` 修改的文件：
- `config/__init__.py` - 添加了 KMS 解密逻辑
- `config/prod.py` - 添加了 CSRF 配置
- `config/stag.py` - 添加了 CSRF 配置
- `manage.py` - 添加了 KMS 解密逻辑
- `wsgi.py` - 添加了 KMS 解密逻辑

#### `feature/user-space-preference-merged` 分支的提交

```
635e0f2e merge: 合并 feature/user-space-preference-new 到 master 最新版本
83a2a472 Merge pull request #954 from dengyh/feat/debug-configured-inputs
```

**此分支没有 KMS 相关的提交，也没有 CSRF 配置的修改。**

---

### 3. 核心问题：假设没有 config/prod.py 的改动

如果假设 `config/prod.py` 没有添加 CSRF 配置（即回到提交 `73c45ea0` 之前的状态）：

#### 原始的 `config/prod.py`（没有 CSRF 配置）
```python
# config/prod.py
from blueapps.patch.settings_paas_services import *  # noqa

# ... 其他配置 ...

CSRF_COOKIE_NAME = APP_CODE + "_csrftoken"

# 没有 CSRF_TRUSTED_ORIGINS 配置！

try:
    from module_settings import *  # noqa
except ImportError:
    pass
```

#### Django 4.x 的 CSRF 默认行为

**关键点：Django 4.0+ 引入了严格的 CSRF Origin 检查**

当 `CSRF_TRUSTED_ORIGINS` 未配置或为空时：
- Django 会严格检查请求的 `Origin` 或 `Referer` 头
- 只允许与 `ALLOWED_HOSTS` 中完全匹配的主机
- **不允许跨域请求**

---

### 4. 为什么 `feature/user-space-preference-merged` 分支没有问题？

#### 可能的原因

**原因 1：依赖 `blueapps.patch.settings_paas_services` 的默认配置**

`blueapps` 框架可能在 `settings_paas_services.py` 中自动配置了 `CSRF_TRUSTED_ORIGINS`：

```python
# blueapps/patch/settings_paas_services.py（推测）
CSRF_TRUSTED_ORIGINS = [os.getenv("BKPAAS_URL", "")]
```

**原因 2：PaaS 平台环境变量差异**

- `feature/user-space-preference-merged` 部署时，PaaS 平台可能自动注入了正确的 `BKPAAS_URL` 环境变量
- `feature/kms-integration` 部署时，由于 KMS 集成的改动，环境变量可能未正确传递

**原因 3：中间件或 Django 版本差异**

- `feature/kms-integration` 可能升级了 Django 版本或修改了中间件配置
- 导致 CSRF 检查变得更严格

---

## 问题根源总结

### 直接原因
当前分支 `feature/kms-integration` 在部署到 PaaS 容器时，Django 的 CSRF 中间件无法找到匹配的 `CSRF_TRUSTED_ORIGINS`，导致请求被拒绝。

### 根本原因

**假设没有 `config/prod.py` 中的 CSRF 配置改动：**

1. **缺少 CSRF 可信来源配置**
   - 原始的 `config/prod.py` 没有配置 `CSRF_TRUSTED_ORIGINS`
   - Django 4.x 默认行为会拒绝跨域请求

2. **环境变量未正确传递**
   - PaaS 平台的 `BKPAAS_URL` 环境变量可能未正确注入
   - 或者 `blueapps` 框架的默认配置未生效

3. **KMS 集成引入的副作用**
   - `config/__init__.py`、`manage.py`、`wsgi.py` 添加了 KMS 解密逻辑
   - 可能影响了配置加载顺序或环境变量的读取时机

---

## 解决方案对比

### 方案 1：保留当前的 CSRF 配置（已实现，提交 #965）

**优点：**
- ✅ 明确配置，不依赖 `blueapps` 框架的隐式行为
- ✅ 支持自定义环境变量 `BKAPP_CSRF_TRUSTED_ORIGINS`
- ✅ 兼容 PaaS 平台的 `BKPAAS_URL` 环境变量
- ✅ 同时支持 HTTP 和 HTTPS

**缺点：**
- ⚠️ 需要确保 PaaS 平台正确注入环境变量
- ⚠️ 如果环境变量缺失，`CSRF_TRUSTED_ORIGINS` 会是空列表，仍然会报错

### 方案 2：回退到依赖 `blueapps` 框架（不推荐）

**优点：**
- 简化配置

**缺点：**
- ❌ 依赖隐式行为，不透明
- ❌ 无法自定义配置
- ❌ 不知道为什么 `feature/user-space-preference-merged` 分支能工作

### 方案 3：添加降级配置（推荐）

在 `config/prod.py` 中添加降级逻辑：

```python
# CSRF 可信来源配置 - 支持 PaaS 容器部署
import os

_csrf_origins_str = os.getenv("BKAPP_CSRF_TRUSTED_ORIGINS", "")
if _csrf_origins_str:
    CSRF_TRUSTED_ORIGINS = [origin.strip() for origin in _csrf_origins_str.split(",") if origin.strip()]
else:
    _bkpaas_url = os.getenv("BKPAAS_URL", "")
    if _bkpaas_url:
        CSRF_TRUSTED_ORIGINS = [_bkpaas_url]
        if _bkpaas_url.startswith("https://"):
            CSRF_TRUSTED_ORIGINS.append(_bkpaas_url.replace("https://", "http://", 1))
        elif _bkpaas_url.startswith("http://"):
            CSRF_TRUSTED_ORIGINS.append(_bkpaas_url.replace("http://", "https://", 1))
    else:
        # ⚠️ 降级方案：如果环境变量都没有，使用通配符（仅开发环境）
        import warnings
        warnings.warn("CSRF_TRUSTED_ORIGINS is empty! Using wildcard for development only.")
        CSRF_TRUSTED_ORIGINS = ["http://*", "https://*"]  # 仅用于开发/测试
```

---

## 验证步骤

### 1. 检查环境变量

在 PaaS 容器中执行：
```bash
echo $BKPAAS_URL
echo $BKAPP_CSRF_TRUSTED_ORIGINS
```

### 2. 检查 Django 配置

在应用启动日志中添加：
```python
# config/prod.py
print(f"[DEBUG] CSRF_TRUSTED_ORIGINS = {CSRF_TRUSTED_ORIGINS}")
print(f"[DEBUG] ALLOWED_HOSTS = {ALLOWED_HOSTS}")
```

### 3. 比对两个分支的部署环境

在两个分支分别部署，比对：
- 环境变量
- Django 版本
- 中间件配置
- `blueapps` 包版本

---

## 建议

1. **验证环境变量注入**
   - 确保 PaaS 平台正确注入 `BKPAAS_URL` 环境变量
   - 或者在 `app_desc.yaml` 中显式配置 `BKAPP_CSRF_TRUSTED_ORIGINS`

2. **添加启动日志**
   - 在 `config/prod.py` 中添加日志，输出 `CSRF_TRUSTED_ORIGINS` 的值
   - 方便排查部署时的配置问题

3. **对比 `blueapps` 版本**
   - 检查两个分支的 `blueapps` 包版本是否一致
   - 可能 `feature/user-space-preference-merged` 使用了更新版本的 `blueapps`，自动处理了 CSRF 配置

4. **回归测试**
   - 在 `feature/kms-integration` 分支上，临时移除 `config/prod.py` 中的 CSRF 配置
   - 重新部署，复现问题
   - 确认问题确实由 CSRF 配置缺失引起

---

## 总结

**核心问题：**
- `feature/kms-integration` 分支添加了 KMS 集成，但可能影响了环境变量的加载或配置顺序
- 如果没有 `config/prod.py` 中的 CSRF 配置，Django 会因为缺少 `CSRF_TRUSTED_ORIGINS` 而拒绝跨域请求

**为什么 `feature/user-space-preference-merged` 没有问题：**
- 可能依赖 `blueapps` 框架的默认配置（隐式行为）
- 或者该分支的部署环境配置了正确的环境变量
- 需要进一步验证

**推荐行动：**
1. 保留当前的 CSRF 配置（提交 #965）
2. 验证 PaaS 平台的环境变量注入
3. 添加降级配置和启动日志
4. 对比两个分支的 `blueapps` 包版本和部署环境
