# -*- coding: utf-8 -*-
"""
流程防卡测试 - Redis 队列查看/删除工具

用于在本地真实复现消息丢失时，查看 er_execute_default / er_schedule_default
队列里的 Celery 消息，并按条件精确删除目标消息（模拟"丢消息"）。

用法示例：
    # 1. 列出所有 er_ 队列及其长度
    python redis_queue_tool.py

    # 2. 查看某个队列里的所有消息（只读，安全）
    python redis_queue_tool.py -q er_execute_default

    # 3. 按 root_pipeline_id 过滤（制造故障后确认自己的任务消息在不在）
    python redis_queue_tool.py -q er_execute_default --root-id <root_pipeline_id>

    # 4. 精确删除匹配的消息（模拟丢消息）
    python redis_queue_tool.py -q er_execute_default --root-id <root_pipeline_id> --delete

依赖：虚拟环境里的 redis 包（redis==4.6.0）。不依赖 Django 上下文。
"""

import argparse
import base64
import json
import sys

try:
    import redis
except ImportError as exc:  # pragma: no cover
    sys.stderr.write("缺少 redis 包，请先激活虚拟环境：D:\\program\\env\\bkflow_env_py311\\Scripts\\activate\n")
    raise SystemExit(1) from exc

# 本环境固定的 broker 配置（见 scripts/start-celery-worker.ps1）
DEFAULT_HOST = "localhost"
DEFAULT_PORT = 6379
DEFAULT_DB = 0

# 执行/调度队列；如需扩展可在此补充
ER_QUEUES = ("er_execute_default", "er_schedule_default")


def _ensure_utf8_stdout() -> None:
    """Windows 控制台默认 GBK，统一成 UTF-8，避免中文/特殊字符打印乱码。"""
    for stream in (sys.stdout, sys.stderr):
        if getattr(stream, "encoding", None) and stream.encoding.lower() not in ("utf-8", "utf8"):
            try:
                stream.reconfigure(encoding="utf-8")
            except Exception:
                pass


def _decode_body(raw: bytes | str):
    """从一条 Celery Redis 消息里解析出 (task_name, kwargs)。

    Celery 5.x + JSON serializer 的消息，body 是 base64 编码的 JSON 字符串；
    这里兼容 body 直接是 JSON 字符串、base64、以及 dict 三种情况，避免不同版本解析失败。
    """
    if isinstance(raw, bytes):
        try:
            raw = raw.decode("utf-8")
        except Exception:
            return None, None

    try:
        msg = json.loads(raw)
    except Exception:
        return None, None
    if not isinstance(msg, dict):
        return None, None

    task_name = None
    headers = msg.get("headers")
    if isinstance(headers, dict):
        task_name = headers.get("task")

    body = msg.get("body")
    kwargs = None

    if isinstance(body, str):
        # 情况 1：body 直接是 JSON 字符串
        try:
            body_obj = json.loads(body)
            if isinstance(body_obj, dict):
                kwargs = body_obj.get("kwargs")
        except Exception:
            pass
        # 情况 2：body 是 base64 编码
        if kwargs is None:
            try:
                decoded = base64.b64decode(body)
                body_obj = json.loads(decoded.decode("utf-8"))
                if isinstance(body_obj, dict):
                    kwargs = body_obj.get("kwargs")
            except Exception:
                pass
    elif isinstance(body, dict):
        # 情况 3：body 已经是 dict
        kwargs = body.get("kwargs")

    return task_name, kwargs


def _extract_key_fields(kwargs) -> dict:
    """从 kwargs 里提取测试关心的字段，缺失的填 None。"""
    if not isinstance(kwargs, dict):
        return {}
    return {
        "process_id": kwargs.get("process_id"),
        "node_id": kwargs.get("node_id"),
        "root_pipeline_id": kwargs.get("root_pipeline_id"),
        "parent_pipeline_id": kwargs.get("parent_pipeline_id"),
        "schedule_id": kwargs.get("schedule_id"),
        "callback_data_id": kwargs.get("callback_data_id"),
    }


def _match(kwargs: dict, filters: dict) -> bool:
    """按过滤条件匹配一条消息；条件值为 None 表示不过滤该字段。"""
    if not isinstance(kwargs, dict):
        return False
    for field, expected in filters.items():
        if expected is None:
            continue
        if str(kwargs.get(field)) != str(expected):
            return False
    return True


def list_queues(client) -> None:
    """列出所有 er_ 队列及长度。"""
    print("=" * 70)
    print("Redis 队列状态（broker = %s:%s/%s）" % (DEFAULT_HOST, DEFAULT_PORT, DEFAULT_DB))
    print("=" * 70)
    found = False
    for queue in ER_QUEUES:
        try:
            length = client.llen(queue)
        except Exception as exc:  # pragma: no cover
            print("  [%-24s] 读取失败: %s" % (queue, exc))
            continue
        found = True
        print("  [%-24s] 长度 = %d" % (queue, length))
    if not found:
        print("  没有发现 er_ 队列")
    print()


def _iter_messages(client, queue: str):
    """遍历队列消息，返回 (index, raw) 生成器；index 从队头(0)开始。"""
    length = client.llen(queue)
    for index in range(length):
        raw = client.lindex(queue, index)
        yield index, raw


def show_queue(client, queue: str, filters: dict) -> int:
    """展示队列消息，返回匹配条数。"""
    length = client.llen(queue)
    print("队列 [%s] 共 %d 条消息" % (queue, length))
    print("-" * 70)
    matched = 0
    for index, raw in _iter_messages(client, queue):
        task_name, kwargs = _decode_body(raw)
        fields = _extract_key_fields(kwargs)
        if not _match(fields, filters):
            continue
        matched += 1
        print("[%03d] task=%s" % (index, task_name or "?"))
        print("      process_id=%s  node_id=%s" % (fields.get("process_id"), fields.get("node_id")))
        print("      root_pipeline_id=%s" % fields.get("root_pipeline_id"))
        print("      schedule_id=%s  callback_data_id=%s" % (fields.get("schedule_id"), fields.get("callback_data_id")))
    print("-" * 70)
    print("匹配 %d 条（共 %d 条）" % (matched, length))
    return matched


def delete_queue(client, queue: str, filters: dict) -> int:
    """删除匹配的消息，返回删除条数。"""
    deleted = 0
    # 从队尾往队头删，避免删除后 index 漂移影响遍历
    length = client.llen(queue)
    for index in range(length - 1, -1, -1):
        raw = client.lindex(queue, index)
        _, kwargs = _decode_body(raw)
        fields = _extract_key_fields(kwargs)
        if not _match(fields, filters):
            continue
        # LREM count=1 精确删除第一条值等于 raw 的元素
        removed = client.lrem(queue, 1, raw)
        if removed:
            deleted += 1
            print("已删除 index=%d 的消息：root=%s node=%s" % (
                index, fields.get("root_pipeline_id"), fields.get("node_id")
            ))
    print("共删除 %d 条消息" % deleted)
    return deleted


def main() -> None:
    _ensure_utf8_stdout()
    parser = argparse.ArgumentParser(description="流程防卡测试 - Redis 队列查看/删除工具")
    parser.add_argument("-q", "--queue", help="队列名，如 er_execute_default 或 er_schedule_default")
    parser.add_argument("--list-queues", action="store_true", help="列出所有 er_ 队列及长度")
    parser.add_argument("--root-id", help="按 root_pipeline_id 过滤")
    parser.add_argument("--node-id", help="按 node_id 过滤")
    parser.add_argument("--process-id", help="按 process_id 过滤")
    parser.add_argument("--schedule-id", help="按 schedule_id 过滤")
    parser.add_argument("--delete", action="store_true", help="真正删除匹配的消息（默认只查看，不删除）")
    args = parser.parse_args()

    filters = {
        "root_pipeline_id": args.root_id,
        "node_id": args.node_id,
        "process_id": args.process_id,
        "schedule_id": args.schedule_id,
    }

    client = redis.Redis(host=DEFAULT_HOST, port=DEFAULT_PORT, db=DEFAULT_DB, decode_responses=False)

    if args.list_queues or (not args.queue and not any(filters.values())):
        list_queues(client)
        if not args.queue:
            return

    if not args.queue:
        parser.error("请用 -q 指定队列名（配合过滤或 --delete 使用）")

    if args.delete:
        if not any(filters.values()):
            parser.error("--delete 必须配合至少一个过滤条件（--root-id / --node-id / --process-id / --schedule-id），避免误删")
        delete_queue(client, args.queue, filters)
    else:
        show_queue(client, args.queue, filters)


if __name__ == "__main__":
    main()
