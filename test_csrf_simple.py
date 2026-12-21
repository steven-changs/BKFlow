"""
简单验证 CSRF 配置文件内容
直接读取配置文件而不加载 Django
"""
import os
import re

def check_config_file(filepath, env_name):
    """检查配置文件中的 CSRF 设置"""
    print(f"\n{'='*60}")
    print(f"检查配置: {filepath}")
    print(f"环境: {env_name}")
    print('='*60)

    if not os.path.exists(filepath):
        print(f"✗ 文件不存在: {filepath}")
        return

    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    # 检查 CSRF_TRUSTED_ORIGINS
    if 'CSRF_TRUSTED_ORIGINS' in content:
        print("✓ 包含 CSRF_TRUSTED_ORIGINS 配置")

        # 提取配置内容
        match = re.search(r'CSRF_TRUSTED_ORIGINS\s*=\s*\[(.*?)\]', content, re.DOTALL)
        if match:
            origins = match.group(1)
            origins_list = re.findall(r'"([^"]+)"', origins)
            for origin in origins_list:
                print(f"  - {origin}")
    else:
        print("✗ 未找到 CSRF_TRUSTED_ORIGINS 配置")

    # 检查 ALLOWED_HOSTS
    if 'ALLOWED_HOSTS' in content:
        print("\n✓ 包含 ALLOWED_HOSTS 配置")

        match = re.search(r'ALLOWED_HOSTS\s*=\s*\[(.*?)\]', content, re.DOTALL)
        if match:
            hosts = match.group(1)
            hosts_list = re.findall(r'"([^"]+)"', hosts)
            for host in hosts_list:
                print(f"  - {host}")
    else:
        print("\n✗ 未找到 ALLOWED_HOSTS 配置")

    # 检查 CSRF_COOKIE_NAME
    if 'CSRF_COOKIE_NAME' in content:
        print("\n✓ 包含 CSRF_COOKIE_NAME 配置")

    return content

if __name__ == '__main__':
    base_path = r'D:\program\project\BAK1\BKFlow\config'

    configs = [
        ('dev.py', '开发环境'),
        ('stag.py', '预发布环境'),
        ('prod.py', '生产环境'),
    ]

    print("BKFlow CSRF 配置检查")
    print("="*60)

    for filename, env_name in configs:
        filepath = os.path.join(base_path, filename)
        check_config_file(filepath, env_name)

    print(f"\n{'='*60}")
    print("检查完成")
    print('='*60)
