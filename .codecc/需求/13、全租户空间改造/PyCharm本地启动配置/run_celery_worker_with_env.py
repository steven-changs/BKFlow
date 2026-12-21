"""
Celery Worker 启动脚本（使用 .env 文件）
"""
import sys
import subprocess
from pathlib import Path
from env_loader import load_service_env

if __name__ == "__main__":
    # 加载环境变量
    load_service_env("celery_worker")

    # Celery Worker 命令
    celery_exe = r"D:\program\env\bkflow_env_py311\Scripts\celery.exe"

    # 参数
    args = [
        celery_exe,
        "-A", "config",
        "worker",
        "-Q", "celery,default,er_execute_default,er_schedule_default,pipeline,pipeline_additional_task,pipeline_priority,service_schedule,task_common_default,node_auto_retry_default",
        "-l", "info",
        "-P", "gevent",
        "-c", "100",
        "--without-gossip",
        "--without-mingle"
    ]

    print("Starting Celery Worker...")
    print(f"Pool: gevent | Concurrency: 100")
    print(f"Command: {' '.join(args)}")
    print("-" * 80)

    try:
        sys.exit(subprocess.call(args))
    except KeyboardInterrupt:
        print("\nCelery Worker stopped by user")
        sys.exit(0)
