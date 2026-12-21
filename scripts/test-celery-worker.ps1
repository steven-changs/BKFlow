# BKFlow Celery Worker Startup Script
# 使用新的 Python 3.11 虚拟环境
# 必须使用 gevent -c 100

Write-Host "====================================" -ForegroundColor Cyan
Write-Host "BKFlow Celery Worker" -ForegroundColor Cyan
Write-Host "====================================" -ForegroundColor Cyan
Write-Host ""

# 激活虚拟环境
$env:Path = "D:\program\env\bkflow_env_py311\Scripts;" + $env:Path

# 加载 .env 文件
if (Test-Path ".env") {
    Write-Host "[OK] Loading .env file" -ForegroundColor Green
    Get-Content .env | ForEach-Object {
        if ($_ -match '^\s*([^#][^=]+)=(.*)$') {
            $name = $matches[1].Trim()
            $value = $matches[2].Trim()
            [Environment]::SetEnvironmentVariable($name, $value, "Process")
        }
    }
} else {
    Write-Host "[ERROR] .env file not found" -ForegroundColor Red
    exit 1
}

# 设置模块类型
$env:BKFLOW_MODULE_TYPE = "engine"
$env:DJANGO_SETTINGS_MODULE = "config.dev"
$env:CELERY_BROKER_URL = "redis://localhost:6379/0"
$env:CELERY_RESULT_BACKEND = "redis://localhost:6379/1"

Write-Host "[OK] Module type: $env:BKFLOW_MODULE_TYPE" -ForegroundColor Green
Write-Host "[OK] Broker: $env:CELERY_BROKER_URL" -ForegroundColor Green
Write-Host ""

# 队列列表
$queues = "celery,default,er_execute_default,er_schedule_default,pipeline,pipeline_additional_task,pipeline_priority,service_schedule,task_common_default,node_auto_retry_default"

Write-Host "Starting Celery Worker..." -ForegroundColor Yellow
Write-Host "Pool: gevent | Concurrency: 100" -ForegroundColor Yellow
Write-Host "Queues: $queues" -ForegroundColor Yellow
Write-Host ""

# 启动 Celery Worker（必须使用 gevent -c 100）
# 捕获所有输出（包括 stderr）
celery -A config worker -Q $queues -l info -P gevent -c 100

# 如果执行到这里，说明 Celery 已退出
$exitCode = $LASTEXITCODE
Write-Host ""
Write-Host "[NOTICE] Celery Worker exited with code: $exitCode" -ForegroundColor Yellow
Write-Host ""
Write-Host "Press any key to close this window..." -ForegroundColor Yellow
Read-Host
