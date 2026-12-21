"""
CSRF_TRUSTED_ORIGINS 配置建议
使用环境变量避免硬编码
"""

print("="*70)
print("CSRF_TRUSTED_ORIGINS 最佳实践")
print("="*70)

best_practices = """
# 方案对比

## ❌ 硬编码方式（不推荐）
```python
CSRF_TRUSTED_ORIGINS = [
    "https://apps.paas3-dev.bktencent.com",
    "http://apps.paas3-dev.bktencent.com",
]
```
问题：
- 域名写死，无法适应不同环境
- 每次域名变更需要改代码
- 不符合 12-Factor App 原则

---

## ✅ 环境变量方式（推荐）

蓝鲸 PaaS 平台提供的关键环境变量：
- BKPAAS_BK_DOMAIN: 蓝鲸域名（如 bktencent.com）
- BKPAAS_URL: 应用完整访问地址（平台自动注入）

### 推荐配置 1：使用 BKPAAS_URL（最佳）
```python
import os

# 从平台获取应用访问地址
BKPAAS_URL = os.getenv("BKPAAS_URL", "")

# 构建 CSRF_TRUSTED_ORIGINS
CSRF_TRUSTED_ORIGINS = []
if BKPAAS_URL:
    # 支持 https 和 http
    if BKPAAS_URL.startswith("https://"):
        CSRF_TRUSTED_ORIGINS.append(BKPAAS_URL)
        CSRF_TRUSTED_ORIGINS.append(BKPAAS_URL.replace("https://", "http://"))
    elif BKPAAS_URL.startswith("http://"):
        CSRF_TRUSTED_ORIGINS.append(BKPAAS_URL)
        CSRF_TRUSTED_ORIGINS.append(BKPAAS_URL.replace("http://", "https://"))
```

### 推荐配置 2：使用自定义环境变量
```python
import os

# 支持自定义配置（兼容平台变量）
CSRF_TRUSTED_ORIGINS_STR = os.getenv(
    "BKAPP_CSRF_TRUSTED_ORIGINS",  # 自定义环境变量
    os.getenv("BKPAAS_URL", "")    # 降级使用平台变量
)

# 解析为列表（支持逗号分隔多个域名）
CSRF_TRUSTED_ORIGINS = [
    origin.strip() 
    for origin in CSRF_TRUSTED_ORIGINS_STR.split(",") 
    if origin.strip()
]

# 如果是单个 URL，自动添加 http/https 变体
if len(CSRF_TRUSTED_ORIGINS) == 1:
    origin = CSRF_TRUSTED_ORIGINS[0]
    if origin.startswith("https://"):
        CSRF_TRUSTED_ORIGINS.append(origin.replace("https://", "http://"))
    elif origin.startswith("http://"):
        CSRF_TRUSTED_ORIGINS.append(origin.replace("http://", "https://"))
```

### 推荐配置 3：基于 BKPAAS_BK_DOMAIN 构建
```python
import os

# 获取蓝鲸域名
BKPAAS_BK_DOMAIN = os.getenv("BKPAAS_BK_DOMAIN", "")
BKPAAS_ENVIRONMENT = os.getenv("BKPAAS_ENVIRONMENT", "prod")

# 根据环境构建域名
if BKPAAS_BK_DOMAIN:
    if BKPAAS_ENVIRONMENT == "stag":
        subdomain = f"apps.paas3-dev.{BKPAAS_BK_DOMAIN}"
    else:  # prod
        subdomain = f"apps.paas3.{BKPAAS_BK_DOMAIN}"
    
    CSRF_TRUSTED_ORIGINS = [
        f"https://{subdomain}",
        f"http://{subdomain}",
    ]
else:
    # 本地开发环境降级配置
    CSRF_TRUSTED_ORIGINS = []
```

---

## 📋 各环境配置示例

### config/prod.py
```python
import os

# 生产环境从环境变量读取
CSRF_TRUSTED_ORIGINS_STR = os.getenv("BKAPP_CSRF_TRUSTED_ORIGINS", "")
if CSRF_TRUSTED_ORIGINS_STR:
    CSRF_TRUSTED_ORIGINS = [
        origin.strip() 
        for origin in CSRF_TRUSTED_ORIGINS_STR.split(",") 
        if origin.strip()
    ]
else:
    # 降级：使用 BKPAAS_URL
    BKPAAS_URL = os.getenv("BKPAAS_URL", "")
    if BKPAAS_URL:
        CSRF_TRUSTED_ORIGINS = [BKPAAS_URL]
        if BKPAAS_URL.startswith("https://"):
            CSRF_TRUSTED_ORIGINS.append(BKPAAS_URL.replace("https://", "http://"))
```

### config/stag.py
```python
import os

# 预发布环境从环境变量读取
CSRF_TRUSTED_ORIGINS_STR = os.getenv("BKAPP_CSRF_TRUSTED_ORIGINS", "")
if CSRF_TRUSTED_ORIGINS_STR:
    CSRF_TRUSTED_ORIGINS = [
        origin.strip() 
        for origin in CSRF_TRUSTED_ORIGINS_STR.split(",") 
        if origin.strip()
    ]
else:
    # 降级：使用 BKPAAS_URL
    BKPAAS_URL = os.getenv("BKPAAS_URL", "")
    if BKPAAS_URL:
        CSRF_TRUSTED_ORIGINS = [BKPAAS_URL]
        if BKPAAS_URL.startswith("https://"):
            CSRF_TRUSTED_ORIGINS.append(BKPAAS_URL.replace("https://", "http://"))
```

### config/dev.py
```python
import os

# 本地开发环境支持自定义
CSRF_TRUSTED_ORIGINS_STR = os.getenv("BKAPP_CSRF_TRUSTED_ORIGINS", "")
if CSRF_TRUSTED_ORIGINS_STR:
    CSRF_TRUSTED_ORIGINS = [
        origin.strip() 
        for origin in CSRF_TRUSTED_ORIGINS_STR.split(",") 
        if origin.strip()
    ]
else:
    # 本地开发默认配置
    CSRF_TRUSTED_ORIGINS = [
        "http://localhost:8080",
        "http://127.0.0.1:8080",
    ]
```

---

## 🎯 推荐方案总结

**最佳实践**：使用 **推荐配置 2**
- 优先使用自定义环境变量 `BKAPP_CSRF_TRUSTED_ORIGINS`
- 降级使用平台变量 `BKPAAS_URL`
- 支持多域名（逗号分隔）
- 自动处理 http/https 变体

**部署时配置环境变量**：
```bash
# 在 PaaS 平台的环境变量配置页面添加
BKAPP_CSRF_TRUSTED_ORIGINS=https://apps.paas3-dev.bktencent.com
```

**优点**：
✅ 无硬编码
✅ 环境隔离
✅ 易于维护
✅ 符合 12-Factor App
✅ 支持多域名
"""

print(best_practices)

print("\n" + "="*70)
print("检查 PaaS 平台可用的环境变量")
print("="*70)

paas_vars = """
根据 env.py，PaaS 平台提供的相关环境变量：

✅ BKPAAS_URL              应用访问地址（推荐使用）
✅ BKPAAS_BK_DOMAIN        蓝鲸域名
✅ BKPAAS_ENVIRONMENT      环境标识（prod/stag）
✅ BKPAAS_APP_ID           应用 ID

建议优先级：
1. BKAPP_CSRF_TRUSTED_ORIGINS（自定义，最灵活）
2. BKPAAS_URL（平台提供，最简单）
3. 基于 BKPAAS_BK_DOMAIN 构建（需要了解域名规则）
"""

print(paas_vars)
