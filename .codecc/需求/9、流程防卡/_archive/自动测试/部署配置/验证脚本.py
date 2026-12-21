#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
环境验证脚本 - 检查测试系统运行环境
"""
import os
import sys
from pathlib import Path

def check_item(name, check_func, fix_hint=""):
    """检查单项"""
    print(f"\n检查: {name}")
    try:
        result, message = check_func()
        if result:
            print(f"  ✅ {message}")
            return True
        else:
            print(f"  ❌ {message}")
            if fix_hint:
                print(f"  💡 解决方法: {fix_hint}")
            return False
    except Exception as e:
        print(f"  ❌ 检查失败: {e}")
        return False

def check_python_version():
    """检查 Python 版本"""
    version = sys.version_info
    if version >= (3, 11):
        return True, f"Python {version.major}.{version.minor}.{version.micro}"
    else:
        return False, f"Python {version.major}.{version.minor}.{version.micro} (建议 3.11+)"

def check_project_root():
    """检查项目根目录"""
    # 尝试多种方法找到项目根目录
    current = Path(__file__).parent.parent.parent.parent.parent.parent

    if current.joinpath('manage.py').exists():
        return True, f"找到项目: {current}"

    return False, "未找到项目根目录（manage.py 不存在）"

def check_env_file():
    """检查 .env 文件"""
    current = Path(__file__).parent.parent.parent.parent.parent.parent
    env_file = current.joinpath('.env')

    if env_file.exists():
        return True, f".env 文件存在"

    return False, ".env 文件不存在"

def check_django():
    """检查 Django"""
    try:
        import django
        return True, f"Django {django.VERSION[0]}.{django.VERSION[1]}.{django.VERSION[2]}"
    except ImportError:
        return False, "Django 未安装"

def check_mysql_config():
    """检查 MySQL 配置"""
    try:
        current = Path(__file__).parent.parent.parent.parent.parent.parent
        env_file = current.joinpath('.env')

        if not env_file.exists():
            return False, ".env 文件不存在"

        with open(env_file, 'r', encoding='utf-8') as f:
            content = f.read()
            has_mysql = 'MYSQL_NAME' in content

        if has_mysql:
            return True, "MySQL 配置存在"
        else:
            return False, "MySQL 配置缺失"

    except Exception as e:
        return False, f"无法读取配置: {e}"

def check_django_setup():
    """检查 Django 是否可以初始化"""
    try:
        # 设置环境
        current = Path(__file__).parent.parent.parent.parent.parent.parent
        sys.path.insert(0, str(current))

        env_file = current.joinpath('.env')
        if env_file.exists():
            with open(env_file, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#') and '=' in line:
                        k, v = line.split('=', 1)
                        os.environ.setdefault(k.strip(), v.strip())

        os.environ['DJANGO_SETTINGS_MODULE'] = 'config.dev'
        os.environ['BKFLOW_MODULE_TYPE'] = 'engine'

        import django
        django.setup()

        return True, "Django 初始化成功"

    except Exception as e:
        return False, f"Django 初始化失败: {e}"

def check_database_connection():
    """检查数据库连接"""
    try:
        from django.db import connection
        connection.ensure_connection()
        return True, "数据库连接成功"
    except Exception as e:
        return False, f"数据库连接失败: {e}"

def check_required_models():
    """检查必需的模型"""
    try:
        from pipeline.eri.models import Process, Node, State
        from pipeline.contrib.diagnostics.models import DiagnosticCase
        return True, "所有必需模型可用"
    except Exception as e:
        return False, f"模型导入失败: {e}"

def main():
    print("=" * 80)
    print("  BKFlow 防卡测试系统 - 环境验证")
    print("=" * 80)

    results = []

    # 基础检查
    print("\n" + "=" * 80)
    print("基础环境")
    print("=" * 80)

    results.append(check_item(
        "Python 版本",
        check_python_version,
        "安装 Python 3.11 或更高版本"
    ))

    results.append(check_item(
        "项目根目录",
        check_project_root,
        "确认测试目录在正确的项目中"
    ))

    results.append(check_item(
        ".env 配置文件",
        check_env_file,
        "在项目根目录创建 .env 文件"
    ))

    # Django 检查
    print("\n" + "=" * 80)
    print("Django 环境")
    print("=" * 80)

    results.append(check_item(
        "Django 包",
        check_django,
        "pip install django"
    ))

    results.append(check_item(
        "MySQL 配置",
        check_mysql_config,
        "在 .env 中配置 MYSQL_* 变量"
    ))

    results.append(check_item(
        "Django 初始化",
        check_django_setup,
        "检查 DJANGO_SETTINGS_MODULE 和数据库配置"
    ))

    # 数据库检查
    print("\n" + "=" * 80)
    print("数据库连接")
    print("=" * 80)

    results.append(check_item(
        "数据库连接",
        check_database_connection,
        "确保 MySQL 服务运行，检查 .env 中的数据库配置"
    ))

    results.append(check_item(
        "必需模型",
        check_required_models,
        "运行 python manage.py migrate"
    ))

    # 总结
    print("\n" + "=" * 80)
    print("验证结果")
    print("=" * 80)

    passed = sum(results)
    total = len(results)

    print(f"\n通过: {passed}/{total}")

    if passed == total:
        print("\n✅ 所有检查通过！环境配置正确，可以运行测试。")
        print("\n下一步:")
        print("  1. 运行单个测试: python S1\\create_s1_test_flow.py")
        print("  2. 运行全部测试: .\\运行所有测试.bat")
    else:
        print("\n⚠️  部分检查未通过，请根据上述提示修复问题。")
        print("\n常见问题:")
        print("  - 虚拟环境未激活: 运行 activate.bat")
        print("  - 数据库未启动: 启动 MySQL 服务")
        print("  - 配置文件错误: 检查 .env 文件")

    print()

    return passed == total

if __name__ == '__main__':
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n验证已取消")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n验证失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
