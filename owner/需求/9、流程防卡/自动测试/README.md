# BKFlow 防卡功能自动化测试总览

## 📋 项目概述

本目录包含 BKFlow 六种防卡类型（S1-S6）的完整自动化测试套件。

## 🎯 测试类型

| 类型 | stuck_type | 场景 | 状态 |
|------|-----------|------|------|
| S1 | execute_dispatch_lost | execute 消息丢失 | ✅ 已验证 |
| S2 | schedule_dispatch_lost | schedule 消息丢失 | 📝 已创建 |
| S3 | callback_dispatch_lost | callback 轮询消息丢失 | 📝 已创建 |
| S4 | callback_procedure_expired | callback 消息过期 | 📝 已创建 |
| S5 | subproc_dispatch_lost | 子流程 execute 丢失 | 📝 已创建 |
| S6 | wake_dispatch_lost | 唤醒消息丢失 | 📝 已创建 |

## 📁 目录结构

```
自动测试/
├── 运行所有测试.bat              # 一键运行所有测试
├── run_all_tests.py              # 批量测试脚本
├── 测试方案总览.md               # 测试方案说明
├── 完整测试报告.txt              # 自动生成的报告
│
├── S1/                           # S1 测试
│   ├── create_s1_test_flow.py   # 创建测试流程
│   ├── fix_process_time.py      # 修复时间问题
│   ├── README.md                 # 使用说明
│   └── S1_Created_Flow_Info.txt # 测试数据信息
│
├── S2/                           # S2 测试
│   ├── create_s2_test_flow.py
│   ├── README.md
│   └── S2_Created_Flow_Info.txt
│
├── S3/                           # S3 测试
│   ├── create_s3_test_flow.py
│   ├── README.md
│   └── S3_Created_Flow_Info.txt
│
├── S4/                           # S4 测试
│   ├── create_s4_test_flow.py
│   ├── README.md
│   └── S4_Created_Flow_Info.txt
│
├── S5/                           # S5 测试
│   ├── create_s5_test_flow.py
│   ├── README.md
│   └── S5_Created_Flow_Info.txt
│
└── S6/                           # S6 测试
    ├── create_s6_test_flow.py
    ├── README.md
    └── S6_Created_Flow_Info.txt
```

## 🚀 快速开始

### 方法 1: 一键运行所有测试（推荐）

双击运行：
```
运行所有测试.bat
```

或在 PowerShell 中：
```powershell
.\运行所有测试.bat
```

### 方法 2: 单独运行某个测试

```powershell
# 激活虚拟环境
D:\program\env\bkflow_env\Scripts\activate

# 运行特定测试
python "owner\需求\4、流程防卡\自动测试\S1\create_s1_test_flow.py"
```

### 方法 3: 使用 Python 脚本

```powershell
python "owner\需求\4、流程防卡\自动测试\run_all_tests.py"
```

## 📊 测试方法

### 数据库构造法

所有测试都采用**数据库构造法**：

1. 直接在数据库中创建测试数据
2. 构造满足检测条件的状态
3. 触发防卡扫描
4. 检查 DiagnosticCase

### 优势

- ✅ 100% 可控
- ✅ 不依赖前端
- ✅ 可重复执行
- ✅ 快速验证

## 📈 测试流程

```
1. 创建 Process (流程实例)
   ↓
2. 创建 Node (节点定义)
   ↓
3. 创建 State (节点状态)
   ↓
4. 构造特定的防卡场景
   ↓
5. 删除扫描游标
   ↓
6. 触发 signature_scan
   ↓
7. 检查 DiagnosticCase
   ↓
8. 生成测试报告
```

## ✅ 测试验证

### S1 已验证成功 ✅

- **测试时间**: 2026-10-18
- **Process ID**: 13
- **Case ID**: #4
- **置信度**: 0.95
- **结论**: S1 防卡检测功能正常工作

### S2-S6 待验证

这些测试脚本已创建，但需要实际运行验证。可能的情况：

1. **检测成功** ✅ - 表示该类型的防卡检测正常
2. **未检测到** ⚠️ - 可能需要调整检测条件或状态构造

## 🔍 检测逻辑差异

不同类型可能有不同的检测条件：

| 类型 | 关键差异 |
|------|---------|
| S1 | 节点 FINISHED，后继 execute 未创建 |
| S2 | 定时节点，schedule 未创建 |
| S3 | 回调节点 RUNNING，callback Schedule 未创建 |
| S4 | 回调节点 RUNNING，CallbackData 丢失 |
| S5 | 子流程完成，父流程未收到 ACK |
| S6 | 暂停恢复后，execute 未创建 |

## 📝 测试报告

运行测试后会生成：

1. **单个测试信息**: `SX_Created_Flow_Info.txt`
2. **完整测试报告**: `完整测试报告.txt`
3. **控制台输出**: 实时查看测试进度

## 🛠️ 故障排查

### 测试失败

如果某个测试失败：

1. 查看控制台输出
2. 检查错误信息
3. 确认检测条件是否满足
4. 查看对应的 README.md

### 未检测到案例

如果创建成功但未检测到：

1. 检查 Celery Beat 是否运行
2. 确认扫描配置已启用
3. 手动触发扫描
4. 检查代码中的检测逻辑

### 数据冲突

如果重复运行测试：

- 每次运行都会创建新的测试数据
- 不会影响已有数据
- 可以通过 Process ID 区分

## 🎓 技术要点

### 关键模型

```python
from pipeline.eri.models import Process, Node, State, CallbackData
from pipeline.contrib.diagnostics.models import DiagnosticCase, DiagnosticScanCursor
```

### 时间处理

```python
# 时间设置为 10 分钟前（满足 elapsed > 360s）
heartbeat_time = now - timedelta(minutes=10)
archived_time = heartbeat_time + timedelta(seconds=10)

# 关键：使用 update 避免 Django 自动更新 last_heartbeat
Process.objects.filter(id=process.id).update(last_heartbeat=heartbeat_time)
```

### 扫描触发

```python
# 删除游标强制重新扫描
DiagnosticScanCursor.objects.all().delete()

# 触发扫描
from pipeline.contrib.diagnostics.signature_scan import scan_signatures
result = scan_signatures()
```

## 📚 参考文档

### 项目文档

- **会话继承文档**: `部署配置/会话继承文档.md` - 已验证的成功案例 ⭐
- **验证文档**: 标准运维的验证方法（参考）
- **测试方案总览**: `测试方案总览.md` - 本目录的测试策略

### 部署相关 ⭐

- **代码改动说明**: `部署配置/代码改动说明.md` - **重要！部署前必读**
- **配置说明**: `部署配置/配置说明.md` - 完整部署指南
- **环境配置向导**: `部署配置/环境配置向导.py` - 自动配置工具

### 代码位置

- **检测逻辑**: `pipeline/contrib/diagnostics/signature_scan.py`
- **模型定义**: `pipeline/eri/models.py`
- **诊断模型**: `pipeline/contrib/diagnostics/models.py`

## ⚙️ 环境要求

- **Python**: 3.11+
- **虚拟环境**: D:\program\env\bkflow_env
- **Django**: 已配置
- **数据库**: MySQL (localhost:3306)
- **Redis**: localhost:6379

## 🎯 使用场景

### 功能验证

快速验证防卡检测功能是否正常：
```powershell
.\运行所有测试.bat
```

### 回归测试

代码更新后验证功能未退化：
```powershell
python run_all_tests.py
```

### 单项测试

针对特定类型进行测试：
```powershell
python S1\create_s1_test_flow.py
```

### CI/CD 集成

可以集成到自动化测试流程：
```yaml
- name: Run Anti-Stuck Tests
  run: python "owner\需求\4、流程防卡\自动测试\run_all_tests.py"
```

## 📞 支持

如有问题：

1. 查看对应类型的 README.md
2. 查看测试方案总览.md
3. 检查完整测试报告.txt
4. 查看会话继承文档

## 🎉 总结

本测试套件提供了完整的防卡功能自动化测试解决方案：

- ✅ 6 种防卡类型全覆盖
- ✅ 完全自动化，无需人工干预
- ✅ 数据库构造法，100% 可控
- ✅ 详细的测试报告
- ✅ 易于扩展和维护

**开始测试**: 运行 `运行所有测试.bat` 即可！
