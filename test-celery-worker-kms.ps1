# KMS Local Test - Celery Worker
Write-Host "==================================================" -ForegroundColor Cyan
Write-Host "KMS Local Test - Celery Worker" -ForegroundColor Cyan
Write-Host "==================================================" -ForegroundColor Cyan
Write-Host ""

# Activate virtual environment
Write-Host "[1/4] Activating virtual environment..." -ForegroundColor Yellow
& D:\program\env\bkflow_env\Scripts\Activate.ps1

# Set test environment variables
Write-Host "[2/4] Setting test environment variables..." -ForegroundColor Yellow
$env:BKPAAS_KMS_ENABLED = "false"
$env:APP_INTERNAL_TOKEN = "test_app_token_local_123456"
$env:INTERFACE_APP_INTERNAL_TOKEN = "test_interface_token_local_123456"
$env:BKFLOW_DEFAULT_CALLBACK_KEY = "test_callback_key_base64_encoded"
$env:PRIVATE_SECRET = "test_private_secret_key_local"
$env:BKFLOW_MODULE_TYPE = "engine"
$env:DJANGO_SETTINGS_MODULE = "config.dev"
$env:BKFLOW_CELERY_BROKER_URL = "redis://localhost:6379/0"

Write-Host "  OK BKPAAS_KMS_ENABLED = $env:BKPAAS_KMS_ENABLED" -ForegroundColor Green
Write-Host "  OK APP_INTERNAL_TOKEN = $env:APP_INTERNAL_TOKEN" -ForegroundColor Green
Write-Host "  OK BKFLOW_MODULE_TYPE = $env:BKFLOW_MODULE_TYPE" -ForegroundColor Green
Write-Host ""

# Load .env file
Write-Host "[3/4] Loading .env file..." -ForegroundColor Yellow
$envFile = ".env"
if (Test-Path $envFile) {
    Get-Content $envFile | ForEach-Object {
        $line = $_.Trim()
        if ($line -and !$line.StartsWith("#") -and $line.Contains("=")) {
            $parts = $line -split "=", 2
            $name = $parts[0].Trim()
            $value = $parts[1].Trim()
            if (!(Get-Item Env:$name -ErrorAction SilentlyContinue)) {
                Set-Item -Path Env:$name -Value $value
            }
        }
    }
    Write-Host "  OK .env file loaded" -ForegroundColor Green
}
Write-Host ""

# Start Celery Worker
Write-Host "[4/4] Starting Celery Worker..." -ForegroundColor Yellow
Write-Host ""
Write-Host "Watch for:" -ForegroundColor Cyan
Write-Host "  1. transport: redis://localhost:6379/0" -ForegroundColor White
Write-Host "  2. concurrency: 100 (gevent)" -ForegroundColor White
Write-Host "  3. All queues listed" -ForegroundColor White
Write-Host "  4. celery@xxx ready." -ForegroundColor White
Write-Host ""
Write-Host "Press Ctrl+C to stop" -ForegroundColor Yellow
Write-Host ""
Write-Host "==================================================" -ForegroundColor Cyan
Write-Host ""

celery -A config worker -Q celery,default,er_execute_default,er_schedule_default,pipeline,pipeline_additional_task,pipeline_priority,service_schedule,task_common_default,node_auto_retry_default -l info -P gevent -c 100
