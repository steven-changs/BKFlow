#!/bin/bash
# CSRF 403 错误容器内测试脚本
# 使用方法：在容器内执行 bash container-csrf-test.sh

echo "=========================================="
echo "BKFlow Engine CSRF 配置诊断脚本"
echo "=========================================="
echo ""

# 1. 检查环境变量
echo "【1】检查关键环境变量"
echo "----------------------------------------"
echo "BKPAAS_URL = $BKPAAS_URL"
echo "BKPAAS_ENVIRONMENT = $BKPAAS_ENVIRONMENT"
echo "BKAPP_CSRF_TRUSTED_ORIGINS = $BKAPP_CSRF_TRUSTED_ORIGINS"
echo "BKAPP_ALLOWED_HOSTS = $BKAPP_ALLOWED_HOSTS"
echo ""

# 2. 检查配置文件
echo "【2】检查配置文件内容"
echo "----------------------------------------"
if [ -f "/app/config/stag.py" ]; then
    echo ">>> /app/config/stag.py 中的 CSRF_TRUSTED_ORIGINS 配置:"
    grep -A 15 "CSRF_TRUSTED_ORIGINS" /app/config/stag.py || echo "未找到配置"
else
    echo "配置文件不存在: /app/config/stag.py"
fi
echo ""

# 3. 检查 Django 实际加载的配置
echo "【3】检查 Django 实际加载的配置"
echo "----------------------------------------"
python manage.py shell <<EOF
from django.conf import settings
print("Django Version:", settings.DEBUG and "DEBUG模式" or "生产模式")
print("CSRF_TRUSTED_ORIGINS =", settings.CSRF_TRUSTED_ORIGINS)
print("ALLOWED_HOSTS =", settings.ALLOWED_HOSTS)
print("CSRF_COOKIE_DOMAIN =", getattr(settings, 'CSRF_COOKIE_DOMAIN', 'Not Set'))
print("CSRF_USE_SESSIONS =", getattr(settings, 'CSRF_USE_SESSIONS', 'Not Set'))
EOF
echo ""

# 4. 测试接口（如果提供了 URL）
echo "【4】测试 CSRF 接口"
echo "----------------------------------------"
if [ -n "$BKPAAS_URL" ]; then
    TEST_URL="${BKPAAS_URL}/bkflow-eng-svc/task_admin/get_tasks_states/"
    echo "测试 URL: $TEST_URL"
    echo "发送 POST 请求..."

    curl -X POST "$TEST_URL" \
      -H "Origin: $BKPAAS_URL" \
      -H "Content-Type: application/json" \
      -d '{"space_id": 1, "task_ids": []}' \
      -w "\n状态码: %{http_code}\n" \
      -s
else
    echo "BKPAAS_URL 未设置，跳过接口测试"
fi
echo ""

# 5. 检查 Python 和 Django 版本
echo "【5】检查版本信息"
echo "----------------------------------------"
python --version
python -c "import django; print('Django Version:', django.get_version())"
echo ""

# 6. 检查进程和端口
echo "【6】检查服务进程"
echo "----------------------------------------"
ps aux | grep -E "gunicorn|celery|python" | grep -v grep
echo ""

# 7. 总结
echo "=========================================="
echo "诊断完成"
echo "=========================================="
echo ""
echo "【诊断结果说明】"
echo "1. 如果 CSRF_TRUSTED_ORIGINS 为空列表 [] → 配置未生效"
echo "2. 如果 CSRF_TRUSTED_ORIGINS 包含你的域名 → 配置正确"
echo "3. 如果接口返回 200 → 问题已解决"
echo "4. 如果接口返回 403 → 需要进一步检查 Origin 头匹配"
echo ""
