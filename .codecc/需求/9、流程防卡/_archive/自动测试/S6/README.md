# S6 测试说明

## 测试类型
**S6 - wake_dispatch_lost**: 唤醒消息丢失

## 场景描述
流程被暂停后恢复，execute 未创建。

## 流程状态变化
```
1. 流程正常运行
2. 流程被暂停 (suspended=True)
3. 流程被恢复 (suspended=False)
4. 唤醒 execute 消息丢失
5. 流程卡住
```

## 测试文件
- `create_s6_test_flow.py` - 创建测试流程

## 使用方法

```powershell
python "owner\需求\4、流程防卡\自动测试\S6\create_s6_test_flow.py"
```

## 关键状态
- Process.suspended = False（已恢复）
- Node State = FINISHED
- execute Schedule 未创建

## 技术细节
流程恢复时需要发送唤醒消息，如果消息丢失，流程无法继续执行。
