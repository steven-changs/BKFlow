# S5 测试说明

## 测试类型
**S5 - subproc_dispatch_lost**: 子流程 execute 丢失

## 场景描述
子流程完成，父流程的 execute 未创建。

## 流程结构
```
父流程: 开始 → 子流程节点 → 展示 → 结束
                  ↓
子流程:        开始 → 任务 → 结束 (已完成)
                            ↑
                    但父流程未收到通知
```

## 测试文件
- `create_s5_test_flow.py` - 创建测试流程

## 使用方法

```powershell
python "owner\需求\4、流程防卡\自动测试\S5\create_s5_test_flow.py"
```

## 关键状态
- 父流程: subprocess_node (RUNNING)
- 子流程: child_root (FINISHED, dead=True)
- 父流程 need_ack = 1（等待子流程 ACK）
- 父流程 ack_num = 0（未收到 ACK）

## 技术细节
子流程完成后应该发送 ACK 给父流程，如果消息丢失，父流程永远等待。
