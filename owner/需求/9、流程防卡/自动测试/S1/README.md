# S1 测试说明

## 测试类型
**S1 - execute_dispatch_lost**: execute 消息丢失

## 场景描述
节点已完成（FINISHED），但后继节点的 execute Schedule 未创建，导致流程永久卡住。

## 检测条件（7个）
1. Process.dead = False
2. Process.asleep = True  
3. Root State = RUNNING
4. Node.type = ServiceActivity
5. Node State = FINISHED
6. archived_time > heartbeat
7. elapsed > 360s

## 测试文件

| 文件 | 说明 |
|------|------|
| `create_s1_test_flow.py` | 创建 S1 测试流程 |
| `fix_process_time.py` | 修复时间问题（如需要） |
| `S1_测试报告.md` | 完整测试报告 |

## 使用方法

### 1. 创建测试流程

```powershell
cd D:\program\project\BAK1\BKFLOW-KMS\BKFlow
python "owner\需求\4、流程防卡\自动测试\S1\create_s1_test_flow.py"
```

### 2. 查看结果

脚本会自动：
- 创建测试流程
- 构造 S1 状态
- 触发扫描
- 检查 DiagnosticCase

### 3. 预期输出

```
🎉 成功检测到 1 个 S1 案例!
  Case #X: 节点已完成，但后继节点的执行消息没有被消费
```

## 测试状态

✅ **测试成功** - 2026-10-18

- Process ID: 13
- Case ID: #4
- 置信度: 0.95
- 结论: S1 防卡检测功能正常工作

## 技术细节

### 创建的数据

```
流程结构:
开始节点 → 暂停节点 → 消息展示节点 → 结束节点
          (FINISHED)   (未创建State)
             ↑
           这里卡住
```

### 数据库记录

| 表 | 记录数 | 说明 |
|---|--------|------|
| Process | 1 | 流程实例 |
| Node | 4 | 4个节点定义 |
| State | 3 | Root + Start + Pause（故意不创建 Display） |
| DiagnosticCase | 1 | S1 检测结果 |

## 常见问题

### Q1: 条件 6 失败
**现象**: archived_time <= heartbeat

**原因**: Django 自动更新 last_heartbeat

**解决**: 运行 `fix_process_time.py`

### Q2: 未检测到 S1
**原因**: 
- Celery Beat 未运行
- 扫描未触发
- 某个条件不满足

**解决**: 
- 检查 Celery Beat
- 手动触发扫描
- 验证 7 个条件

## 参考文档

- 会话继承文档：已验证的成功案例
- 验证文档：标准运维的验证方法
- 代码：`pipeline/contrib/diagnostics/signature_scan.py`
