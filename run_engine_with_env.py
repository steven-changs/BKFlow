"""
Engine 服务启动脚本（使用 .env 文件）
启动端口：8001
"""
import sys
import subprocess
from env_loader import load_service_env

if __name__ == "__main__":
    # 加载环境变量
    load_service_env("engine")

    # 启动 Django 服务
    args = [
        sys.executable,  # 使用当前 Python 解释器
        "manage.py",
        "runserver",
        "0.0.0.0:8001"
    ]

    print("Starting Engine Service on port 8001...")
    print(f"Command: {' '.join(args)}")
    print("-" * 80)

    try:
        sys.exit(subprocess.call(args))
    except KeyboardInterrupt:
        print("\nEngine Service stopped by user")
        sys.exit(0)
