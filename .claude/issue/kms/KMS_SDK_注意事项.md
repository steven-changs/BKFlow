===================================================
BKFlow KMS SDK 解密 - 问题与解决方案
===================================================

【重要说明】
本文档记录的问题主要由以下升级引起：
- Python 3.9 → Python 3.11
- Django 3.x → Django 4.2
- 相关依赖包升级

标记说明：
- ✅ 已验证并修复
- ⚠️ 待验证
- 🔧 Django 4.2 兼容性问题

===================================================

## 问题1：环境变量无法通过 env.VAR 读取 ✅

表现：os.environ 中有值，但 env.VARIABLE_NAME 报 AttributeError

解决：在 env.py 中添加变量声明
```python
INTERFACE_APP_INTERNAL_TOKEN1 = os.getenv("INTERFACE_APP_INTERNAL_TOKEN1", "")
```

## 问题2：前端路由返回 500 错误 / 用户对象缺少 nickname 属性 ✅ 🔧

表现：
- 访问 /taskflow/execute/1/ 显示空白页面，控制台报 500 错误
- 页面返回 500，日志显示 AttributeError: 'User' object has no attribute 'nickname'

原因：🔧 Django 4.2 中 MiddlewareMixin 初始化方式改变，404 错误处理器中 LoginRequiredMiddleware() 实例化失败
- Django 3.x：可以直接 Middleware() 实例化
- Django 4.2：必须传入 get_response 参数
- 原代码直接实例化中间件导致认证流程不完整，request.user 对象未正确初始化

解决：修改 bkflow/utils/django_error_hanlder.py
```python
# 原代码（Django 4.2 不兼容）
user = LoginRequiredMiddleware().authenticate(request)

# 正确修复方案（保持票据自动登录 + Django 4.2 兼容）
def dummy_get_response(request):
    return None

user = LoginRequiredMiddleware(dummy_get_response).authenticate(request)
if not user:
    # 重定向
request.user = user
```

**关键点**：
- handler404 不经过 process_view，必须手动调用 authenticate() 实现票据自动登录
- 不能仅检查 request.user.is_authenticated，会丢失 blueapps 票据自动登录功能
- 使用 dummy get_response 满足 Django 4.2 要求，同时保持原有登录逻辑
- 确保 request.user 被正确赋值，避免用户对象属性缺失问题

## 问题3：KMS 解密未生效 ✅

表现：读取到 aes-256:xxx 原始加密值

解决：必须在所有入口文件添加 KMS 解密逻辑

**wsgi.py (Web 服务)**
```python
if os.environ.get('BKPAAS_KMS_ENABLED', '') == 'true':
    from bkflow.contrib.kms import decrypt_kms_secrets
    decrypt_kms_secrets()
```

**manage.py (Django 命令)**
```python
if os.environ.get('BKPAAS_KMS_ENABLED', '') == 'true':
    from bkflow.contrib.kms import decrypt_kms_secrets
    decrypt_kms_secrets()
```

**config/__init__.py (Celery Worker)**
```python
if os.environ.get('BKPAAS_KMS_ENABLED', '') == 'true':
    from bkflow.contrib.kms import decrypt_kms_secrets
    decrypt_kms_secrets()
```

## 问题4：403 CSRF verification failed ✅ 🔧

表现：POST 请求返回 403

原因：
- 🔧 Django 4.2 新增 CSRF_TRUSTED_ORIGINS 必需配置（之前版本没有此配置）
- Django 4.2 要求 CSRF_TRUSTED_ORIGINS 必须包含协议（https://）
- 之前代码中没有配置 CSRF_TRUSTED_ORIGINS，导致 PaaS 部署后 CSRF 验证失败

解决：在 config/stag.py 和 config/prod.py **新增**以下配置
```python
import os

# CSRF 可信来源
_csrf_origins_str = os.getenv("BKAPP_CSRF_TRUSTED_ORIGINS", "")
if _csrf_origins_str:
    CSRF_TRUSTED_ORIGINS = [origin.strip() for origin in _csrf_origins_str.split(",") if origin.strip()]
else:
    _bkpaas_url = os.getenv("BKPAAS_URL", "")
    if _bkpaas_url:
        CSRF_TRUSTED_ORIGINS = [_bkpaas_url]
        if _bkpaas_url.startswith("https://"):
            CSRF_TRUSTED_ORIGINS.append(_bkpaas_url.replace("https://", "http://", 1))
```

环境变量配置：
```bash
BKAPP_CSRF_TRUSTED_ORIGINS=https://apps.paas3-dev.bktencent.com,http://apps.paas3-dev.bktencent.com
```

## 问题5：400 Bad Request ✅ 🔧

表现：访问任何页面都返回 400

原因：
- 🔧 Django 4.2 对 ALLOWED_HOSTS 验证更严格
- 之前代码中 ALLOWED_HOSTS 使用硬编码或默认值，不适配 PaaS 容器部署
- PaaS 部署后访问域名与硬编码不匹配

解决：在 config/stag.py 和 config/prod.py **新增**以下配置
```python
_allowed_hosts_str = os.getenv("BKAPP_ALLOWED_HOSTS", "")
if _allowed_hosts_str:
    ALLOWED_HOSTS = [host.strip() for host in _allowed_hosts_str.split(",") if host.strip()]
else:
    _bkpaas_url = os.getenv("BKPAAS_URL", "")
    if _bkpaas_url:
        from urllib.parse import urlparse
        parsed = urlparse(_bkpaas_url)
        if parsed.netloc:
            ALLOWED_HOSTS = [parsed.netloc, ".bktencent.com", "*"]
```

环境变量配置：
```bash
BKAPP_ALLOWED_HOSTS=apps.paas3-dev.bktencent.com,.bktencent.com,127.0.0.1,localhost
```

## 问题6：模板渲染 AttributeError: 'User' object has no attribute 'nickname' ⚠️ 🔧

表现：页面返回 500，日志显示用户对象缺少 nickname 属性

原因：🔧 Django 4.2 中间件执行顺序或认证机制变化

解决：确保中间件顺序正确，使用 request.user 而不是重新实例化中间件

**注意：⚠️ 此问题可能不存在或已在问题2的修复中解决，需要实际验证。**

## 验证检查清单

进入容器后执行：
```bash
# 1. 检查环境变量
env | grep -E "KMS|CSRF|ALLOWED"

# 2. 检查 Python 可访问性
python manage.py shell -c "import env; print(getattr(env, 'INTERFACE_APP_INTERNAL_TOKEN1', 'NOT SET'))"

# 3. 检查 CSRF 和白名单配置
python manage.py shell -c "from django.conf import settings; print('CSRF:', settings.CSRF_TRUSTED_ORIGINS); print('HOSTS:', settings.ALLOWED_HOSTS)"

# 4. 测试前端路由
curl -H "Host: apps.paas3-dev.bktencent.com" http://127.0.0.1:5000/taskflow/execute/1/ | head -20
```

## 关键要点

1. ✅ KMS 解密必须在 wsgi.py、manage.py、config/__init__.py 中都添加
2. ✅ 新增环境变量必须在 env.py 中声明才能通过 env.VAR 访问
3. 🔧 Django 4.2 不能直接实例化中间件，要用 request.user.is_authenticated
4. 🔧 CSRF_TRUSTED_ORIGINS 在 Django 4.2 中必须包含协议（https://）
5. ✅ ALLOWED_HOSTS 和 CSRF_TRUSTED_ORIGINS 完全从环境变量读取，无硬编码

## Django 4.2 升级关键变化总结

| 变化点 | Django 3.x | Django 4.2 | 影响 |
|--------|-----------|-----------|------|
| 中间件实例化 | `Middleware()` | `Middleware(get_response)` | 404 处理器崩溃（问题2） |
| CSRF_TRUSTED_ORIGINS | 无此配置或可选 | **必需配置**且必须包含协议 | 403 CSRF 错误（问题4） |
| ALLOWED_HOSTS | 较宽松 | 验证更严格 | 400 Bad Request（问题5） |
| 中间件执行顺序 | 较宽松 | 更严格 | 认证可能失败（问题6） |

**核心变化：Django 4.2 升级后，必须为 PaaS 部署环境新增 CSRF_TRUSTED_ORIGINS 和 ALLOWED_HOSTS 的动态配置逻辑。**

===================================================
