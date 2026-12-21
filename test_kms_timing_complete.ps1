# Complete KMS Decryption Timing Test
$env:Path = "D:\program\env\bkflow_env_py311\Scripts;" + $env:Path
Set-Location D:\program\project\BAK1\BKFlow

Get-Content .env | ForEach-Object {
    if ($_ -match '^\s*([^#][^=]+)=(.*)$') {
        $name = $matches[1].Trim()
        $value = $matches[2].Trim()
        [Environment]::SetEnvironmentVariable($name, $value, "Process")
    }
}

$env:LOCAL_KMS_TEST = "true"
$env:BKPAAS_KMS_ENABLED = "false"
$env:APP_INTERNAL_TOKEN = "test_token_12345[ENCRYPTED]"
$env:BKFLOW_DEFAULT_CALLBACK_KEY = "test_key_abcdef[ENCRYPTED]"
$env:INTERFACE_APP_INTERNAL_TOKEN = "test_interface_67890[ENCRYPTED]"
$env:BKFLOW_MODULE_TYPE = "interface"

Write-Host ""
Write-Host "==============================================================" -ForegroundColor Cyan
Write-Host "  BKFlow KMS Decryption Timing Complete Test" -ForegroundColor Cyan
Write-Host "==============================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Test Variables (Before Decryption):" -ForegroundColor Yellow
Write-Host "  APP_INTERNAL_TOKEN        = $env:APP_INTERNAL_TOKEN" -ForegroundColor Gray
Write-Host "  BKFLOW_DEFAULT_CALLBACK_KEY = $env:BKFLOW_DEFAULT_CALLBACK_KEY" -ForegroundColor Gray
Write-Host ""

Write-Host "Running manage.py check..." -ForegroundColor Yellow
Write-Host "==============================================================" -ForegroundColor DarkGray
$output = python manage.py check 2>&1 | Out-String
Write-Host $output -ForegroundColor DarkGray
Write-Host "==============================================================" -ForegroundColor DarkGray
Write-Host ""

Write-Host "Verification Results:" -ForegroundColor Yellow
Write-Host ""

if ($output -match '\[KMS MOCK\]') {
    Write-Host "  [PASS] KMS decryption code executed" -ForegroundColor Green
} else {
    Write-Host "  [FAIL] No KMS decryption log found" -ForegroundColor Red
}

if ($output -match 'test_token_12345\[ENCRYPTED\] .+ test_token_12345\[DECRYPTED\]') {
    Write-Host "  [PASS] APP_INTERNAL_TOKEN decrypted successfully" -ForegroundColor Green
} else {
    Write-Host "  [FAIL] APP_INTERNAL_TOKEN not decrypted" -ForegroundColor Red
}

if ($output -match 'test_key_abcdef\[ENCRYPTED\] .+ test_key_abcdef\[DECRYPTED\]') {
    Write-Host "  [PASS] BKFLOW_DEFAULT_CALLBACK_KEY decrypted successfully" -ForegroundColor Green
} else {
    Write-Host "  [FAIL] BKFLOW_DEFAULT_CALLBACK_KEY not decrypted" -ForegroundColor Red
}

Write-Host ""
Write-Host "==============================================================" -ForegroundColor Cyan
Write-Host "  Test Complete" -ForegroundColor Cyan
Write-Host "==============================================================" -ForegroundColor Cyan
