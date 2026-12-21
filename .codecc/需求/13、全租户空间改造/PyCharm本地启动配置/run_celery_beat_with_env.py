"""
Celery Beat 启动脚本（使用 .env 文件）
"""
import sys
import subprocess
from pathlib import Path
from env_loader import load_service_env

if __name__ == "__main__":
    # 加载环境变量
    load_service_env("celery_beat")

    # Celery Beat 命令
    celery_exe = r"D:\program\env\bkflow_env_py311\Scripts\celery.exe"

    # 参数
    args = [
        celery_exe,
        "-A", "config",
        "beat",
        "-l", "info",
        "--scheduler", "django_celery_beat.schedulers:DatabaseScheduler"
    ]

    print("Starting Celery Beat...")
    print(f"Command: {' '.join(args)}")
    print("-" * 80)

    try:
        sys.exit(subprocess.call(args))
    except KeyboardInterrupt:
        print("\nCelery Beat stopped by user")
        sys.exit(0)
