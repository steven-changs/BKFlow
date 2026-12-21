#!/bin/bash
# Engine 服务空白页面快速诊断脚本

echo "=========================================="
echo "Engine 服务诊断脚本"
echo "=========================================="
echo ""

echo "【1】检查服务进程"
echo "----------------------------------------"
ps aux | grep -E "gunicorn|python.*manage" | grep -v grep
echo ""

echo "【2】检查最近的错误日志"
echo "----------------------------------------"
if [ -f "/app/logs/bkflow.log" ]; then
    echo ">>> 最近 50 行日志（包含错误）:"
    tail -50 /app/logs/bkflow.log | grep -i -E "error|exception|traceback" || echo "未发现明显错误"
else
    echo "日志文件不存在: /app/logs/bkflow.log"
fi
echo ""

echo "【3】检查 Django 关键配置"
echo "----------------------------------------"
python manage.py shell <<EOF
from django.conf import settings
print("DEBUG =", settings.DEBUG)
print("ALLOWED_HOSTS =", settings.ALLOWED_HOSTS)
print("CSRF_TRUSTED_ORIGINS =", settings.CSRF_TRUSTED_ORIGINS)
print("STATIC_URL =", settings.STATIC_URL)
print("STATIC_ROOT =", settings.STATIC_ROOT)

import os
if settings.STATIC_ROOT:
    print("STATIC_ROOT exists =", os.path.exists(settings.STATIC_ROOT))
    if os.path.exists(settings.STATIC_ROOT):
        print("STATIC files count =", len(os.listdir(settings.STATIC_ROOT)) if os.path.isdir(settings.STATIC_ROOT) else "Not a directory")
EOF
echo ""

echo "【4】测试本地接口"
echo "----------------------------------------"
echo ">>> 测试 /template/mock/execute/false/125/"
curl -s -w "\n状态码: %{http_code}\n" http://127.0.0.1:5000/template/mock/execute/false/125/ | head -50
echo ""

echo "【5】检查路由配置"
echo "----------------------------------------"
python manage.py show_urls 2>/dev/null | grep -i "template" | head -10 || echo "无法获取路由列表（可能没有安装 django-extensions）"
echo ""

echo "【6】检查环境变量"
echo "----------------------------------------"
env | grep -E "BKAPP_|BKPAAS_|DJANGO_SETTINGS" | sort
echo ""

echo "=========================================="
echo "诊断完成"
echo "=========================================="
echo ""
echo "【下一步操作】"
echo "1. 如果日志中有明确错误 → 根据错误信息排查"
echo "2. 如果 DEBUG=False 且页面空白 → 可能需要检查错误处理逻辑"
echo "3. 如果静态文件不存在 → 需要运行 collectstatic"
echo "4. 如果本地访问也是 500 → 查看完整日志文件"
echo ""
