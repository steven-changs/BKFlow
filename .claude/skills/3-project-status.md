---
skill: 3-project-status
description: 初步确认项目状态
---

# 3. 初步确认项目状态

## 技能目标
- 确认项目环境是否正常
- 检查依赖是否完整
- 验证配置文件是否正确

## 执行步骤

### 3.1 检查项目结构
```powershell
# 确认关键目录存在
Get-ChildItem -Directory | Select-Object Name

# 确认配置文件存在
Test-Path config/dev.py
Test-Path .env
Test-Path local_settings.py
```

### 3.2 检查 Python 环境
```powershell
# 激活虚拟环境
D:\program\env\bkflow_env\Scripts\Activate.ps1

# 验证 Python 版本
python --version  # 应该是 3.11.15

# 检查关键依赖
pip list | Select-String -Pattern "Django|celery|gevent|redis"
```

### 3.3 检查数据库状态
```powershell
# 测试 MySQL 连接
mysql -u bkflow -pbkflow123 bkflow -e "SELECT 1"

# 检查迁移状态
python manage.py showmigrations --list | Select-String -Pattern "\[ \]"
```

### 3.4 检查 Redis 状态
```powershell
# 测试 Redis 连接
redis-cli ping  # 应该返回 PONG
```

### 3.5 检查 Git 状态
```powershell
# 查看未提交的更改
git status

# 查看最近的提交
git log --oneline -5
```

### 3.6 读取项目记忆
确保已读取:
- `.claude/memory/MEMORY.md`
- `.claude/memory/bkflow-startup-guide.md`
- `.claude/memory/bkflow-technical-guide.md`
- `.claude/memory/bkflow-celery-worker-fix.md`

## 健康检查清单

- [ ] 虚拟环境可正常激活
- [ ] Python 版本正确 (3.11.15)
- [ ] 关键依赖已安装
- [ ] MySQL 可连接
- [ ] Redis 可连接
- [ ] 配置文件存在
- [ ] 无数据库迁移待执行
- [ ] Git 工作区状态已知

## 预期输出
- ✅ 项目环境健康
- ✅ 所有依赖就绪
- ✅ 可以开始开发

## 下一步
执行 `/4-read-requirement` 阅读开发需求
