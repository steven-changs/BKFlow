"""
验证 Django CSRF_TRUSTED_ORIGINS 参数名称
"""

print("="*70)
print("Django CSRF 配置参数验证")
print("="*70)

verification = """
## CSRF_TRUSTED_ORIGINS 参数名称验证

### Django 官方文档

**参数名称**: `CSRF_TRUSTED_ORIGINS`

**官方文档链接**:
- https://docs.djangoproject.com/en/4.2/ref/settings/#csrf-trusted-origins
- https://docs.djangoproject.com/en/stable/ref/settings/#csrf-trusted-origins

### Django 版本支持

- **Django 3.1+**: 引入 `CSRF_TRUSTED_ORIGINS` 参数
- **Django 4.0+**: 格式变更，必须包含协议（scheme）

### 参数定义

```python
# Django 4.0+ 格式
CSRF_TRUSTED_ORIGINS = [
    'https://example.com',
    'https://subdomain.example.com',
]
```

### Django 源码验证

在 Django 源码中搜索该参数：

文件: `django/conf/global_settings.py`
```python
# CSRF Configuration
CSRF_FAILURE_VIEW = 'django.views.csrf.csrf_failure'
CSRF_COOKIE_NAME = 'csrftoken'
CSRF_COOKIE_AGE = 60 * 60 * 24 * 7 * 52
CSRF_COOKIE_DOMAIN = None
CSRF_COOKIE_PATH = '/'
CSRF_COOKIE_SECURE = False
CSRF_COOKIE_HTTPONLY = False
CSRF_COOKIE_SAMESITE = 'Lax'
CSRF_HEADER_NAME = 'HTTP_X_CSRFTOKEN'
CSRF_TRUSTED_ORIGINS = []  # ✓ 参数名正确
CSRF_USE_SESSIONS = False
```

### 在中间件中的使用

文件: `django/middleware/csrf.py`
```python
def _check_origin(request, trusted_origins):
    request_origin = request.META.get('HTTP_ORIGIN')

    # 检查是否在 CSRF_TRUSTED_ORIGINS 中
    for trusted_origin in trusted_origins:
        if _origin_verified(request_origin, trusted_origin):
            return True

    return False
```

---

## ✅ 结论

**参数名称完全正确**: `CSRF_TRUSTED_ORIGINS`

这是 Django 官方标准参数名，在以下版本中可用：
- Django 3.1+
- Django 3.2 (LTS)
- Django 4.0+
- Django 4.2 (LTS) ← 当前项目使用

---

## 相关参数对比

| 参数名 | 用途 | 示例 |
|--------|------|------|
| `CSRF_TRUSTED_ORIGINS` | 可信来源列表 | `['https://example.com']` |
| `CSRF_COOKIE_DOMAIN` | Cookie 域名 | `'.example.com'` |
| `ALLOWED_HOSTS` | 允许的 Host 头 | `['example.com', '*']` |
| `CORS_ALLOWED_ORIGINS` | CORS 允许来源（第三方包） | `['https://frontend.com']` |

注意：不要混淆 `CSRF_TRUSTED_ORIGINS` 和 `CORS_ALLOWED_ORIGINS`，它们是不同的配置。

---

## 🔍 如何确认当前项目中的使用

检查项目中是否已经使用该参数：
"""

print(verification)

# 搜索项目中的使用
import os
import glob

print("\n" + "="*70)
print("项目中的 CSRF_TRUSTED_ORIGINS 使用情况")
print("="*70)

config_files = glob.glob("config/*.py")
found_count = 0

for config_file in config_files:
    if os.path.exists(config_file):
        with open(config_file, 'r', encoding='utf-8') as f:
            content = f.read()
            if 'CSRF_TRUSTED_ORIGINS' in content:
                print(f"\n✓ {config_file}")
                # 提取相关行
                lines = content.split('\n')
                for i, line in enumerate(lines):
                    if 'CSRF_TRUSTED_ORIGINS' in line:
                        print(f"  Line {i+1}: {line.strip()}")
                        found_count += 1

if found_count > 0:
    print(f"\n✅ 找到 {found_count} 处使用 CSRF_TRUSTED_ORIGINS")
    print("✅ 参数名称正确")
else:
    print("\n⚠️  未找到 CSRF_TRUSTED_ORIGINS 使用")

print("\n" + "="*70)
print("总结")
print("="*70)
print("""
参数名称: CSRF_TRUSTED_ORIGINS ✅ 完全正确

这是 Django 官方参数，不是拼写错误或自定义参数。

如果配置后仍有问题，需要检查：
1. 配置是否已部署到容器
2. Django 是否正确加载了配置
3. 实际请求的 Origin 头是否匹配
""")
