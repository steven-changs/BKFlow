# Celery Worker Diagnostic Script
# 逐步检查所有依赖和配置

Write-Host "====================================" -ForegroundColor Cyan
Write-Host "Celery Worker Diagnostics" -ForegroundColor Cyan
Write-Host "====================================" -ForegroundColor Cyan
Write-Host ""

# 切换到项目目录
Set-Location "D:\program\project\BAK1\BKFlow"

# 1. 检查虚拟环境
Write-Host "[1/8] Checking Python environment..." -ForegroundColor Yellow
$env:Path = "D:\program\env\bkflow_env_py311\Scripts;" + $env:Path
$pythonVersion = & python --version 2>&1
Write-Host "  Python: $pythonVersion" -ForegroundColor Green

# 2. 检查 Celery 安装
Write-Host ""
Write-Host "[2/8] Checking Celery installation..." -ForegroundColor Yellow
try {
    $celeryVersion = & celery --version 2>&1
    Write-Host "  $celeryVersion" -ForegroundColor Green
} catch {
    Write-Host "  [ERROR] Celery not found" -ForegroundColor Red
    exit 1
}

# 3. 检查 gevent 安装
Write-Host ""
Write-Host "[3/8] Checking gevent installation..." -ForegroundColor Yellow
$geventCheck = & python -c "import gevent; print(f'gevent {gevent.__version__}')" 2>&1
if ($LASTEXITCODE -eq 0) {
    Write-Host "  $geventCheck" -ForegroundColor Green
} else {
    Write-Host "  [ERROR] gevent not installed or import failed" -ForegroundColor Red
    Write-Host "  $geventCheck" -ForegroundColor Red
}

# 4. 检查 Redis 连接
Write-Host ""
Write-Host "[4/8] Checking Redis connection..." -ForegroundColor Yellow
try {
    $redisTest = Test-NetConnection -ComputerName localhost -Port 6379 -WarningAction SilentlyContinue -InformationLevel Quiet
    if ($redisTest) {
        Write-Host "  [OK] Redis is running on port 6379" -ForegroundColor Green
    } else {
        Write-Host "  [ERROR] Cannot connect to Redis on port 6379" -ForegroundColor Red
    }
} catch {
    Write-Host "  [WARNING] Could not test connection" -ForegroundColor Yellow
}

# 5. 加载环境变量
Write-Host ""
Write-Host "[5/8] Loading environment variables..." -ForegroundColor Yellow
if (Test-Path ".env") {
    Write-Host "  [OK] .env file found" -ForegroundColor Green
    Get-Content .env | ForEach-Object {
        if ($_ -match '^\s*([^#][^=]+)=(.*)$') {
            $name = $matches[1].Trim()
            $value = $matches[2].Trim()
            [Environment]::SetEnvironmentVariable($name, $value, "Process")
        }
    }
} else {
    Write-Host "  [ERROR] .env file not found" -ForegroundColor Red
}

$env:BKFLOW_MODULE_TYPE = "engine"
$env:DJANGO_SETTINGS_MODULE = "config.dev"
$env:CELERY_BROKER_URL = "redis://localhost:6379/0"
$env:CELERY_RESULT_BACKEND = "redis://localhost:6379/1"

Write-Host "  MODULE_TYPE: $env:BKFLOW_MODULE_TYPE" -ForegroundColor Green
Write-Host "  DJANGO_SETTINGS: $env:DJANGO_SETTINGS_MODULE" -ForegroundColor Green
Write-Host "  BROKER_URL: $env:CELERY_BROKER_URL" -ForegroundColor Green

# 6. 检查 Django 配置
Write-Host ""
Write-Host "[6/8] Checking Django configuration..." -ForegroundColor Yellow
$djangoCheck = & python -c "import django; django.setup(); from django.conf import settings; print(f'Django {django.__version__}'); print(f'BROKER_URL: {settings.BROKER_URL}')" 2>&1
if ($LASTEXITCODE -eq 0) {
    Write-Host "  $djangoCheck" -ForegroundColor Green
} else {
    Write-Host "  [ERROR] Django configuration failed" -ForegroundColor Red
    Write-Host "  $djangoCheck" -ForegroundColor Red
}

# 7. 检查 Celery 配置
Write-Host ""
Write-Host "[7/8] Checking Celery app configuration..." -ForegroundColor Yellow
$celeryCheck = & python -c "from config import celery_app; print(f'Celery app: {celery_app}'); print(f'Broker: {celery_app.conf.broker_url}')" 2>&1
if ($LASTEXITCODE -eq 0) {
    Write-Host "  $celeryCheck" -ForegroundColor Green
} else {
    Write-Host "  [ERROR] Celery app configuration failed" -ForegroundColor Red
    Write-Host "  $celeryCheck" -ForegroundColor Red
}

# 8. 尝试启动 Celery Worker（dry run）
Write-Host ""
Write-Host "[8/8] Testing Celery Worker startup (5 seconds)..." -ForegroundColor Yellow
Write-Host "  This will start the worker for 5 seconds to check for errors" -ForegroundColor Gray
Write-Host ""

$queues = "celery,default,er_execute_default,er_schedule_default,pipeline,pipeline_additional_task,pipeline_priority,service_schedule,task_common_default,node_auto_retry_default"

# 启动 worker 并在 5 秒后终止
$job = Start-Job -ScriptBlock {
    param($path, $queues)
    Set-Location $path
    $env:Path = "D:\program\env\bkflow_env_py311\Scripts;" + $env:Path
    $env:BKFLOW_MODULE_TYPE = "engine"
    $env:DJANGO_SETTINGS_MODULE = "config.dev"
    $env:CELERY_BROKER_URL = "redis://localhost:6379/0"

    & celery -A config worker -Q $queues -l info -P gevent -c 100 2>&1
} -ArgumentList (Get-Location).Path, $queues

# 等待 5 秒
Start-Sleep -Seconds 5

# 停止任务
Stop-Job -Job $job
$output = Receive-Job -Job $job
Remove-Job -Job $job

Write-Host ""
Write-Host "Worker output (first 50 lines):" -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan
$output | Select-Object -First 50 | ForEach-Object { Write-Host $_ }

Write-Host ""
Write-Host "====================================" -ForegroundColor Cyan
Write-Host "Diagnostics Complete" -ForegroundColor Cyan
Write-Host "====================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Press any key to exit..." -ForegroundColor Yellow
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
