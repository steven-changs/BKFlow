# BKFlow 常用命令和脚本

> 启动脚本、数据库迁移、调试命令等

---

## 🚀 服务启动

### 使用 /startup Skill（推荐）

```bash
# 查看服务状态
/startup status

# 启动所有服务（会打开 5 个独立窗口）
/startup all

# 启动单个服务
/startup interface
/startup engine
/startup frontend
/startup celery-worker
/startup celery-beat

# 停止服务
/startup stop celery-worker
/startup close              # 关闭所有服务
```

**优点**:
- ✅ 自动打开独立窗口
- ✅ 实时查看日志
- ✅ 自动按正确顺序启动
- ✅ 窗口保持打开，方便调试

**详细文档**: [服务启动操作手册](../.claude/memory/bkflow-startup-guide.md)

---

### 手动启动脚本

```powershell
# 在项目根目录执行

# 启动 Interface 服务（后端 API）
.\scripts\start-interface.ps1

# 启动 Engine 服务（流程引擎）
.\scripts\start-engine.ps1

# 启动 Frontend 服务（前端）
.\scripts\start-frontend.ps1

# 启动 Celery Worker（异步任务）
.\scripts\test-celery-worker.ps1

# 启动 Celery Beat（定时任务）
.\scripts\test-celery-beat.ps1

# 一键启动所有服务
.\scripts\start-all.ps1

# 停止所有服务
.\scripts\stop-all.ps1
```

---

### 使用 Start-Process 在新窗口启动

```powershell
# Interface
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd D:\program\project\BAK1\BKFlow; .\scripts\start-interface.ps1"

# Engine
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd D:\program\project\BAK1\BKFlow; .\scripts\start-engine.ps1"

# Frontend
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd D:\program\project\BAK1\BKFlow; .\scripts\start-frontend.ps1"

# Celery Worker
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd D:\program\project\BAK1\BKFlow; .\scripts\test-celery-worker.ps1"

# Celery Beat
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd D:\program\project\BAK1\BKFlow; .\scripts\test-celery-beat.ps1"
```

---

## ✅ 服务验证

### 检查端口监听
```powershell
# 检查所有服务端口
Get-NetTCPConnection -LocalPort 8000,8001,9007 -State Listen -ErrorAction SilentlyContinue | Select-Object LocalPort,State

# 检查单个端口
Get-NetTCPConnection -LocalPort 8000 -State Listen -ErrorAction SilentlyContinue
```

**预期输出**:
```
LocalPort  State
---------  -----
     8000  Listen
     8001  Listen
     9007  Listen
```

### 检查进程
```powershell
# 检查 Python 进程
Get-Process python -ErrorAction SilentlyContinue

# 检查 Node 进程
Get-Process node -ErrorAction SilentlyContinue
```

### 访问服务
```bash
# 前端应用
https://localhost:9007

# 后端 API
http://localhost:8000/api/

# Swagger 文档
http://localhost:8000/swagger/

# ReDoc 文档
http://localhost:8000/redoc/
```

---

## 🛑 停止服务

### 停止特定端口的服务
```powershell
# 停止 Interface (8000)
Get-NetTCPConnection -LocalPort 8000 -State Listen -ErrorAction SilentlyContinue | Select-Object OwningProcess | ForEach-Object { Stop-Process -Id $_.OwningProcess -Force }

# 停止 Engine (8001)
Get-NetTCPConnection -LocalPort 8001 -State Listen -ErrorAction SilentlyContinue | Select-Object OwningProcess | ForEach-Object { Stop-Process -Id $_.OwningProcess -Force }

# 停止 Frontend (9007)
Get-NetTCPConnection -LocalPort 9007 -State Listen -ErrorAction SilentlyContinue | Select-Object OwningProcess | ForEach-Object { Stop-Process -Id $_.OwningProcess -Force }
```

### 停止所有服务
```powershell
.\scripts\stop-all.ps1
```

### 停止所有 Python/Node 进程
```powershell
# 停止所有 Python 进程（危险！会影响其他 Python 程序）
Stop-Process -Name python -Force -ErrorAction SilentlyContinue

# 停止所有 Node 进程
Stop-Process -Name node -Force -ErrorAction SilentlyContinue
```

---

## 🗄️ 数据库管理

### Django 迁移
```powershell
# 激活虚拟环境
D:\program\env\bkflow_env\Scripts\Activate.ps1

# 创建迁移文件
python manage.py makemigrations

# 查看迁移 SQL（不执行）
python manage.py sqlmigrate app_name migration_name

# 应用迁移
$env:BKPAAS_ENVIRONMENT = "dev"
$env:APP_MODULE_NAME = "interface"
python manage.py migrate

# 查看迁移状态
python manage.py showmigrations

# 回滚迁移
python manage.py migrate app_name migration_name
```

### 数据库备份和恢复
```bash
# 备份数据库
mysqldump -u root -p123456 bkflow > bkflow_backup_$(date +%Y%m%d).sql

# 恢复数据库
mysql -u root -p123456 bkflow < bkflow_backup_20241201.sql

# 仅备份结构
mysqldump -u root -p123456 --no-data bkflow > bkflow_schema.sql

# 仅备份数据
mysqldump -u root -p123456 --no-create-info bkflow > bkflow_data.sql
```

### 数据库管理
```powershell
# 连接数据库
mysql -u root -p123456 bkflow

# 查看所有表
SHOW TABLES;

# 查看表结构
DESC task_task;

# 清空测试数据（危险！）
TRUNCATE TABLE task_task;
```

---

## 🐛 调试命令

### Django Shell
```powershell
# 进入 Django Shell
python manage.py shell

# 在 Shell 中操作
>>> from bkflow.space.models import Space
>>> Space.objects.all()
>>> space = Space.objects.first()
>>> space.name
```

### 查看日志
```powershell
# 实时查看 Interface 日志（如果日志输出到文件）
Get-Content logs/interface.log -Wait -Tail 50

# 查看 Celery Worker 日志
Get-Content logs/celery_worker.log -Wait -Tail 50
```

### 测试 Celery 任务
```python
# 在 Django Shell 中
>>> from bkflow.taskflow.tasks import test_task
>>> result = test_task.delay()
>>> result.status
>>> result.get()
```

### 检查 Redis
```bash
# 连接 Redis
redis-cli

# 查看所有 key
KEYS *

# 查看 Celery 队列长度
LLEN celery

# 查看队列内容
LRANGE celery 0 -1

# 清空队列（危险！）
DEL celery
```

---

## 🔧 开发工具

### 代码格式化
```powershell
# 使用 black 格式化代码
black bkflow/

# 使用 isort 排序 import
isort bkflow/

# 使用 flake8 检查代码规范
flake8 bkflow/
```

### 运行测试
```powershell
# 运行所有测试
python manage.py test

# 运行特定 app 的测试
python manage.py test bkflow.space

# 运行特定测试文件
python manage.py test bkflow.space.tests.test_views

# 运行特定测试用例
python manage.py test bkflow.space.tests.test_views.SpaceViewTestCase.test_create
```

### 创建超级用户
```powershell
# 创建 Django 超级用户
python manage.py createsuperuser

# 访问 Django Admin
# http://localhost:8000/admin/
```

---

## 📦 依赖管理

### 安装依赖
```powershell
# 激活虚拟环境
D:\program\env\bkflow_env\Scripts\Activate.ps1

# 安装所有依赖
pip install -r requirements.txt

# 安装单个包
pip install package-name

# 升级包
pip install --upgrade package-name
```

### 导出依赖
```powershell
# 导出当前环境的所有包
pip freeze > requirements.txt

# 导出特定包及其依赖
pip freeze | grep package-name
```

### 清理依赖
```powershell
# 卸载包
pip uninstall package-name

# 清理缓存
pip cache purge
```

---

## 🌐 前端开发

### 前端命令
```powershell
# 进入前端目录
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev

# 构建生产版本
npm run build

# 代码检查
npm run lint
```

### 更新前端依赖
```powershell
# 查看过期的包
npm outdated

# 更新包
npm update

# 更新 browserslist 数据库
npx update-browserslist-db@latest
```

---

## 🔍 诊断工具

### 检查环境
```powershell
# Python 版本
python --version

# Node 版本
node --version

# MySQL 状态
Get-Service MySQL80 | Select-Object Status

# Redis 状态（如果作为服务运行）
Get-Process redis-server -ErrorAction SilentlyContinue
```

### 检查配置
```powershell
# 查看环境变量
Get-ChildItem Env:

# 查看特定环境变量
$env:BKFLOW_MODULE_TYPE
$env:DJANGO_SETTINGS_MODULE
```

### 网络诊断
```powershell
# 测试端口
Test-NetConnection localhost -Port 8000

# 测试 HTTP 请求
Invoke-WebRequest http://localhost:8000/api/space/
```

---

## 📝 常用别名（可选）

在 PowerShell 配置文件中添加别名：
```powershell
# 编辑 PowerShell 配置
notepad $PROFILE

# 添加以下内容：
function bkflow-start { cd D:\program\project\BAK1\BKFlow; .\scripts\start-all.ps1 }
function bkflow-stop { cd D:\program\project\BAK1\BKFlow; .\scripts\stop-all.ps1 }
function bkflow-interface { cd D:\program\project\BAK1\BKFlow; .\scripts\start-interface.ps1 }
```

---

## 🔗 相关文档

- [项目启动指南](../.claude/PROJECT_STARTUP.md) - 完整启动流程
- [服务启动操作手册](../.claude/memory/bkflow-startup-guide.md) - 使用 /startup Skill
- [技术文档](../.claude/memory/bkflow-technical-guide.md) - 配置和原理

**脚本位置**: `scripts/`

---

**导航**: [←数据库设计](./07-database.md) | [问题和待办→](./09-issues.md)
