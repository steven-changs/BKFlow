# S2 测试说明

## 测试类型
**S2 - schedule_dispatch_lost**: schedule 消息丢失

## 场景描述
定时节点到期，但 schedule Schedule 未创建，导致流程永久卡住。

## 与 S1 的区别
- **S1**: 普通节点完成后，execute 消息丢失
- **S2**: 定时节点到期后，schedule 消息丢失

## 测试文件
- `create_s2_test_flow.py` - 创建测试流程
- `S2_Created_Flow_Info.txt` - 测试数据信息

## 使用方法

```powershell
cd D:\program\project\BAK1\BKFLOW-KMS\BKFlow
python "owner\需求\4、流程防卡\自动测试\S2\create_s2_test_flow.py"
```

## 预期结果

如果检测逻辑正确：
```
✅ 检测到 1 个 S2 案例!
  Case #X: [S2 相关消息]
```

如果未检测到：
```
⚠️ 未检测到 S2 案例
说明: S2 的检测逻辑可能与 S1 不同
```

## 技术细节

### 定时节点
使用 `sleep_timer` 组件，配置定时时间。

### 关键状态
- Timer Node State = FINISHED
- 定时已到期
- schedule Schedule 未创建

## 注意事项
S2 的检测逻辑可能需要特定的定时节点标识，与 S1 的检测条件可能有差异。
