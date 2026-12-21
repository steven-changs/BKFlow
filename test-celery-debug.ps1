# Debug Celery Worker Startup

cd D:\program\project\BAK1\BKFlow

# 设置环境
$env:Path = "D:\program\env\bkflow_env_py311\Scripts;" + $env:Path

# 加载 .env
if (Test-Path ".env") {
    Get-Content .env | ForEach-Object {
        if ($_ -match '^\s*([^#][^=]+)=(.*)$') {
            $name = $matches[1].Trim()
            $value = $matches[2].Trim()
            [Environment]::SetEnvironmentVariable($name, $value, "Process")
        }
    }
}

$env:BKFLOW_MODULE_TYPE = "engine"
$env:DJANGO_SETTINGS_MODULE = "config.dev"
$env:CELERY_BROKER_URL = "redis://localhost:6379/0"
$env:CELERY_RESULT_BACKEND = "redis://localhost:6379/1"

Write-Host "尝试启动 Celery Worker..." -ForegroundColor Cyan
Write-Host ""

$queues = "celery,default,er_execute_default,er_schedule_default,pipeline,pipeline_additional_task,pipeline_priority,service_schedule,task_common_default,node_auto_retry_default"

# 捕获所有输出到文件
$outputFile = "celery-worker-debug.log"
D:\program\env\bkflow_env_py311\Scripts\celery.exe -A config worker -Q $queues -l info -P gevent -c 100 *>&1 | Tee-Object -FilePath $outputFile

$exitCode = $LASTEXITCODE

Write-Host ""
Write-Host "退出码: $exitCode" -ForegroundColor $(if($exitCode -eq 0){"Green"}else{"Red"})
Write-Host "完整日志已保存到: $outputFile" -ForegroundColor Yellow
Write-Host ""
Read-Host "按回车键关闭"
