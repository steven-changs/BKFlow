#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
自动更新 PyCharm 配置文件，添加 BKFLOW_DEFAULT_CALLBACK_KEY 环境变量
"""
import os
import sys
from pathlib import Path

def update_xml_config(file_path):
    """更新单个 XML 配置文件"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # 检查是否已经包含 BKFLOW_DEFAULT_CALLBACK_KEY
        if 'BKFLOW_DEFAULT_CALLBACK_KEY' in content:
            print(f'⏭️  跳过（已存在）: {os.path.basename(file_path)}')
            return False

        # 在 APP_INTERNAL_TOKEN 之后插入新的环境变量
        search_str = '<env name="APP_INTERNAL_TOKEN" value="local-dev-token" />'
        insert_str = '''<env name="APP_INTERNAL_TOKEN" value="local-dev-token" />
      <env name="BKFLOW_DEFAULT_CALLBACK_KEY" value="jbSH1_3PFsM8WRZZpUXJPhlJuvuA44A7Ov0nPhFk5ZY=" />'''

        if search_str in content:
            new_content = content.replace(search_str, insert_str)

            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(new_content)

            print(f'✅ 已更新: {os.path.basename(file_path)}')
            return True
        else:
            print(f'⚠️  未找到插入点: {os.path.basename(file_path)}')
            return False

    except Exception as e:
        print(f'❌ 更新失败 {os.path.basename(file_path)}: {e}')
        return False

def main():
    """主函数"""
    # 配置文件目录
    config_dir = Path(__file__).parent / '.idea' / 'runConfigurations'

    if not config_dir.exists():
        print(f'❌ 配置目录不存在: {config_dir}')
        sys.exit(1)

    # 需要更新的配置文件（不包括 ENV 版本，它们使用脚本加载环境变量）
    config_files = [
        '1__Interface__8000_.xml',
        '2__Engine__8001_.xml',
        '3__Celery_Worker.xml',
        '4__Celery_Beat.xml',
    ]

    print('=' * 70)
    print('PyCharm 配置文件更新工具')
    print('=' * 70)
    print(f'配置目录: {config_dir}')
    print()

    updated_count = 0
    skipped_count = 0
    failed_count = 0

    for filename in config_files:
        file_path = config_dir / filename

        if not file_path.exists():
            print(f'⚠️  文件不存在: {filename}')
            failed_count += 1
            continue

        result = update_xml_config(file_path)
        if result:
            updated_count += 1
        elif 'BKFLOW_DEFAULT_CALLBACK_KEY' in file_path.read_text(encoding='utf-8'):
            skipped_count += 1
        else:
            failed_count += 1

    print()
    print('=' * 70)
    print(f'更新完成: ✅ {updated_count} 个更新, ⏭️  {skipped_count} 个跳过, ❌ {failed_count} 个失败')
    print('=' * 70)
    print()
    print('下一步:')
    print('1. 在 PyCharm 中重新加载配置（File > Reload All from Disk）')
    print('2. 重启服务')
    print('3. 测试 API 是否正常工作')
    print()

if __name__ == '__main__':
    main()
