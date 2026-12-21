"""
流程防卡测试 - Mock HTTP 服务器

用于测试 HTTP 节点的轮询机制和 S2、S3 卡住检测

启动方式：
    python mock_http_server.py

接口说明：
    - GET  /api/task/start       - 启动任务，返回 task_id
    - GET  /api/task/status/:id  - 查询任务状态（模拟异步任务）
    - GET  /api/immediate        - 立即返回结果（不轮询）
"""

from flask import Flask, jsonify
import time
import uuid
from datetime import datetime

app = Flask(__name__)

# 存储模拟任务的状态
tasks = {}


@app.route('/api/task/start', methods=['GET', 'POST'])
def start_task():
    """
    启动一个异步任务

    返回示例：
    {
        "result": true,
        "task_id": "uuid-xxx",
        "message": "任务已启动"
    }
    """
    task_id = str(uuid.uuid4())
    tasks[task_id] = {
        'status': 'running',
        'start_time': time.time(),
        'duration': 120,  # 模拟任务需要 120 秒完成
        'progress': 0
    }

    return jsonify({
        'result': True,
        'task_id': task_id,
        'message': '任务已启动，请轮询查询状态'
    })


@app.route('/api/task/status/<task_id>', methods=['GET'])
def get_task_status(task_id):
    """
    查询任务状态（需要轮询）

    返回示例：
    {
        "result": true,
        "status": "running",  // running / success / failed
        "progress": 50,
        "data": {...}
    }
    """
    if task_id not in tasks:
        return jsonify({
            'result': False,
            'message': '任务不存在'
        }), 404

    task = tasks[task_id]
    elapsed = time.time() - task['start_time']
    progress = min(int((elapsed / task['duration']) * 100), 100)

    # 更新进度
    task['progress'] = progress

    # 任务完成
    if progress >= 100:
        task['status'] = 'success'
        return jsonify({
            'result': True,
            'status': 'success',
            'progress': 100,
            'data': {
                'task_id': task_id,
                'message': '任务执行成功',
                'output': '这是任务的输出结果'
            }
        })

    # 任务进行中
    return jsonify({
        'result': True,
        'status': 'running',
        'progress': progress,
        'message': f'任务执行中，进度 {progress}%'
    })


@app.route('/api/immediate', methods=['GET', 'POST'])
def immediate_response():
    """
    立即返回结果（不需要轮询）

    用于测试非轮询场景
    """
    return jsonify({
        'result': True,
        'message': '立即返回的结果',
        'data': {
            'timestamp': datetime.now().isoformat(),
            'value': 'success'
        }
    })


@app.route('/api/always_fail', methods=['GET', 'POST'])
def always_fail():
    """永远返回失败（用于测试失败场景）"""
    return jsonify({
        'result': False,
        'message': '模拟失败'
    }), 500


@app.route('/api/slow', methods=['GET', 'POST'])
def slow_response():
    """慢响应（用于测试超时）"""
    time.sleep(10)
    return jsonify({
        'result': True,
        'message': '慢速响应'
    })


@app.route('/health', methods=['GET'])
def health_check():
    """健康检查"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'tasks_count': len(tasks)
    })


if __name__ == '__main__':
    print("=" * 60)
    print("流程防卡测试 - Mock HTTP 服务器")
    print("=" * 60)
    print("\n接口列表：")
    print("  - http://127.0.0.1:5555/api/task/start       启动异步任务")
    print("  - http://127.0.0.1:5555/api/task/status/:id  查询任务状态")
    print("  - http://127.0.0.1:5555/api/immediate        立即返回")
    print("  - http://127.0.0.1:5555/api/always_fail      模拟失败")
    print("  - http://127.0.0.1:5555/api/slow             慢响应(10s)")
    print("  - http://127.0.0.1:5555/health               健康检查")
    print("\n服务启动中...")
    print("=" * 60)

    app.run(host='127.0.0.1', port=5555, debug=True)
