# CSRF 配置优化总结

## 📋 修改内容

### 1. 移除硬编码

**之前（硬编码）：**
```python
CSRF_TRUSTED_ORIGINS = [
    "https://apps.paas3-dev.bktencent.com",
    "http://apps.paas3-dev.bktencent.com",
]
```

**现在（环境变量）：**
```python
import os

_csrf_origins_str = os.getenv("BKAPP_CSRF_TRUSTED_ORIGINS", "")
if _csrf_origins_str:
    CSRF_TRUSTED_ORIGINS = [origin.strip() for origin in _csrf_origins_str.split(",") if origin.strip()]
else:
    _bkpaas_url = os.getenv("BKPAAS_URL", "")
    if _bkpaas_url:
        CSRF_TRUSTED_ORIGINS = [_bkpaas_url]
        # 自动添加 http/https 变体
    else:
        # 硬编码作为最后降级
        CSRF_TRUSTED_ORIGINS = [...]
```

### 2. 修改的文件

- ✅ `config/stag.py` - 预发布环境
- ✅ `config/prod.py` - 生产环境
- ℹ️ `config/dev.py` - 本地开发（未修改，按需配置）

---

## 🎯 环境变量配置优先级

1. **BKAPP_CSRF_TRUSTED_ORIGINS**（最高优先级）
   - 自定义环境变量
   - 支持多个域名（逗号分隔）
   - 示例：`https://apps.paas3-dev.bktencent.com,https://custom.domain.com`

2. **BKPAAS_URL**（平台自动注入）
   - PaaS 平台提供的应用访问地址
   - 自动生成 http/https 变体
   - 示例：`https://apps.paas3-dev.bktencent.com`

3. **硬编码降级**（最低优先级）
   - 仅作为后备方案
   - 当环境变量都不存在时使用

---

## 🚀 使用方式

### 场景 1：使用平台默认配置（推荐）

**无需任何配置！**

PaaS 平台会自动注入 `BKPAAS_URL` 环境变量，代码会自动读取并配置。

### 场景 2：自定义单个域名

在 PaaS 平台的环境变量配置页面添加：

```bash
BKAPP_CSRF_TRUSTED_ORIGINS=https://apps.paas3-dev.bktencent.com
```

### 场景 3：配置多个域名

```bash
BKAPP_CSRF_TRUSTED_ORIGINS=https://apps.paas3-dev.bktencent.com,https://custom.domain.com,http://localhost:8080
```

### 场景 4：本地开发

如果本地需要跨域（前端独立运行），设置环境变量：

```powershell
# PowerShell
$env:BKAPP_CSRF_TRUSTED_ORIGINS="http://localhost:8080,http://127.0.0.1:8080"
python manage.py runserver
```

---

## ✅ 优势

1. **无硬编码** - 域名从环境变量读取
2. **环境隔离** - 不同环境使用不同配置
3. **易于维护** - 域名变更只需修改环境变量
4. **向后兼容** - 保留硬编码作为降级方案
5. **自动化** - 利用平台注入的 `BKPAAS_URL`
6. **灵活性** - 支持多域名配置

---

## 🧪 验证配置

运行验证脚本：

```powershell
cd D:\program\project\BAK1\BKFlow
python test_csrf_simple.py
```

应该看到：
- `config/stag.py`: ✓ 已配置 CSRF_TRUSTED_ORIGINS
- `config/prod.py`: ✓ 已配置 CSRF_TRUSTED_ORIGINS

---

## 📝 部署说明

### 容器部署

**通常不需要额外配置！**

PaaS 平台会自动注入 `BKPAAS_URL`，代码会自动读取。

### 如果需要自定义

1. 登录蓝鲸 PaaS 开发者中心
2. 进入应用 → 环境配置 → 环境变量
3. 添加环境变量：
   - 键：`BKAPP_CSRF_TRUSTED_ORIGINS`
   - 值：`https://your-domain.com`
4. 重新部署应用

---

## 🔍 Python 版本差异分析总结

基于前面的验证，现在可以给出完整结论：

### 问题根源

```
Python 3.9 + Django 3.x          Python 3.11 + Django 4.2.30
        ↓                                 ↓
CSRF Origin 检查宽松              CSRF Origin 检查严格
        ↓                                 ↓
未配置时可能通过                   未配置时强制拒绝
        ↓                                 ↓
✅ 200 OK                          ❌ 403 Forbidden
```

### 核心变化

**Django 4.0+ 的强制要求：**
1. ✅ `CSRF_TRUSTED_ORIGINS` 必须包含协议（`https://`）
2. ✅ 跨域 POST 请求必须验证 Origin 头
3. ✅ 未配置时直接拒绝（不再宽容）

### 解决方案

✅ 添加 `CSRF_TRUSTED_ORIGINS` 配置（已完成）
✅ 使用环境变量避免硬编码（已完成）
✅ 支持平台自动注入（已完成）

---

## 📚 相关文档

- `ENGINE_CSRF_403_FIX.md` - 问题分析和修复文档
- `CSRF_ENV_VAR_GUIDE.md` - 环境变量配置指南
- `config/csrf_utils.py` - 配置辅助工具
