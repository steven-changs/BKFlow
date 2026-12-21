"""
Celery Beat 启动包装脚本
用于 PyCharm 运行配置
"""
import sys
import subprocess

if __name__ == "__main__":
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

    # 启动 Celery Beat
    print(f"Starting Celery Beat...")
    print(f"Command: {' '.join(args)}")
    print("-" * 80)

    try:
        # 直接运行，输出会显示在 PyCharm 控制台
        sys.exit(subprocess.call(args))
    except KeyboardInterrupt:
        print("\nCelery Beat stopped by user")
        sys.exit(0)
