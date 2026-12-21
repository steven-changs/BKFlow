---
name: startup
description: 启动和管理 BKFlow 项目服务 - 启动/停止 celery-worker, celery-beat, engine, frontend, interface 服务
user-invocable: true
allowed-tools:
  - PowerShell
  - Bash
---

# /startup — BKFlow 服务管理

快速启动和管理 BKFlow 项目的各种服务。

参数：`$ARGUMENTS`

---

## 使用方法

```bash
/startup [action] [target]
```

## 可用服务

- `celery-worker` - Celery Worker
- `celery-beat` - Celery Beat 调度器
- `engine` - BKFlow Engine
- `frontend` - 前端服务
- `interface` - Interface 服务
- `all` - 所有服务

## 操作命令

### 查看状态
```bash
/startup status
/startup
```

### 启动服务
```bash
/startup celery-worker
/startup engine
/startup all
```

### 停止服务
```bash
/startup stop celery-worker
/startup stop all
/startup close              # 关闭所有服务（等同于 stop all）
```

## 实现逻辑

根据用户输入的参数执行相应的 PowerShell 命令：

### 1. 查看状态（无参数或 "status"）
检查端口占用情况：
```powershell
Get-NetTCPConnection -LocalPort 8000,8001,9007 -State Listen -ErrorAction SilentlyContinue
```

### 2. 启动单个服务
使用 `Start-Process` 在新窗口中启动对应的脚本：
- `celery-worker` → `Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd D:\program\project\BAK1\BKFlow; .\scripts\test-celery-worker.ps1" -WindowStyle Normal`
- `celery-beat` → `Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd D:\program\project\BAK1\BKFlow; .\scripts\test-celery-beat.ps1" -WindowStyle Normal`
- `engine` → `Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd D:\program\project\BAK1\BKFlow; .\scripts\start-engine.ps1" -WindowStyle Normal`
- `frontend` → `Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd D:\program\project\BAK1\BKFlow; .\scripts\start-frontend.ps1" -WindowStyle Normal`
- `interface` → `Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd D:\program\project\BAK1\BKFlow; .\scripts\start-interface.ps1" -WindowStyle Normal`

### 3. 启动所有服务（"all"）
按照推荐顺序依次启动（使用 `Start-Sleep` 错开启动时间）：
1. Interface (立即启动)
2. Engine (延迟 3 秒)
3. Celery Worker (延迟 5 秒)
4. Celery Beat (延迟 7 秒)
5. Frontend (延迟 9 秒)

启动完成后等待 15 秒，然后验证端口状态。

### 4. 停止单个服务
- `celery-worker` → 查找并停止 celery worker 进程：`Get-Process | Where-Object { $_.CommandLine -like "*celery*worker*" } | Stop-Process -Force`
- `celery-beat` → 查找并停止 celery beat 进程：`Get-Process | Where-Object { $_.CommandLine -like "*celery*beat*" } | Stop-Process -Force`
- `engine` (8001) → `Get-NetTCPConnection -LocalPort 8001 -State Listen | Select-Object OwningProcess | ForEach-Object { Stop-Process -Id $_.OwningProcess -Force }`
- `frontend` (9007) → `Get-NetTCPConnection -LocalPort 9007 -State Listen | Select-Object OwningProcess | ForEach-Object { Stop-Process -Id $_.OwningProcess -Force }`
- `interface` (8000) → `Get-NetTCPConnection -LocalPort 8000 -State Listen | Select-Object OwningProcess | ForEach-Object { Stop-Process -Id $_.OwningProcess -Force }`

### 5. 停止所有服务（"stop all" 或 "close"）
依次停止所有服务（frontend → interface → engine → celery-beat → celery-worker）

## 示例

```bash
# 查看服务状态
/startup
/startup status

# 启动 Celery Worker
/startup celery-worker

# 启动所有服务
/startup all

# 停止 Celery Worker
/startup stop celery-worker

# 停止所有服务
/startup stop all
/startup close
```

## 依赖

- 启动脚本: `scripts/start-*.ps1`, `scripts/test-celery-*.ps1`
- PowerShell 命令: `Start-Process`, `Get-NetTCPConnection`, `Stop-Process`

## 注意事项

1. 确保虚拟环境已激活：`D:\program\env\bkflow_env`
2. Celery Worker 必须使用 `gevent -c 100` 配置
3. 所有服务会在独立的 PowerShell 窗口中运行
4. 窗口保持打开可以查看实时日志
5. 查看详细启动流程：`.claude/memory/bkflow-startup-guide.md`

## 服务端口

| 服务 | 端口 | 脚本 |
|------|------|------|
| Interface | 8000 | `scripts/start-interface.ps1` |
| Engine | 8001 | `scripts/start-engine.ps1` |
| Frontend | 9007 | `scripts/start-frontend.ps1` |
| Celery Worker | - | `scripts/test-celery-worker.ps1` |
| Celery Beat | - | `scripts/test-celery-beat.ps1` |
