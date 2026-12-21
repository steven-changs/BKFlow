# Scripts Directory

> BKFlow 自动化脚本和工具集

---

## 📂 目录结构

```
scripts/
├── startup/          # 启动脚本
├── setup/            # 环境配置脚本
├── migration/        # 数据迁移脚本
├── celery/           # Celery 相关工具
├── config/           # 配置生成脚本
├── mock/             # Mock 工具
└── README.md         # 本文档
```

---

## 🎯 目录说明

### startup/ - 启动脚本
**用途**: 服务启动相关脚本

**建议内容**:
```
startup/
├── start-all.ps1              # 一键启动所有服务
├── start-interface.ps1        # 启动 Interface
├── start-engine.ps1           # 启动 Engine
├── start-frontend.ps1         # 启动 Frontend
├── start-celery-worker.ps1    # 启动 Celery Worker
├── start-celery-beat.ps1      # 启动 Celery Beat
└── stop-all.ps1               # 停止所有服务
```

**当前状态**: ✅ 已存在（位于项目根目录 `scripts/`）

**整合建议**: 这里可以存放脚本的文档说明，实际脚本保持在根目录 `scripts/`

---

### setup/ - 环境配置
**用途**: 环境初始化和配置脚本

**建议脚本**:
```
setup/
├── init-project.ps1           # 项目初始化
├── create-virtualenv.ps1      # 创建虚拟环境
├── install-dependencies.ps1   # 安装依赖
├── setup-database.ps1         # 数据库初始化
├── generate-local-settings.ps1 # 生成本地配置
└── check-environment.ps1      # 环境检查
```

**使用场景**:
- 新成员加入，快速搭建环境
- CI/CD 环境初始化
- 本地环境重置

**当前状态**: 📝 待补充

---

### migration/ - 数据迁移
**用途**: 数据库迁移和数据处理脚本

**建议脚本**:
```
migration/
├── migrate-to-python-3.11.ps1  # Python 升级迁移
├── backup-database.ps1          # 数据库备份
├── restore-database.ps1         # 数据库恢复
├── clean-old-data.ps1           # 清理过期数据
└── import-test-data.ps1         # 导入测试数据
```

**使用场景**:
- 版本升级时的数据迁移
- 定期数据清理
- 测试环境数据准备

**当前状态**: 📝 待补充

---

### celery/ - Celery 工具
**用途**: Celery 相关的诊断和管理工具

**建议脚本**:
```
celery/
├── check-worker-status.ps1     # 检查 Worker 状态
├── purge-queue.ps1             # 清空队列
├── inspect-tasks.ps1           # 查看任务
├── retry-failed-tasks.ps1      # 重试失败任务
└── monitor-celery.ps1          # Celery 监控
```

**使用场景**:
- Worker 故障排查
- 队列管理
- 任务监控

**当前状态**: 📝 待补充

---

### config/ - 配置生成
**用途**: 自动生成配置文件

**建议脚本**:
```
config/
├── generate-env-files.ps1      # 生成 .env 文件
├── generate-local-settings.ps1 # 生成 local_settings.py
├── update-config-from-template.ps1  # 从模板更新配置
└── validate-config.ps1         # 验证配置正确性
```

**使用场景**:
- 快速生成本地配置
- 配置模板更新
- 配置正确性检查

**当前状态**: 📝 待补充

---

### mock/ - Mock 工具
**用途**: 模拟外部服务和数据

**建议脚本**:
```
mock/
├── mock-bk-login.py            # 模拟蓝鲸登录
├── mock-kms-service.py         # 模拟 KMS 服务
├── generate-test-data.py       # 生成测试数据
└── mock-external-api.py        # 模拟外部 API
```

**使用场景**:
- 本地开发时模拟外部依赖
- 集成测试
- 压力测试数据准备

**当前状态**: ⚠️ 部分存在（`bkflow/contrib/kms_mock.py`）

---

## 📝 脚本编写规范

### PowerShell 脚本模板

```powershell
<#
.SYNOPSIS
    脚本简短描述

.DESCRIPTION
    脚本详细描述

.PARAMETER Param1
    参数1说明

.EXAMPLE
    .\script.ps1 -Param1 "value"
    示例说明

.NOTES
    作者: 
    日期: YYYY-MM-DD
    版本: 1.0
#>

[CmdletBinding()]
param(
    [Parameter(Mandatory=$false)]
    [string]$Param1 = "default"
)

# 脚本主体
Write-Host "Starting script..." -ForegroundColor Green

try {
    # 执行逻辑
    
    Write-Host "Script completed successfully" -ForegroundColor Green
}
catch {
    Write-Host "Error: $_" -ForegroundColor Red
    exit 1
}
```

### Python 脚本模板

```python
#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
脚本简短描述

详细描述

Usage:
    python script.py [options]

Examples:
    python script.py --param value

Author: 
Date: YYYY-MM-DD
Version: 1.0
"""

import argparse
import sys


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='脚本描述')
    parser.add_argument('--param', help='参数说明')
    args = parser.parse_args()
    
    try:
        # 执行逻辑
        print("Script completed successfully")
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
```

---

## 🔄 与项目脚本的关系

### 现有脚本位置
```
项目根目录/scripts/
├── start-interface.ps1
├── start-engine.ps1
├── start-frontend.ps1
├── test-celery-worker.ps1
├── test-celery-beat.ps1
├── start-all.ps1
├── stop-all.ps1
└── 其他脚本...
```

### 整合策略

**保持现状**:
- 启动脚本继续放在根目录 `scripts/`
- 便于快速访问和执行

**文档说明**:
- 在 `.codecc/scripts/` 创建文档
- 说明各脚本的用途和参数
- 链接到实际脚本位置

**新增脚本**:
- 工具类脚本可以放在 `.codecc/scripts/` 对应目录
- 常用脚本考虑移到根目录 `scripts/`

---

## 📚 脚本文档

### 启动脚本说明

详见 `_context/08-scripts.md`，包含：
- 服务启动命令
- 环境变量配置
- 端口检查
- 常见问题

**实际脚本位置**: `../../scripts/`

### 建议补充的脚本文档

#### setup/README.md
记录环境配置流程：
1. 系统要求
2. 依赖安装
3. 数据库配置
4. 本地配置生成

#### migration/README.md
记录数据迁移流程：
1. 备份策略
2. 迁移步骤
3. 回滚方案
4. 验证方法

#### celery/README.md
记录 Celery 管理：
1. Worker 状态检查
2. 队列管理
3. 任务监控
4. 故障排查

---

## 🚀 快速开始

### 创建新脚本

```bash
# 1. 确定脚本类型和位置
# 启动类 → 根目录 scripts/
# 工具类 → .codecc/scripts/ 对应目录

# 2. 创建脚本文件
cd .codecc/scripts/setup
touch init-project.ps1

# 3. 使用模板编写脚本
# 参考上面的模板

# 4. 测试脚本
.\init-project.ps1 -DryRun

# 5. 更新文档
# 在 _context/08-scripts.md 中添加说明
```

### 迁移现有脚本文档

```bash
# 1. 为每个目录创建 README
cd .codecc/scripts/startup
touch README.md

# 2. 记录脚本清单和用途
# 链接到根目录实际脚本

# 3. 补充使用示例和注意事项
```

---

## 📊 当前状态

**已有内容**:
- ✅ 根目录 `scripts/` - 启动脚本（7+个）
- ✅ `_context/08-scripts.md` - 脚本使用说明
- ✅ 部分 Mock 工具（`bkflow/contrib/kms_mock.py`）

**待补充内容**:
- [ ] setup/ - 环境配置脚本
- [ ] migration/ - 数据迁移脚本
- [ ] celery/ - Celery 工具脚本
- [ ] config/ - 配置生成脚本
- [ ] 各目录的 README 文档

**建议优先级**:
1. P1: 为现有启动脚本补充文档（startup/README.md）
2. P2: 创建环境配置脚本（setup/）
3. P3: 补充 Celery 工具脚本（celery/）

---

## 💡 最佳实践

### ✅ 应该做
- 脚本添加详细注释和帮助信息
- 提供 `-DryRun` 模式预览操作
- 错误处理和日志记录
- 幂等性设计（可重复执行）

### ❌ 不应该做
- 硬编码路径和配置
- 没有错误处理
- 缺少使用说明
- 修改后不更新文档

---

**快速导航**: [返回 .codecc](..) | [查看脚本说明](../_context/08-scripts.md) | [查看实际脚本](../../scripts/)
