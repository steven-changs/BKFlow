# S4 测试说明

## 测试类型
**S4 - callback_procedure_expired**: callback 消息过期

## 场景描述
回调节点运行中，但 CallbackData 丢失。

## 与 S3 的区别
- **S3**: callback Schedule 丢失（轮询消息）
- **S4**: CallbackData 丢失（回调数据本身）

## 测试文件
- `create_s4_test_flow.py` - 创建测试流程

## 使用方法

```powershell
python "owner\需求\4、流程防卡\自动测试\S4\create_s4_test_flow.py"
```

## 关键状态
- Pause Node State = RUNNING
- CallbackData 表中无对应记录
- 节点等待回调但数据丢失

## 技术细节
CallbackData 表存储回调相关的数据，如果丢失则无法完成回调。
