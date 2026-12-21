# BKFlow Frontend Service Startup Script

Write-Host "====================================" -ForegroundColor Cyan
Write-Host "BKFlow Frontend Service" -ForegroundColor Cyan
Write-Host "====================================" -ForegroundColor Cyan
Write-Host ""

# 切换到 frontend 目录
Set-Location frontend

Write-Host "[OK] Port: 9007" -ForegroundColor Green
Write-Host ""

Write-Host "Starting Frontend service..." -ForegroundColor Yellow

# 启动前端开发服务器
npm run dev
