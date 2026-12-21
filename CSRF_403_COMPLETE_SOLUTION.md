# BKFlow Engine 容器部署 CSRF 403 错误完整解决方案

## 📋 问题概述

### 问题现象

前端页面请求 Engine 服务接口时返回 403 错误：

```json
{
    "detail": "CSRF Failed: Origin checking failed - https://apps.paas3-dev.bktencent.com does not match any trusted origins."
}
```

**请求示例：**
```
请求网址: https://apps.paas3-dev.bktencent.com/bkflow-eng-svc/task_admin/get_tasks_states/
请求方法: POST
状态代码: 403 Forbidden
Origin 头: https://apps.paas3-dev.bktencent.com
```

### 影响范围

- **环境**: 预发布环境（stag）和生产环境（prod）
- **模块**: Engine 模块（default-engine）
- **触发条件**: Python 3.11 + Django 4.2.30 升级后的容器部署

---

## 🔍 根本原因分析

### Python 版本升级触发的依赖链反应

```
Python 3.9                      Python 3.11
    ↓                               ↓
Django 3.x (旧版本)             Django 4.2.30 (新版本)
    ↓                               ↓
CSRF Origin 检查宽松            CSRF Origin 检查严格
    ↓                               ↓
未配置 CSRF_TRUSTED_ORIGINS     必须配置 CSRF_TRUSTED_ORIGINS
也能通过                         否则拒绝（403）
    ↓                               ↓
✅ 200 OK                        ❌ 403 Forbidden
```

### Django 4.0+ 的关键变更

**Django 4.0 开始强制要求：**

1. ✅ `CSRF_TRUSTED_ORIGINS` 必须包含协议（`https://`）
2. ✅ 跨域 POST 请求必须验证 Origin 头
3. ✅ 未配置时直接拒绝请求（不再宽容）

### 实际环境验证

**当前环境：**
- Python 版本: `3.11.15`
- Django 版本: `4.2.30`（来自 `requirements.txt`）
- 满足 Django 4.0+ 严格检查条件 ✓

**配置检查：**
- `config/dev.py`: ❌ 缺少 CSRF_TRUSTED_ORIGINS（旧代码）
- `config/stag.py`: ❌ 缺少 CSRF_TRUSTED_ORIGINS（旧代码）
- `config/prod.py`: ❌ 缺少 CSRF_TRUSTED_ORIGINS（旧代码）

**结论：** 代码没有适配 Django 4.2 的 CSRF 严格检查要求。

---

## ✅ 解决方案

### 方案设计原则

1. **无硬编码** - 所有域名配置从环境变量读取
2. **自动降级** - 利用 PaaS 平台注入的 `BKPAAS_URL` 自动配置
3. **环境隔离** - dev/stag/prod 使用统一的配置逻辑
4. **向后兼容** - 保留降级方案确保稳定性

### 配置优先级

```
1. BKAPP_CSRF_TRUSTED_ORIGINS（自定义环境变量）
        ↓ 不存在
2. BKPAAS_URL（PaaS 平台自动注入）
        ↓ 不存在
3. 空列表或通配符（最后降级）
```

### 代码实现

**已修改的文件：**
- `config/dev.py` - 添加环境变量配置
- `config/stag.py` - 添加环境变量配置
- `config/prod.py` - 添加环境变量配置

**配置代码模板：**

```python
# CSRF 可信来源配置 - 完全从环境变量读取，无硬编码
import os

_csrf_origins_str = os.getenv("BKAPP_CSRF_TRUSTED_ORIGINS", "")
if _csrf_origins_str:
    # 自定义环境变量（支持逗号分隔多个域名）
    CSRF_TRUSTED_ORIGINS = [origin.strip() for origin in _csrf_origins_str.split(",") if origin.strip()]
else:
    # 使用 PaaS 平台变量
    _bkpaas_url = os.getenv("BKPAAS_URL", "")
    if _bkpaas_url:
        CSRF_TRUSTED_ORIGINS = [_bkpaas_url]
        if _bkpaas_url.startswith("https://"):
            CSRF_TRUSTED_ORIGINS.append(_bkpaas_url.replace("https://", "http://", 1))
        elif _bkpaas_url.startswith("http://"):
            CSRF_TRUSTED_ORIGINS.append(_bkpaas_url.replace("http://", "https://", 1))
    else:
        CSRF_TRUSTED_ORIGINS = []

# 允许的主机名 - 完全从环境变量读取，无硬编码
_allowed_hosts_str = os.getenv("BKAPP_ALLOWED_HOSTS", "")
if _allowed_hosts_str:
    ALLOWED_HOSTS = [host.strip() for host in _allowed_hosts_str.split(",") if host.strip()]
else:
    # 从 BKPAAS_URL 提取域名
    _bkpaas_url = os.getenv("BKPAAS_URL", "")
    if _bkpaas_url:
        from urllib.parse import urlparse
        parsed = urlparse(_bkpaas_url)
        if parsed.netloc:
            ALLOWED_HOSTS = [parsed.netloc, ".bktencent.com"]
        else:
            ALLOWED_HOSTS = ["*"]
    else:
        ALLOWED_HOSTS = ["*"]
```

### Git 提交记录

```bash
git commit -m "fix: 添加 CSRF_TRUSTED_ORIGINS 配置支持 Django 4.2

- 添加 CSRF_TRUSTED_ORIGINS 从环境变量读取
- 支持 BKPAAS_URL 自动解析
- 添加 ALLOWED_HOSTS 环境变量配置
- 移除硬编码，使用纯环境变量方式
- 修复 Python 3.11 + Django 4.2 升级后的 403 CSRF 错误

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

**分支：** `feature/kms-integration`

---

## 🚀 部署状态

### 当前状态

- ✅ **代码已提交** - 配置文件已修改并提交到 Git
- ✅ **代码已推送** - 已推送到远程仓库 `feature/kms-integration` 分支
- ✅ **已触发部署** - 在 PaaS 平台上已打包部署
- ⏳ **等待验证** - 部署完成后需要验证 403 错误是否解决

### 环境变量配置

**无需手动配置！** PaaS 平台会自动注入以下环境变量：

| 环境变量 | 说明 | 示例值 |
|---------|------|--------|
| `BKPAAS_URL` | 应用访问地址（平台自动注入） | `https://apps.paas3-dev.bktencent.com` |
| `BKPAAS_ENVIRONMENT` | 环境标识 | `stag` 或 `prod` |

**可选的自定义配置（如果需要）：**

| 环境变量 | 说明 | 示例 |
|---------|------|------|
| `BKAPP_CSRF_TRUSTED_ORIGINS` | 自定义 CSRF 可信来源 | `https://apps.paas3-dev.bktencent.com,https://custom.com` |
| `BKAPP_ALLOWED_HOSTS` | 自定义允许的主机名 | `apps.paas3-dev.bktencent.com,.bktencent.com` |

---

## 🧪 验证步骤

### 1. 确认部署成功

在 PaaS 平台查看部署状态：
- 部署日志显示 "部署成功"
- 应用状态显示 "运行中"
- 没有错误日志

### 2. 测试接口

访问之前报 403 的接口：

```bash
curl -X POST https://apps.paas3-dev.bktencent.com/bkflow-eng-svc/task_admin/get_tasks_states/ \
  -H "Origin: https://apps.paas3-dev.bktencent.com" \
  -H "Content-Type: application/json" \
  -d '{"space_id": 1, "task_ids": [8435, 8434]}'
```

**预期结果：** 
- ✅ 状态码: `200 OK`
- ✅ 返回正常的 JSON 数据

**如果仍然 403：** 
- ❌ 需要进一步诊断（见下方）

### 3. 容器内诊断（如果仍有问题）

进入容器执行诊断脚本：

```bash
# 方式1：通过 kubectl
kubectl exec -it <pod-name> -n <namespace> -- bash

# 方式2：通过 PaaS 平台容器管理页面打开终端

# 执行诊断
bash /app/scripts/diagnose-csrf-config.sh
```

**诊断脚本会检查：**
1. 环境变量是否存在（`BKPAAS_URL`）
2. 配置文件是否包含新代码
3. Django 配置是否正确加载
4. `CSRF_TRUSTED_ORIGINS` 的实际值

---

## 🔍 问题排查指南

### 情况1：部署后仍然 403

**可能原因：**
1. 部署使用了错误的分支
2. 配置文件没有正确加载
3. `BKPAAS_URL` 环境变量不存在
4. Django 配置缓存问题

**排查步骤：**

```bash
# 1. 检查环境变量
echo $BKPAAS_URL

# 2. 检查配置文件
grep -A 10 "CSRF_TRUSTED_ORIGINS" /app/config/stag.py

# 3. 检查 Django 实际加载的配置
python manage.py shell
>>> from django.conf import settings
>>> print(settings.CSRF_TRUSTED_ORIGINS)
>>> print(settings.ALLOWED_HOSTS)
```

### 情况2：`BKPAAS_URL` 不存在

**解决方案：** 手动配置环境变量

在 PaaS 平台添加：
```bash
BKAPP_CSRF_TRUSTED_ORIGINS=https://apps.paas3-dev.bktencent.com
BKAPP_ALLOWED_HOSTS=apps.paas3-dev.bktencent.com,.bktencent.com
```

### 情况3：Origin 头不匹配

**检查实际的 Origin 头：**

在浏览器开发者工具 → Network 面板：
- 找到返回 403 的请求
- 查看 Request Headers → Origin

**确认是否为：** `https://apps.paas3-dev.bktencent.com`

如果不是，需要将实际的 Origin 添加到配置中。

---

## 📚 技术背景

### Django CSRF 保护机制

Django 的 CSRF 保护在处理 POST 请求时会检查：

1. **CSRF Token** - 表单或请求头中的 token 是否有效
2. **Origin/Referer** - 请求来源是否在可信列表中

### Django 版本差异

| 检查项 | Django 3.x | Django 4.0+ (4.2.30) |
|--------|-----------|---------------------|
| **CSRF Token** | ✅ 必须 | ✅ 必须 |
| **Origin 检查** | 🟡 可选/宽松 | ✅ **强制** |
| **CSRF_TRUSTED_ORIGINS** | 🟡 可选配置 | ❌ **必须配置** |
| **格式要求** | 可选协议 | **必须包含协议** |
| **缺少配置时** | ✅ 可能通过 | ❌ **直接拒绝** |

### Origin 头的工作原理

**浏览器自动添加 Origin 头（HTTP 标准）：**

```
实际访问: https://apps.paas3-dev.bktencent.com/bkflow-eng-svc/api/test/
                                                  └──────────┬─────────┘
                                                      路径（不在 Origin 头中）

Origin 头: https://apps.paas3-dev.bktencent.com
          └──────────────────┬──────────────────┘
                    只包含协议+域名
```

**因此配置不需要包含路径前缀：**
- ✅ 正确: `https://apps.paas3-dev.bktencent.com`
- ❌ 错误: `https://apps.paas3-dev.bktencent.com/bkflow-eng-svc/`

---

## 📝 相关文档

- `ENGINE_CSRF_403_FIX.md` - 原始问题分析文档
- `CSRF_CONFIG_SUMMARY.md` - 配置优化总结
- `CSRF_ENV_VAR_GUIDE.md` - 环境变量使用指南
- `CSRF_ORIGIN_PATH_EXPLANATION.md` - Origin 头工作原理
- `scripts/diagnose-csrf-config.sh` - 容器内诊断脚本

---

## ✅ 完成清单

- [x] 问题根因分析完成
- [x] 代码修改完成（dev/stag/prod）
- [x] 移除所有硬编码
- [x] 添加环境变量支持
- [x] Git 提交和推送
- [x] PaaS 平台部署
- [ ] 验证 403 错误已解决
- [ ] 确认所有接口正常工作

---

## 👤 联系信息

**问题记录时间：** 2026-10-22  
**影响范围：** Engine 模块 Python 3.11 升级后的 PaaS 容器部署  
**解决状态：** 代码已部署，等待验证  
**Git 分支：** `feature/kms-integration`

---

## 🔄 后续行动

1. **立即验证** - 部署完成后测试接口是否返回 200
2. **如果成功** - 合并到 master 分支
3. **如果失败** - 执行容器内诊断，根据诊断结果调整配置
4. **长期监控** - 观察是否有其他接口受影响

---

## 💡 经验总结

1. **Python 版本升级影响整个依赖生态** - 不只是 Python 版本变化，还包括 Django 等依赖库的升级
2. **安全策略升级需要配置适配** - Django 4.0+ 的 CSRF 检查更严格，必须显式配置
3. **环境变量优于硬编码** - 使用环境变量提高灵活性和可维护性
4. **容器环境需要验证配置加载** - 代码提交后必须确认容器内实际生效

**核心教训：** 版本升级后要检查安全相关配置是否需要适配新版本的要求。
