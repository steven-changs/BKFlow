#!/bin/bash
# Engine Web 容器诊断脚本

echo "=========================================="
echo "Engine Web Container Diagnostics"
echo "=========================================="
echo ""

echo "=== 1. Environment Variables ==="
echo "BKFLOW_MODULE_TYPE: $BKFLOW_MODULE_TYPE"
echo "DJANGO_SETTINGS_MODULE: $DJANGO_SETTINGS_MODULE"
echo "BKPAAS_ENVIRONMENT: $BKPAAS_ENVIRONMENT"
echo ""

echo "=== 2. Python Version ==="
python --version
echo ""

echo "=== 3. Django Settings Check ==="
python manage.py diffsettings | grep -E "CSRF_TRUSTED_ORIGINS|ALLOWED_HOSTS"
echo ""

echo "=== 4. CSRF Configuration Test ==="
python << 'PYEOF'
from django.conf import settings
print("Has CSRF_TRUSTED_ORIGINS:", hasattr(settings, 'CSRF_TRUSTED_ORIGINS'))
if hasattr(settings, 'CSRF_TRUSTED_ORIGINS'):
    print("CSRF_TRUSTED_ORIGINS:", settings.CSRF_TRUSTED_ORIGINS)
else:
    print("WARNING: CSRF_TRUSTED_ORIGINS not configured!")

print("\nALLOWED_HOSTS:", settings.ALLOWED_HOSTS)
print("BKFLOW_MODULE_TYPE:", settings.BKFLOW_MODULE.type)
PYEOF
echo ""

echo "=== 5. Database Connection Test ==="
python << 'PYEOF'
from django.db import connection
try:
    connection.ensure_connection()
    print("✓ Database connection successful")
    print("Database name:", connection.settings_dict['NAME'])
except Exception as e:
    print("✗ Database connection failed:", e)
PYEOF
echo ""

echo "=== 6. Django Check ==="
python manage.py check
echo ""

echo "=== 7. Test Local API Endpoint ==="
curl -s -X POST http://localhost:8001/task_admin/get_tasks_states/ \
  -H "Content-Type: application/json" \
  -d '{"space_id":1,"task_ids":[8435]}' | head -n 5
echo ""

echo "=== 8. Recent Error Logs ==="
if [ -f /app/logs/bkflow.log ]; then
    echo "Last 20 lines of bkflow.log:"
    tail -n 20 /app/logs/bkflow.log
else
    echo "Log file not found at /app/logs/bkflow.log"
fi
echo ""

echo "=========================================="
echo "Diagnostics Complete"
echo "=========================================="
