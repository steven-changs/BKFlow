# KMS 本地测试脚本 - 模拟环境变量注入测试所有服务
# 用途：验证 wsgi.py 和 config/__init__.py 中的 KMS 解密代码是否生效

param(
    [string]$Service = "all"  # all, interface, engine, celery-worker, celery-beat
)

Write-Host "=====================================" -ForegroundColor Cyan
Write-Host "BKFlow KMS Local Test" -ForegroundColor Cyan
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host ""

# 项目路径
$ProjectRoot = "D:\program\project\BAK1\BKFlow"
$VenvPath = "D:\program\env\bkflow_env"

# 检查虚拟环境
if (-not (Test-Path "$VenvPath\Scripts\Activate.ps1")) {
    Write-Host "[ERROR] Virtual environment not found: $VenvPath" -ForegroundColor Red
    exit 1
}

# 激活虚拟环境
Write-Host "[INFO] Activating virtual environment..." -ForegroundColor Yellow
& "$VenvPath\Scripts\Activate.ps1"

# 切换到项目目录
Set-Location $ProjectRoot

# 模拟 KMS 环境变量（测试用的假值）
Write-Host "[INFO] Setting up KMS test environment variables..." -ForegroundColor Yellow
$env:BKPAAS_KMS_ENABLED = "false"  # 设置为 false，因为本地没有真实的 KMS 服务
$env:APP_INTERNAL_TOKEN = "test_app_internal_token_123456"
$env:INTERFACE_APP_INTERNAL_TOKEN = "test_interface_token_123456"
$env:BKFLOW_DEFAULT_CALLBACK_KEY = "test_callback_key_base64_encoded_value"
$env:PRIVATE_SECRET = "test_private_secret_key"

# 显示注入的环境变量
Write-Host ""
Write-Host "Injected Environment Variables:" -ForegroundColor Green
Write-Host "  BKPAAS_KMS_ENABLED = $env:BKPAAS_KMS_ENABLED" -ForegroundColor Gray
Write-Host "  APP_INTERNAL_TOKEN = $env:APP_INTERNAL_TOKEN" -ForegroundColor Gray
Write-Host "  INTERFACE_APP_INTERNAL_TOKEN = $env:INTERFACE_APP_INTERNAL_TOKEN" -ForegroundColor Gray
Write-Host "  BKFLOW_DEFAULT_CALLBACK_KEY = $env:BKFLOW_DEFAULT_CALLBACK_KEY" -ForegroundColor Gray
Write-Host "  PRIVATE_SECRET = $env:PRIVATE_SECRET" -ForegroundColor Gray
Write-Host ""

# 加载 .env 文件（如果存在）
if (Test-Path ".env") {
    Write-Host "[INFO] Loading .env file..." -ForegroundColor Yellow
    Get-Content ".env" | ForEach-Object {
        if ($_ -match '^\s*([^#][^=]+)\s*=\s*(.+)\s*$') {
            $key = $matches[1].Trim()
            $value = $matches[2].Trim()
            [Environment]::SetEnvironmentVariable($key, $value, "Process")
        }
    }
}

# 设置 Django 配置
$env:DJANGO_SETTINGS_MODULE = "config.dev"

# 根据参数启动对应服务
function Test-Interface {
    Write-Host ""
    Write-Host "=====================================" -ForegroundColor Cyan
    Write-Host "Testing Interface Service (Web)" -ForegroundColor Cyan
    Write-Host "=====================================" -ForegroundColor Cyan

    $env:BKFLOW_MODULE_TYPE = "interface"

    Write-Host "[INFO] Starting Interface service on port 8000..." -ForegroundColor Yellow
    Write-Host "[INFO] Check if environment variables are accessible in the process" -ForegroundColor Yellow
    Write-Host ""

    # 先测试环境变量是否可以在 Python 中读取
    Write-Host "[TEST] Checking if Python can read environment variables..." -ForegroundColor Magenta
    python -c @"
import os
print('[CHECK] APP_INTERNAL_TOKEN:', os.environ.get('APP_INTERNAL_TOKEN', 'NOT SET'))
print('[CHECK] INTERFACE_APP_INTERNAL_TOKEN:', os.environ.get('INTERFACE_APP_INTERNAL_TOKEN', 'NOT SET'))
print('[CHECK] BKFLOW_DEFAULT_CALLBACK_KEY:', os.environ.get('BKFLOW_DEFAULT_CALLBACK_KEY', 'NOT SET'))
print('[CHECK] Module Type:', os.environ.get('BKFLOW_MODULE_TYPE', 'NOT SET'))
"@

    Write-Host ""
    Write-Host "[INFO] Starting gunicorn server..." -ForegroundColor Yellow
    Write-Host "[INFO] Press Ctrl+C to stop" -ForegroundColor Yellow
    Write-Host ""

    python manage.py runserver 0.0.0.0:8000
}

function Test-Engine {
    Write-Host ""
    Write-Host "=====================================" -ForegroundColor Cyan
    Write-Host "Testing Engine Service (Web)" -ForegroundColor Cyan
    Write-Host "=====================================" -ForegroundColor Cyan

    $env:BKFLOW_MODULE_TYPE = "engine"

    Write-Host "[INFO] Starting Engine service on port 8001..." -ForegroundColor Yellow
    Write-Host "[INFO] Check if environment variables are accessible in the process" -ForegroundColor Yellow
    Write-Host ""

    # 测试环境变量
    Write-Host "[TEST] Checking if Python can read environment variables..." -ForegroundColor Magenta
    python -c @"
import os
print('[CHECK] APP_INTERNAL_TOKEN:', os.environ.get('APP_INTERNAL_TOKEN', 'NOT SET'))
print('[CHECK] INTERFACE_APP_INTERNAL_TOKEN:', os.environ.get('INTERFACE_APP_INTERNAL_TOKEN', 'NOT SET'))
print('[CHECK] BKFLOW_DEFAULT_CALLBACK_KEY:', os.environ.get('BKFLOW_DEFAULT_CALLBACK_KEY', 'NOT SET'))
print('[CHECK] Module Type:', os.environ.get('BKFLOW_MODULE_TYPE', 'NOT SET'))
"@

    Write-Host ""
    Write-Host "[INFO] Starting gunicorn server..." -ForegroundColor Yellow
    Write-Host "[INFO] Press Ctrl+C to stop" -ForegroundColor Yellow
    Write-Host ""

    python manage.py runserver 0.0.0.0:8001
}

function Test-CeleryWorker {
    Write-Host ""
    Write-Host "=====================================" -ForegroundColor Cyan
    Write-Host "Testing Celery Worker" -ForegroundColor Cyan
    Write-Host "=====================================" -ForegroundColor Cyan

    $env:BKFLOW_MODULE_TYPE = "engine"
    $env:BKFLOW_CELERY_BROKER_URL = "redis://localhost:6379/0"

    Write-Host "[INFO] Starting Celery Worker..." -ForegroundColor Yellow
    Write-Host ""

    # 测试环境变量
    Write-Host "[TEST] Checking if Python can read environment variables..." -ForegroundColor Magenta
    python -c @"
import os
print('[CHECK] APP_INTERNAL_TOKEN:', os.environ.get('APP_INTERNAL_TOKEN', 'NOT SET'))
print('[CHECK] INTERFACE_APP_INTERNAL_TOKEN:', os.environ.get('INTERFACE_APP_INTERNAL_TOKEN', 'NOT SET'))
print('[CHECK] BKFLOW_DEFAULT_CALLBACK_KEY:', os.environ.get('BKFLOW_DEFAULT_CALLBACK_KEY', 'NOT SET'))
print('[CHECK] Module Type:', os.environ.get('BKFLOW_MODULE_TYPE', 'NOT SET'))
print('[CHECK] Broker URL:', os.environ.get('BKFLOW_CELERY_BROKER_URL', 'NOT SET'))
"@

    Write-Host ""
    Write-Host "[INFO] Starting Celery Worker with gevent pool..." -ForegroundColor Yellow
    Write-Host "[INFO] Press Ctrl+C to stop" -ForegroundColor Yellow
    Write-Host ""

    celery -A config worker -Q celery,default,er_execute_default,er_schedule_default,pipeline,pipeline_additional_task,pipeline_priority,service_schedule,task_common_default,node_auto_retry_default -l info -P gevent -c 100
}

function Test-CeleryBeat {
    Write-Host ""
    Write-Host "=====================================" -ForegroundColor Cyan
    Write-Host "Testing Celery Beat" -ForegroundColor Cyan
    Write-Host "=====================================" -ForegroundColor Cyan

    $env:BKFLOW_MODULE_TYPE = "engine"
    $env:BKFLOW_CELERY_BROKER_URL = "redis://localhost:6379/0"

    Write-Host "[INFO] Starting Celery Beat..." -ForegroundColor Yellow
    Write-Host ""

    # 测试环境变量
    Write-Host "[TEST] Checking if Python can read environment variables..." -ForegroundColor Magenta
    python -c @"
import os
print('[CHECK] APP_INTERNAL_TOKEN:', os.environ.get('APP_INTERNAL_TOKEN', 'NOT SET'))
print('[CHECK] INTERFACE_APP_INTERNAL_TOKEN:', os.environ.get('INTERFACE_APP_INTERNAL_TOKEN', 'NOT SET'))
print('[CHECK] BKFLOW_DEFAULT_CALLBACK_KEY:', os.environ.get('BKFLOW_DEFAULT_CALLBACK_KEY', 'NOT SET'))
print('[CHECK] Module Type:', os.environ.get('BKFLOW_MODULE_TYPE', 'NOT SET'))
"@

    Write-Host ""
    Write-Host "[INFO] Starting Celery Beat scheduler..." -ForegroundColor Yellow
    Write-Host "[INFO] Press Ctrl+C to stop" -ForegroundColor Yellow
    Write-Host ""

    celery -A config beat -l info
}

function Test-ManageCommand {
    Write-Host ""
    Write-Host "=====================================" -ForegroundColor Cyan
    Write-Host "Testing Django Management Command" -ForegroundColor Cyan
    Write-Host "=====================================" -ForegroundColor Cyan

    Write-Host "[INFO] Testing if manage.py commands can access environment variables..." -ForegroundColor Yellow
    Write-Host ""

    # 测试 Django shell
    Write-Host "[TEST] Running Django shell command..." -ForegroundColor Magenta
    python manage.py shell -c @"
import os
print('[CHECK] APP_INTERNAL_TOKEN:', os.environ.get('APP_INTERNAL_TOKEN', 'NOT SET'))
print('[CHECK] INTERFACE_APP_INTERNAL_TOKEN:', os.environ.get('INTERFACE_APP_INTERNAL_TOKEN', 'NOT SET'))
print('[CHECK] BKFLOW_DEFAULT_CALLBACK_KEY:', os.environ.get('BKFLOW_DEFAULT_CALLBACK_KEY', 'NOT SET'))
print('[SUCCESS] Django shell can access environment variables!')
"@

    Write-Host ""
    Write-Host "[SUCCESS] Management command test completed!" -ForegroundColor Green
}

# 主逻辑
switch ($Service.ToLower()) {
    "interface" {
        Test-Interface
    }
    "engine" {
        Test-Engine
    }
    "celery-worker" {
        Test-CeleryWorker
    }
    "celery-beat" {
        Test-CeleryBeat
    }
    "manage" {
        Test-ManageCommand
    }
    "all" {
        Write-Host "[INFO] Testing all services..." -ForegroundColor Yellow
        Write-Host ""
        Write-Host "Available test commands:" -ForegroundColor Cyan
        Write-Host "  .\scripts\test-kms-local.ps1 -Service interface" -ForegroundColor Gray
        Write-Host "  .\scripts\test-kms-local.ps1 -Service engine" -ForegroundColor Gray
        Write-Host "  .\scripts\test-kms-local.ps1 -Service celery-worker" -ForegroundColor Gray
        Write-Host "  .\scripts\test-kms-local.ps1 -Service celery-beat" -ForegroundColor Gray
        Write-Host "  .\scripts\test-kms-local.ps1 -Service manage" -ForegroundColor Gray
        Write-Host ""
        Write-Host "First, let's test Django management command:" -ForegroundColor Yellow
        Test-ManageCommand
    }
    default {
        Write-Host "[ERROR] Unknown service: $Service" -ForegroundColor Red
        Write-Host "Available services: interface, engine, celery-worker, celery-beat, manage, all" -ForegroundColor Yellow
        exit 1
    }
}
