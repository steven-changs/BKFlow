"""
验证 Python 3.11 + Django 3.2+ 的 CSRF 严格性
测试：没有 CSRF_TRUSTED_ORIGINS 配置时，跨域 POST 请求是否会被拒绝
"""
import os
import sys

# 检查 Python 版本
print("="*70)
print("环境信息检查")
print("="*70)
print(f"Python 版本: {sys.version}")
print(f"Python 版本号: {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}")

# 检查 Django 版本
try:
    import django
    print(f"Django 版本: {django.get_version()}")
    print(f"Django 版本号: {django.VERSION}")
except ImportError:
    print("✗ Django 未安装")
    sys.exit(1)

# 判断版本
python_version = f"{sys.version_info.major}.{sys.version_info.minor}"
django_major = django.VERSION[0]
django_minor = django.VERSION[1]

print("\n" + "="*70)
print("版本判断")
print("="*70)

if sys.version_info >= (3, 11):
    print("✓ Python >= 3.11: 是")
else:
    print(f"✗ Python < 3.11: 当前 {python_version}")

if django_major >= 3 and django_minor >= 2:
    print(f"✓ Django >= 3.2: 是 (当前 {django.get_version()})")
    csrf_strict = True
else:
    print(f"✗ Django < 3.2: 当前 {django.get_version()}")
    csrf_strict = False

# 检查配置文件
print("\n" + "="*70)
print("CSRF 配置检查")
print("="*70)

config_files = {
    'dev': 'config/dev.py',
    'stag': 'config/stag.py',
    'prod': 'config/prod.py'
}

for env, filepath in config_files.items():
    if os.path.exists(filepath):
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
            has_csrf_origins = 'CSRF_TRUSTED_ORIGINS' in content
            print(f"{env:5s}: {'✓ 已配置' if has_csrf_origins else '✗ 未配置'} CSRF_TRUSTED_ORIGINS")

# 预测
print("\n" + "="*70)
print("预测结果")
print("="*70)

if sys.version_info >= (3, 11) and django_major >= 3 and django_minor >= 2:
    print("⚠️  当前环境满足严格检查条件：")
    print("   - Python 3.11+")
    print("   - Django 3.2+")
    print("\n如果配置文件缺少 CSRF_TRUSTED_ORIGINS：")
    print("   ❌ 跨域 POST 请求 → 403 Forbidden")
    print("   ❌ 即使 CSRF token 正确也会被拒绝")
    print("\n如果配置文件包含 CSRF_TRUSTED_ORIGINS：")
    print("   ✅ 跨域 POST 请求 → 200 OK (假设 origin 在可信列表中)")
else:
    print("当前环境不满足严格检查条件，可能不会出现 403 问题")

print("\n" + "="*70)
print("建议的验证步骤")
print("="*70)
print("""
1. 临时移除 config/stag.py 中的 CSRF_TRUSTED_ORIGINS 配置
2. 启动 Web 服务（使用 stag 配置）
3. 使用浏览器或 Postman 发送跨域 POST 请求
4. 观察是否返回 403 错误
5. 恢复 CSRF_TRUSTED_ORIGINS 配置
6. 再次测试，观察是否恢复正常

跨域请求特征：
- Origin 头与请求目标域名不同
- 例如：从 https://example.com 请求 http://localhost:8000/api/
""")
