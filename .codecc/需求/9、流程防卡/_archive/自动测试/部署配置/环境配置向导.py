#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
环境配置向导 - 自动配置测试系统以适应新环境
"""
import os
import sys
import shutil
from pathlib import Path

def get_input(prompt, default=None):
    """获取用户输入"""
    if default:
        prompt = f"{prompt} [{default}]: "
    else:
        prompt = f"{prompt}: "

    value = input(prompt).strip()
    return value if value else default

def validate_path(path, must_exist=True):
    """验证路径"""
    if not path:
        return False

    path_obj = Path(path)

    if must_exist:
        return path_obj.exists()
    return True

def main():
    print("=" * 80)
    print("  BKFlow 防卡测试系统 - 环境配置向导")
    print("=" * 80)
    print()
    print("本工具将帮助你配置测试系统以适应新环境")
    print()

    # 收集信息
    print("步骤 1: 收集环境信息")
    print("-" * 80)
    print()

    # 1. 项目根目录
    print("请输入 BKFlow 项目的根目录路径")
    print("（包含 manage.py 和 .env 文件的目录）")
    print("示例: C:\\Projects\\BKFlow 或 /home/user/bkflow")
    print()

    while True:
        project_root = get_input("项目根目录")
        if validate_path(project_root):
            # 检查是否包含 manage.py
            if Path(project_root).joinpath('manage.py').exists():
                print(f"✅ 验证成功: {project_root}")
                break
            else:
                print("❌ 该目录不包含 manage.py，请检查路径")
        else:
            print("❌ 路径不存在，请重新输入")

    print()

    # 2. 虚拟环境路径
    print("请输入虚拟环境的路径")
    print("（包含 Scripts 或 bin 目录的虚拟环境根目录）")
    print("示例: D:\\env\\bkflow_env 或 /home/user/venv")
    print()

    while True:
        venv_path = get_input("虚拟环境路径")
        if validate_path(venv_path):
            # 检查是否包含 Scripts 或 bin
            venv_obj = Path(venv_path)
            if venv_obj.joinpath('Scripts').exists() or venv_obj.joinpath('bin').exists():
                print(f"✅ 验证成功: {venv_path}")
                break
            else:
                print("❌ 该目录不是有效的虚拟环境，请检查路径")
        else:
            print("❌ 路径不存在，请重新输入")

    print()

    # 3. 测试目录
    print("请输入自动测试目录的完整路径")
    print("（就是当前这个配置向导所在的父目录）")
    auto_test_dir = str(Path(__file__).parent.parent.absolute())
    print(f"自动检测: {auto_test_dir}")
    print()

    test_dir = get_input("测试目录", auto_test_dir)
    test_dir = test_dir or auto_test_dir
    print(f"✅ 使用: {test_dir}")
    print()

    # 显示配置摘要
    print()
    print("=" * 80)
    print("  配置摘要")
    print("=" * 80)
    print()
    print(f"项目根目录: {project_root}")
    print(f"虚拟环境: {venv_path}")
    print(f"测试目录: {test_dir}")
    print()

    confirm = get_input("确认以上配置正确吗？(y/n)", "y")
    if confirm.lower() != 'y':
        print("已取消配置")
        return

    print()
    print("=" * 80)
    print("  开始生成配置文件")
    print("=" * 80)
    print()

    # 创建生成目录
    output_dir = Path(__file__).parent.joinpath('生成的脚本')
    output_dir.mkdir(exist_ok=True)

    # 生成配置报告
    report_file = Path(__file__).parent.joinpath('配置报告.txt')
    with open(report_file, 'w', encoding='utf-8') as f:
        f.write("BKFlow 防卡测试系统 - 配置报告\n")
        f.write("=" * 80 + "\n\n")
        f.write(f"配置时间: {os.popen('date /t').read().strip()} {os.popen('time /t').read().strip()}\n\n")
        f.write(f"项目根目录: {project_root}\n")
        f.write(f"虚拟环境: {venv_path}\n")
        f.write(f"测试目录: {test_dir}\n\n")
        f.write("生成的文件:\n")

    # 1. 生成批处理脚本
    print("1. 生成批处理脚本...")

    # 运行所有测试.bat
    bat_content = f'''@echo off
REM 防卡功能完整测试 - 自动配置版本
REM 生成时间: {os.popen('date /t').read().strip()}

echo ================================================================================
echo   BKFlow 防卡功能完整自动化测试
echo ================================================================================
echo.

REM 激活虚拟环境
call "{venv_path}\\Scripts\\activate.bat"

REM 切换到项目目录
cd /d "{project_root}"

echo 开始执行测试...
echo.

REM 运行主测试脚本
python "{test_dir}\\run_all_tests.py"

echo.
echo ================================================================================
echo   测试完成
echo ================================================================================
echo.
echo 查看详细报告: {test_dir}\\完整测试报告.txt
echo.

pause
'''

    bat_file = output_dir.joinpath('运行所有测试_已配置.bat')
    with open(bat_file, 'w', encoding='utf-8') as f:
        f.write(bat_content)

    print(f"   ✅ {bat_file.name}")

    # 快速测试.bat
    bat_quick = f'''@echo off
REM 快速测试 S2-S6 - 自动配置版本

echo ================================================================================
echo   开始运行 S2-S6 测试
echo ================================================================================
echo.

call "{venv_path}\\Scripts\\activate.bat"
cd /d "{project_root}"

echo [1/5] 运行 S2 测试...
python "{test_dir}\\S2\\create_s2_test_flow.py"
echo.

echo [2/5] 运行 S3 测试...
python "{test_dir}\\S3\\create_s3_test_flow.py"
echo.

echo [3/5] 运行 S4 测试...
python "{test_dir}\\S4\\create_s4_test_flow.py"
echo.

echo [4/5] 运行 S5 测试...
python "{test_dir}\\S5\\create_s5_test_flow.py"
echo.

echo [5/5] 运行 S6 测试...
python "{test_dir}\\S6\\create_s6_test_flow.py"
echo.

echo ================================================================================
echo   所有测试执行完成
echo ================================================================================
pause
'''

    bat_quick_file = output_dir.joinpath('快速测试_已配置.bat')
    with open(bat_quick_file, 'w', encoding='utf-8') as f:
        f.write(bat_quick)

    print(f"   ✅ {bat_quick_file.name}")

    # 2. 生成 Python 脚本配置
    print("2. 生成 Python 配置文件...")

    py_config = f'''# -*- coding: utf-8 -*-
"""
自动生成的配置文件
生成时间: {os.popen('date /t').read().strip()}
"""

# 项目配置
PROJECT_ROOT = r'{project_root}'
VENV_PATH = r'{venv_path}'
TEST_DIR = r'{test_dir}'

# 使用说明：
# 在测试脚本中导入此配置：
#   from 部署配置.生成的脚本.config import PROJECT_ROOT
#   project_root = PROJECT_ROOT
'''

    py_config_file = output_dir.joinpath('config.py')
    with open(py_config_file, 'w', encoding='utf-8') as f:
        f.write(py_config)

    print(f"   ✅ {py_config_file.name}")

    # 3. 生成使用说明
    print("3. 生成使用说明...")

    readme = f'''# 自动生成的配置文件使用说明

## 配置信息

- **项目根目录**: `{project_root}`
- **虚拟环境**: `{venv_path}`
- **测试目录**: `{test_dir}`

## 使用方法

### 方法 1: 使用生成的批处理脚本（推荐）

直接运行：
```
运行所有测试_已配置.bat      # 运行全部测试
快速测试_已配置.bat          # 只运行 S2-S6
```

### 方法 2: 手动替换原脚本

将生成的文件复制到测试目录根目录：
```
copy 运行所有测试_已配置.bat ..\\运行所有测试.bat
copy 快速测试_已配置.bat ..\\快速测试.bat
```

### 方法 3: 使用 Python 配置

在测试脚本中导入配置：
```python
from 部署配置.生成的脚本.config import PROJECT_ROOT
project_root = PROJECT_ROOT
```

## 验证

运行验证脚本检查配置：
```
cd ..\\部署配置
python 验证脚本.py
```

## 注意事项

1. 确保虚拟环境已激活
2. 确保数据库和 Redis 正在运行
3. 确保 .env 文件配置正确
'''

    readme_file = output_dir.joinpath('README.md')
    with open(readme_file, 'w', encoding='utf-8') as f:
        f.write(readme)

    print(f"   ✅ {readme_file.name}")

    # 更新配置报告
    with open(report_file, 'a', encoding='utf-8') as f:
        f.write(f"  - {bat_file.name}\n")
        f.write(f"  - {bat_quick_file.name}\n")
        f.write(f"  - {py_config_file.name}\n")
        f.write(f"  - {readme_file.name}\n")
        f.write("\n配置完成！\n")

    print()
    print("=" * 80)
    print("  配置完成")
    print("=" * 80)
    print()
    print(f"生成的文件保存在: {output_dir}")
    print()
    print("下一步:")
    print(f"1. 查看配置报告: {report_file}")
    print(f"2. 运行验证脚本: python 验证脚本.py")
    print(f"3. 使用生成的批处理脚本运行测试")
    print()
    print("或者将生成的批处理脚本复制到测试目录根目录：")
    print(f"   copy \"{output_dir}\\运行所有测试_已配置.bat\" \"..\\运行所有测试.bat\"")
    print()

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n已取消配置")
    except Exception as e:
        print(f"\n\n配置失败: {e}")
        import traceback
        traceback.print_exc()
