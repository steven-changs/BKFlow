"""
通用环境变量加载器
从 .env.common 和服务特定的 .env 文件加载环境变量
"""
import os
from pathlib import Path


def load_env_file(env_file):
    """加载单个 .env 文件"""
    if not os.path.exists(env_file):
        print(f"[WARNING] {env_file} not found")
        return

    print(f"[OK] Loading {env_file}")
    with open(env_file, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            # 跳过空行和注释
            if not line or line.startswith('#'):
                continue

            # 解析 KEY=VALUE
            if '=' in line:
                key, value = line.split('=', 1)
                key = key.strip()
                value = value.strip()
                os.environ[key] = value


def load_service_env(service_name):
    """
    加载服务环境变量
    先加载 .env.common（通用配置），再加载服务特定配置
    服务特定配置会覆盖通用配置
    """
    project_root = Path(__file__).parent

    print("=" * 60)
    print(f"Loading environment for: {service_name}")
    print("=" * 60)

    # 1. 加载通用配置
    common_env = project_root / ".env.common"
    load_env_file(common_env)

    # 2. 加载服务特定配置（如果存在）
    service_env = project_root / f".env.{service_name}"
    if service_env.exists():
        load_env_file(service_env)

    print("-" * 60)
    print(f"[OK] Module Type: {os.environ.get('BKFLOW_MODULE_TYPE', 'NOT SET')}")
    print(f"[OK] Django Settings: {os.environ.get('DJANGO_SETTINGS_MODULE', 'NOT SET')}")
    print(f"[OK] Broker: {os.environ.get('CELERY_BROKER_URL', 'NOT SET')}")
    print("=" * 60)
    print()
