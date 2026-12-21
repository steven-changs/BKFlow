#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
防卡功能完整测试 - 批量运行 S1-S6 所有测试
"""
import os
import sys
import subprocess
from datetime import datetime

project_root = r'D:\program\project\BAK1\BKFLOW-KMS\BKFlow'
sys.path.insert(0, project_root)

test_base = os.path.join(project_root, 'owner', '需求', '4、流程防卡', '自动测试')

# 测试配置
tests = [
    {
        'id': 'S1',
        'name': 'execute_dispatch_lost',
        'description': 'execute 消息丢失',
        'script': os.path.join(test_base, 'S1', 'create_s1_test_flow.py'),
        'status': '已验证成功'
    },
    {
        'id': 'S2',
        'name': 'schedule_dispatch_lost',
        'description': 'schedule 消息丢失',
        'script': os.path.join(test_base, 'S2', 'create_s2_test_flow.py'),
        'status': '待测试'
    },
    {
        'id': 'S3',
        'name': 'callback_dispatch_lost',
        'description': 'callback 轮询消息丢失',
        'script': os.path.join(test_base, 'S3', 'create_s3_test_flow.py'),
        'status': '待测试'
    },
    {
        'id': 'S4',
        'name': 'callback_procedure_expired',
        'description': 'callback 消息过期',
        'script': os.path.join(test_base, 'S4', 'create_s4_test_flow.py'),
        'status': '待测试'
    },
    {
        'id': 'S5',
        'name': 'subproc_dispatch_lost',
        'description': '子流程 execute 丢失',
        'script': os.path.join(test_base, 'S5', 'create_s5_test_flow.py'),
        'status': '待测试'
    },
    {
        'id': 'S6',
        'name': 'wake_dispatch_lost',
        'description': '唤醒消息丢失',
        'script': os.path.join(test_base, 'S6', 'create_s6_test_flow.py'),
        'status': '待测试'
    }
]

def run_test(test_info):
    """运行单个测试"""
    print()
    print("=" * 80)
    print(f"  测试 {test_info['id']}: {test_info['description']}")
    print("=" * 80)
    print()

    if not os.path.exists(test_info['script']):
        print(f"❌ 测试脚本不存在: {test_info['script']}")
        return {
            'success': False,
            'error': '脚本不存在'
        }

    try:
        # 使用虚拟环境的 Python 解释器
        python_exe = r'D:\program\env\bkflow_env\Scripts\python.exe'

        # 使用 subprocess 运行测试脚本
        result = subprocess.run(
            [python_exe, test_info['script']],
            capture_output=True,
            text=True,
            timeout=120,
            encoding='utf-8',
            errors='replace'
        )

        output = result.stdout
        error = result.stderr

        # 判断是否成功
        success = '成功检测到' in output or 'success' in output.lower()

        return {
            'success': success,
            'output': output,
            'error': error,
            'returncode': result.returncode
        }

    except subprocess.TimeoutExpired:
        return {
            'success': False,
            'error': '测试超时（>120秒）'
        }
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }

def main():
    print("=" * 80)
    print("  BKFlow 防卡功能完整测试")
    print("=" * 80)
    print()
    print(f"测试时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"测试项目: {len(tests)} 个")
    print()

    results = []

    for test_info in tests:
        result = run_test(test_info)
        results.append({
            'test': test_info,
            'result': result
        })

    # 生成测试报告
    print()
    print("=" * 80)
    print("  测试结果汇总")
    print("=" * 80)
    print()

    success_count = sum(1 for r in results if r['result']['success'])

    for item in results:
        test = item['test']
        result = item['result']

        status = "✅ 成功" if result['success'] else "❌ 失败"
        print(f"{test['id']} - {test['description']}: {status}")
        if not result['success'] and 'error' in result:
            print(f"     错误: {result['error']}")

    print()
    print(f"总计: {success_count}/{len(tests)} 通过")
    print()

    # 保存详细报告
    report_file = os.path.join(test_base, '完整测试报告.txt')
    with open(report_file, 'w', encoding='utf-8') as f:
        f.write("BKFlow 防卡功能完整测试报告\n")
        f.write("=" * 80 + "\n")
        f.write(f"\n测试时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"测试结果: {success_count}/{len(tests)} 通过\n\n")

        for item in results:
            test = item['test']
            result = item['result']

            f.write(f"\n{'=' * 80}\n")
            f.write(f"{test['id']} - {test['name']}\n")
            f.write(f"{'=' * 80}\n\n")
            f.write(f"描述: {test['description']}\n")
            f.write(f"状态: {'成功' if result['success'] else '失败'}\n\n")

            if 'output' in result:
                f.write("输出:\n")
                f.write(result['output'])
                f.write("\n\n")

            if not result['success'] and 'error' in result:
                f.write(f"错误: {result['error']}\n")

    print(f"详细报告已保存到: {report_file}")
    print()

    return success_count == len(tests)

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
