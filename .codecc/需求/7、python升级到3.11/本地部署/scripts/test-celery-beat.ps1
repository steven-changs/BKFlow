# BKFlow Celery Beat Startup Script
# 使用新的 Python 3.11 虚拟环境

Write-Host "====================================" -ForegroundColor Cyan
Write-Host "BKFlow Celery Beat" -ForegroundColor Cyan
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
$env:BKFLOW_CELERY_BROKER_URL = "redis://localhost:6379/0"

Write-Host "[OK] Module type: $env:BKFLOW_MODULE_TYPE" -ForegroundColor Green
Write-Host "[OK] Broker: $env:BKFLOW_CELERY_BROKER_URL" -ForegroundColor Green
Write-Host ""

Write-Host "Starting Celery Beat..." -ForegroundColor Yellow

# 启动 Celery Beat
D:\program\env\bkflow_env_py311\Scripts\celery.exe -A config beat -l info
