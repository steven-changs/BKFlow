# BKFlow 快速启动指南

> **适用场景**: 新会话开始时快速了解项目状态和启动服务

---

## 📋 项目信息

- **项目路径**: `D:\program\project\BAK1\BKFlow`
- **虚拟环境**: `D:\program\env\bkflow_env_py311`
- **Python 版本**: 3.11.10
- **Django 版本**: 4.2.30
- **Celery 版本**: 5.3.6

---

## 🚀 快速启动（5 个服务）

### 1. Interface 服务 (8000)
```powershell
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd D:\program\project\BAK1\BKFlow; .\scripts\start-interface.ps1"
```

### 2. Engine 服务 (8001)
```powershell
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd D:\program\project\BAK1\BKFlow; .\scripts\start-engine.ps1"
```

### 3. Frontend 服务 (9007)
```powershell
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd D:\program\project\BAK1\BKFlow; .\scripts\start-frontend.ps1"
```

### 4. Celery Worker (⚠️ 当前有问题)
```powershell
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd D:\program\project\BAK1\BKFlow; .\scripts\test-celery-worker.ps1"
```

### 5. Celery Beat (已在运行)
```powershell
# 检查是否运行
Get-Process python | Where-Object { $_.Id -eq 12276 }

# 如果没运行，启动：
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd D:\program\project\BAK1\BKFlow; .\scripts\test-celery-beat.ps1"
```

---

## ✅ 验证服务状态

### 检查端口
```powershell
Get-NetTCPConnection -LocalPort 8000,8001,9007 -State Listen
```

### 测试 API
```powershell
# Space API
Invoke-RestMethod -Uri "http://localhost:8000/api/space/?limit=20&offset=0" -Method GET
```

### 访问前端
- Interface: http://localhost:8000
- Engine: http://localhost:8001
- Frontend: https://localhost:9007

---

## 🚨 当前问题

### ⚠️ Celery Worker 启动失败
- **问题**: BROKER_URL 配置未生效
- **症状**: Worker 启动后立即退出
- **详细信息**: 见 `SESSION_HANDOVER.md`

---

## 📁 重要文件

### 配置文件
- `.env` - 环境变量
- `local_settings.py` - 本地开发配置
- `config/dev.py` - 开发环境配置

### 文档文件
- `.claude/SESSION_HANDOVER.md` - **完整会话交接文档（必读）**
- `.claude/CELERY_STARTUP.md` - Celery 启动指南
- `.claude/PROJECT_STARTUP.md` - 项目启动指南

---

## 🔑 关键配置

### 必须使用 Redis（不是 RabbitMQ）
```python
BROKER_URL = "redis://localhost:6379/0"
CELERY_RESULT_BACKEND = "redis://localhost:6379/1"
```

### 环境变量
```powershell
$env:DJANGO_SETTINGS_MODULE = "config.dev"
$env:BKFLOW_MODULE_TYPE = "engine"
```

---

## 📚 详细文档

请阅读 `.claude/SESSION_HANDOVER.md` 了解完整的项目状态和待解决问题。
