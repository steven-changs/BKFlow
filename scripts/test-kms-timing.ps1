# BKFlow KMS Test Script
param([string]$Service = "interface")

Write-Host "=====================================" -ForegroundColor Cyan
Write-Host "BKFlow KMS Decryption Timing Test" -ForegroundColor Cyan
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host ""

$ProjectRoot = "D:\program\project\BAK1\BKFlow"
$VenvPath = "D:\program\env\bkflow_env_py311"

$env:Path = "$VenvPath\Scripts;" + $env:Path
Set-Location $ProjectRoot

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
    Write-Host "[WARNING] .env file not found" -ForegroundColor Yellow
}

$env:LOCAL_KMS_TEST = "true"
$env:BKPAAS_KMS_ENABLED = "false"
$env:APP_INTERNAL_TOKEN = "test_app_token_12345[ENCRYPTED]"
$env:INTERFACE_APP_INTERNAL_TOKEN = "test_interface_token_67890[ENCRYPTED]"
$env:BKFLOW_DEFAULT_CALLBACK_KEY = "test_callback_key_abcdef[ENCRYPTED]"

if (-not $env:BKPAAS_DOMAIN) { $env:BKPAAS_DOMAIN = "localhost" }
if (-not $env:BKPAAS_BK_DOMAIN) { $env:BKPAAS_BK_DOMAIN = "localhost" }
if (-not $env:BK_APIGW_NETLOC_PATTERN) { $env:BK_APIGW_NETLOC_PATTERN = "^(?P<api_name>[\w-]+)\.{hostname}" }

$env:DJANGO_SETTINGS_MODULE = "config.dev"

Write-Host "Test environment variables set:" -ForegroundColor Yellow
Write-Host "  LOCAL_KMS_TEST = $env:LOCAL_KMS_TEST" -ForegroundColor Gray
Write-Host "  APP_INTERNAL_TOKEN = $env:APP_INTERNAL_TOKEN" -ForegroundColor Gray
Write-Host ""

switch ($Service.ToLower()) {
    "interface" {
        Write-Host "Starting Interface service..." -ForegroundColor Yellow
        $env:BKFLOW_MODULE_TYPE = "interface"
        python manage.py runserver 0.0.0.0:8000
    }
    "engine" {
        Write-Host "Starting Engine service..." -ForegroundColor Yellow
        $env:BKFLOW_MODULE_TYPE = "engine"
        python manage.py runserver 0.0.0.0:8001
    }
    "celery-worker" {
        Write-Host "Starting Celery Worker..." -ForegroundColor Yellow
        $env:BKFLOW_MODULE_TYPE = "engine"
        $env:BKFLOW_CELERY_BROKER_URL = "redis://localhost:6379/0"
        celery -A config worker -Q celery,default -l info -P gevent -c 100
    }
    default {
        Write-Host "[ERROR] Unknown service: $Service" -ForegroundColor Red
        exit 1
    }
}
