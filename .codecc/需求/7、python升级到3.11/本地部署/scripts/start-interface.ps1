# BKFlow Interface Service Startup Script
# 使用新的 Python 3.11 虚拟环境

Write-Host "====================================" -ForegroundColor Cyan
Write-Host "BKFlow Interface Service" -ForegroundColor Cyan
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
$env:BKFLOW_MODULE_TYPE = "interface"
$env:DJANGO_SETTINGS_MODULE = "config.dev"

Write-Host "[OK] Module type: $env:BKFLOW_MODULE_TYPE" -ForegroundColor Green
Write-Host "[OK] Port: 8000" -ForegroundColor Green
Write-Host ""

# 启动 Interface 服务
Write-Host "Starting Interface service..." -ForegroundColor Yellow
D:\program\env\bkflow_env_py311\Scripts\python.exe manage.py runserver 0.0.0.0:8000
