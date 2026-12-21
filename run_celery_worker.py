"""
Celery Worker 启动包装脚本
用于 PyCharm 运行配置
"""
import sys
import subprocess

if __name__ == "__main__":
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

    # 启动 Celery Worker
    print(f"Starting Celery Worker...")
    print(f"Command: {' '.join(args)}")
    print("-" * 80)

    try:
        # 直接运行，输出会显示在 PyCharm 控制台
        sys.exit(subprocess.call(args))
    except KeyboardInterrupt:
        print("\nCelery Worker stopped by user")
        sys.exit(0)
