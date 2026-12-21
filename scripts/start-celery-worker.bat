@echo off
echo ====================================
echo BKFlow Celery Worker
echo ====================================
echo.

set PATH=D:\program\env\bkflow_env_py311\Scripts;%PATH%

for /F "usebackq tokens=1,2 delims==" %%A in (".env") do (
    echo %%A | findstr /r "^[^#]" >nul
    if not errorlevel 1 set %%A=%%B
)

set BKFLOW_MODULE_TYPE=engine
set DJANGO_SETTINGS_MODULE=config.dev

echo [OK] Loading .env file
echo [OK] Module type: %BKFLOW_MODULE_TYPE%
echo [OK] Broker: %CELERY_BROKER_URL%
echo.

set QUEUES=celery,default,er_execute_default,er_schedule_default,pipeline,pipeline_additional_task,pipeline_priority,service_schedule,task_common_default,node_auto_retry_default

echo Starting Celery Worker...
echo Pool: gevent - Concurrency: 100
echo.

celery -A config worker -Q %QUEUES% -l info -P gevent -c 100
