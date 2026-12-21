"""
测试 CSRF 配置是否正确加载
模拟容器环境验证 Django 设置
"""
import os
import sys

# 添加项目路径
sys.path.insert(0, os.path.dirname(__file__))

def test_config(config_module):
    """测试指定配置模块"""
    print(f"\n{'='*60}")
    print(f"测试配置: {config_module}")
    print('='*60)

    # 设置环境变量
    os.environ['DJANGO_SETTINGS_MODULE'] = config_module

    # 重新加载 Django
    import django
    from importlib import reload
    from django.conf import settings

    # 清除已加载的 settings
    if settings.configured:
        reload(django.conf)

    django.setup()

    # 检查关键配置
    print(f"\n✓ 配置模块: {settings.SETTINGS_MODULE}")

    # CSRF 配置
    if hasattr(settings, 'CSRF_TRUSTED_ORIGINS'):
        print(f"✓ CSRF_TRUSTED_ORIGINS: {settings.CSRF_TRUSTED_ORIGINS}")
    else:
        print("✗ CSRF_TRUSTED_ORIGINS: 未配置")

    # ALLOWED_HOSTS
    if hasattr(settings, 'ALLOWED_HOSTS'):
        print(f"✓ ALLOWED_HOSTS: {settings.ALLOWED_HOSTS}")
    else:
        print("✗ ALLOWED_HOSTS: 未配置")

    # Celery 配置
    if hasattr(settings, 'CELERY_BROKER_URL'):
        broker = settings.CELERY_BROKER_URL
        broker_type = 'RabbitMQ' if 'amqp' in broker else 'Redis' if 'redis' in broker else '未知'
        print(f"✓ CELERY_BROKER: {broker_type}")

    # 数据库
    if hasattr(settings, 'DATABASES'):
        print(f"✓ DATABASE: {settings.DATABASES['default']['ENGINE'].split('.')[-1]}")

    return settings

if __name__ == '__main__':
    configs = ['config.dev', 'config.stag', 'config.prod']

    for config in configs:
        try:
            test_config(config)
        except Exception as e:
            print(f"\n✗ 配置 {config} 加载失败: {e}")

    print(f"\n{'='*60}")
    print("验证完成")
    print('='*60)
