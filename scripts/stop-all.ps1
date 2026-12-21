# Stop all BKFlow services
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host "Stopping All BKFlow Services" -ForegroundColor Cyan
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host ""

# Stop Interface (8000)
Write-Host "Stopping Interface (8000)..." -ForegroundColor Yellow
$interface = Get-NetTCPConnection -LocalPort 8000 -State Listen -ErrorAction SilentlyContinue
if ($interface) {
    Stop-Process -Id $interface.OwningProcess -Force -ErrorAction SilentlyContinue
    Write-Host "  [OK] Interface stopped" -ForegroundColor Green
} else {
    Write-Host "  [INFO] Interface not running" -ForegroundColor Gray
}

# Stop Engine (8001)
Write-Host "Stopping Engine (8001)..." -ForegroundColor Yellow
$engine = Get-NetTCPConnection -LocalPort 8001 -State Listen -ErrorAction SilentlyContinue
if ($engine) {
    Stop-Process -Id $engine.OwningProcess -Force -ErrorAction SilentlyContinue
    Write-Host "  [OK] Engine stopped" -ForegroundColor Green
} else {
    Write-Host "  [INFO] Engine not running" -ForegroundColor Gray
}

# Stop Frontend (9007)
Write-Host "Stopping Frontend (9007)..." -ForegroundColor Yellow
$frontend = Get-NetTCPConnection -LocalPort 9007 -State Listen -ErrorAction SilentlyContinue
if ($frontend) {
    Stop-Process -Id $frontend.OwningProcess -Force -ErrorAction SilentlyContinue
    Write-Host "  [OK] Frontend stopped" -ForegroundColor Green
} else {
    Write-Host "  [INFO] Frontend not running" -ForegroundColor Gray
}

# Stop Celery processes
Write-Host "Stopping Celery processes..." -ForegroundColor Yellow
$celeryProcesses = Get-Process | Where-Object {$_.ProcessName -like "*celery*"}
if ($celeryProcesses) {
    $celeryProcesses | ForEach-Object {
        Stop-Process -Id $_.Id -Force -ErrorAction SilentlyContinue
    }
    Write-Host "  [OK] Celery processes stopped" -ForegroundColor Green
} else {
    Write-Host "  [INFO] No Celery processes running" -ForegroundColor Gray
}

Write-Host ""
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host "All Services Stopped" -ForegroundColor Cyan
Write-Host "=====================================" -ForegroundColor Cyan
