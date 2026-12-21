"""
最小化 CSRF 测试服务
验证 Django 4.2 在没有 CSRF_TRUSTED_ORIGINS 时的行为
"""

# 1. 创建临时配置（无 CSRF_TRUSTED_ORIGINS）
test_settings = """
SECRET_KEY = 'test-secret-key-for-csrf-validation'
DEBUG = True
ALLOWED_HOSTS = ['*']

# 注意：故意不配置 CSRF_TRUSTED_ORIGINS
# CSRF_TRUSTED_ORIGINS = []

MIDDLEWARE = [
    'django.middleware.csrf.CsrfViewMiddleware',
]

ROOT_URLCONF = 'test_csrf_urls'
"""

# 2. 创建测试视图
test_view = """
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

def test_view(request):
    return JsonResponse({'status': 'ok'})
"""

# 3. 测试步骤
print("""
验证步骤：

1. 创建临时 Django 项目：
   django-admin startproject csrf_test
   cd csrf_test

2. 修改 settings.py，移除 CSRF_TRUSTED_ORIGINS 配置

3. 启动服务：
   python manage.py runserver 8001

4. 使用 curl 测试跨域 POST：
   curl -X POST http://localhost:8001/test/ \\
        -H "Origin: https://external.com" \\
        -H "Content-Type: application/json" \\
        -d '{"test": "data"}'

预期结果（Django 4.2）：
❌ 403 Forbidden
{"detail": "CSRF Failed: Origin checking failed - https://external.com does not match any trusted origins."}

5. 添加 CSRF_TRUSTED_ORIGINS = ['https://external.com']

6. 重启服务，再次测试：
✅ 200 OK (如果添加了 @csrf_exempt) 或需要 token
""")
