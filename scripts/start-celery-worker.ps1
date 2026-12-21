# BKFlow Celery Worker Startup Script
# 使用新的 Python 3.11 虚拟环境
# 必须使用 gevent -c 100

Write-Host "====================================" -ForegroundColor Cyan
Write-Host "BKFlow Celery Worker" -ForegroundColor Cyan
Write-Host "====================================" -ForegroundColor Cyan
Write-Host ""

# 激活虚拟环境 - 确保虚拟环境优先
$venvPath = "D:\program\env\bkflow_env_py311"
$env:Path = "$venvPath\Scripts;" + $env:Path
$env:VIRTUAL_ENV = $venvPath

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
Write-Host "[OK] Django settings: $env:DJANGO_SETTINGS_MODULE" -ForegroundColor Green
Write-Host "[OK] Broker: $env:CELERY_BROKER_URL" -ForegroundColor Green
Write-Host "[OK] Result backend: $env:CELERY_RESULT_BACKEND" -ForegroundColor Green
Write-Host ""

# 队列列表
$queues = "celery,default,er_execute_default,er_schedule_default,pipeline,pipeline_additional_task,pipeline_priority,service_schedule,task_common_default,node_auto_retry_default"

Write-Host "====================================" -ForegroundColor Cyan
Write-Host "Starting Celery Worker..." -ForegroundColor Cyan
Write-Host "====================================" -ForegroundColor Cyan
Write-Host "Pool: gevent" -ForegroundColor Yellow
Write-Host "Concurrency: 100" -ForegroundColor Yellow
Write-Host "Queues: $queues" -ForegroundColor Yellow
Write-Host ""
Write-Host "NOTE: Initialization may take 30-60 seconds" -ForegroundColor Gray
Write-Host "Wait for 'celery@... ready.' message" -ForegroundColor Gray
Write-Host "Press Ctrl+C to stop the worker" -ForegroundColor Yellow
Write-Host "====================================" -ForegroundColor Cyan
Write-Host ""

# 启动 Celery Worker（必须使用 gevent -c 100）
# 使用 --without-gossip --without-mingle 加快启动速度
# 直接调用虚拟环境中的 celery.exe 确保使用正确的 Python 版本
& "$venvPath\Scripts\celery.exe" -A config worker -Q $queues -l info -P gevent -c 100 --without-gossip --without-mingle

# 如果执行到这里，说明 Celery 已退出
$exitCode = $LASTEXITCODE
Write-Host ""
Write-Host "====================================" -ForegroundColor Cyan
Write-Host "[NOTICE] Celery Worker has stopped" -ForegroundColor Yellow
Write-Host "Exit code: $exitCode" -ForegroundColor $(if($exitCode -eq 0){"Green"}else{"Red"})
Write-Host "====================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Press any key to close this window..." -ForegroundColor Yellow
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
