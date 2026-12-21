# BKFlow Celery Worker Startup Script (Verbose Version)
# 显示完整日志，保持窗口打开

Write-Host "====================================" -ForegroundColor Cyan
Write-Host "BKFlow Celery Worker (Verbose)" -ForegroundColor Cyan
Write-Host "====================================" -ForegroundColor Cyan
Write-Host ""

# 切换到项目目录
Set-Location "D:\program\project\BAK1\BKFlow"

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
    Read-Host "Press Enter to exit"
    exit 1
}

# 设置关键环境变量
$env:BKFLOW_MODULE_TYPE = "engine"
$env:DJANGO_SETTINGS_MODULE = "config.dev"
$env:CELERY_BROKER_URL = "redis://localhost:6379/0"
$env:CELERY_RESULT_BACKEND = "redis://localhost:6379/1"

# 显示配置
Write-Host "[OK] Module type: $env:BKFLOW_MODULE_TYPE" -ForegroundColor Green
Write-Host "[OK] Django settings: $env:DJANGO_SETTINGS_MODULE" -ForegroundColor Green
Write-Host "[OK] Broker: $env:CELERY_BROKER_URL" -ForegroundColor Green
Write-Host "[OK] Result backend: $env:CELERY_RESULT_BACKEND" -ForegroundColor Green
Write-Host ""

# 检查 Redis 连接
Write-Host "Checking Redis connection..." -ForegroundColor Yellow
try {
    $redisTest = Test-NetConnection -ComputerName localhost -Port 6379 -WarningAction SilentlyContinue
    if ($redisTest.TcpTestSucceeded) {
        Write-Host "[OK] Redis is running on port 6379" -ForegroundColor Green
    } else {
        Write-Host "[ERROR] Cannot connect to Redis on port 6379" -ForegroundColor Red
        Read-Host "Press Enter to exit"
        exit 1
    }
} catch {
    Write-Host "[WARNING] Could not test Redis connection" -ForegroundColor Yellow
}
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
Write-Host "Press Ctrl+C to stop the worker" -ForegroundColor Yellow
Write-Host "====================================" -ForegroundColor Cyan
Write-Host ""

# 启动 Celery Worker
# 使用 --without-gossip --without-mingle --without-heartbeat 减少启动时的复杂性
celery -A config worker -Q $queues -l info -P gevent -c 100 --without-gossip --without-mingle --without-heartbeat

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
