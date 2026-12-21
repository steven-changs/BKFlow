# 清理旧进程并重新启动所有服务
# 请手动执行以下步骤

Write-Host "============================================" -ForegroundColor Cyan
Write-Host "BKFlow 服务重启指南" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "步骤 1: 清理旧进程" -ForegroundColor Yellow
Write-Host "----------------------------------------" -ForegroundColor Gray
Write-Host "请在任务管理器中关闭所有 python.exe 进程"
Write-Host "或者执行: Get-Process python | Stop-Process -Force"
Write-Host ""

Write-Host "步骤 2: 停止占用端口的服务" -ForegroundColor Yellow
Write-Host "----------------------------------------" -ForegroundColor Gray
Write-Host "# 停止 8000 端口"
Write-Host 'Get-NetTCPConnection -LocalPort 8000 -State Listen -ErrorAction SilentlyContinue | ForEach-Object { Stop-Process -Id $_.OwningProcess -Force }'
Write-Host ""
Write-Host "# 停止 8001 端口"
Write-Host 'Get-NetTCPConnection -LocalPort 8001 -State Listen -ErrorAction SilentlyContinue | ForEach-Object { Stop-Process -Id $_.OwningProcess -Force }'
Write-Host ""
Write-Host "# 停止 9007 端口"
Write-Host 'Get-NetTCPConnection -LocalPort 9007 -State Listen -ErrorAction SilentlyContinue | ForEach-Object { Stop-Process -Id $_.OwningProcess -Force }'
Write-Host ""

Write-Host "步骤 3: 按顺序启动服务" -ForegroundColor Yellow
Write-Host "----------------------------------------" -ForegroundColor Gray
Write-Host ""
Write-Host "1. 启动 Interface (8000):" -ForegroundColor Green
Write-Host "   Start-Process powershell -ArgumentList ""-NoExit"", ""-Command"", ""cd D:\program\project\BAK1\BKFlow; .\scripts\start-interface.ps1"""
Write-Host ""
Write-Host "2. 启动 Engine (8001):" -ForegroundColor Green
Write-Host "   Start-Process powershell -ArgumentList ""-NoExit"", ""-Command"", ""cd D:\program\project\BAK1\BKFlow; .\scripts\start-engine.ps1"""
Write-Host ""
Write-Host "3. 启动 Celery Worker:" -ForegroundColor Green
Write-Host "   Start-Process powershell -ArgumentList ""-NoExit"", ""-Command"", ""cd D:\program\project\BAK1\BKFlow; .\scripts\test-celery-worker.ps1"""
Write-Host ""
Write-Host "4. 启动 Celery Beat:" -ForegroundColor Green
Write-Host "   Start-Process powershell -ArgumentList ""-NoExit"", ""-Command"", ""cd D:\program\project\BAK1\BKFlow; .\scripts\test-celery-beat.ps1"""
Write-Host ""
Write-Host "5. 启动 Frontend (9007):" -ForegroundColor Green
Write-Host "   Start-Process powershell -ArgumentList ""-NoExit"", ""-Command"", ""cd D:\program\project\BAK1\BKFlow; .\scripts\start-frontend.ps1"""
Write-Host ""

Write-Host "步骤 4: 验证服务状态" -ForegroundColor Yellow
Write-Host "----------------------------------------" -ForegroundColor Gray
Write-Host 'Get-NetTCPConnection -LocalPort 8000,8001,9007 -State Listen -ErrorAction SilentlyContinue | Select-Object LocalPort, State'
Write-Host ""

Write-Host "步骤 5: 测试访问" -ForegroundColor Yellow
Write-Host "----------------------------------------" -ForegroundColor Gray
Write-Host "前端: https://localhost:9007"
Write-Host "后端: http://localhost:8000"
Write-Host ""
