# S3 测试说明

## 测试类型
**S3 - callback_dispatch_lost**: callback 轮询消息丢失

## 场景描述
等待回调节点（如暂停节点），callback Schedule 未创建。

## 节点类型
- 暂停节点 (pause_node)
- HTTP 回调节点
- 其他需要外部回调的节点

## 测试文件
- `create_s3_test_flow.py` - 创建测试流程

## 使用方法

```powershell
python "owner\需求\4、流程防卡\自动测试\S3\create_s3_test_flow.py"
```

## 关键状态
- Callback Node State = RUNNING（等待回调）
- callback Schedule 未创建
- 流程 asleep = True

## 与 S4 的区别
- **S3**: callback Schedule 丢失（轮询消息）
- **S4**: CallbackData 丢失（回调数据）
