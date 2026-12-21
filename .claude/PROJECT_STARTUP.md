# BKFlow 项目启动指南

> 本文档提供完整的项目启动流程，确保 AI 助手可以一次性成功启动所有服务。

## 环境信息

- **操作系统**: Windows 11 Pro (10.0.26200)
- **Python 环境**: `bkflow_env` (虚拟环境)
- **Node.js**: v24.14.1
- **数据库**: MySQL 8.0 (端口 3306, 用户 root, 密码 123456)
- **项目路径**: `D:\program\project\BKFlow`

## 服务端口

| 服务 | 端口 | 用途 |
|------|------|------|
| Interface | 8000 | Django 后端 API 服务 |
| Frontend | 9007 | Vue.js 前端开发服务器 |
| Engine | 8001 | 流程引擎服务 |

## 快速启动（推荐）

### 使用启动脚本

项目根目录下的 `scripts/` 文件夹包含所有启动脚本：

```powershell
# 启动 Interface 服务（后端 API）
.\scripts\start-interface.ps1

# 启动 Frontend 服务（前端）
.\scripts\start-frontend.ps1

# 启动 Engine 服务（流程引擎）
.\scripts\start-engine.ps1

# 一键启动所有服务
.\scripts\start-all.ps1

# 停止所有服务
.\scripts\stop-all.ps1
```

### 使用 Kiro/Claude Code 启动

**Interface 服务：**
```powershell
Start-Sleep -Seconds 3; Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd D:\program\project\BKFlow; .\scripts\start-interface.ps1"
```

**Frontend 服务：**
```powershell
Start-Sleep -Seconds 3; Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd D:\program\project\BKFlow; .\scripts\start-frontend.ps1"
```

**Engine 服务：**
```powershell
Start-Sleep -Seconds 3; Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd D:\program\project\BKFlow; .\scripts\start-engine.ps1"
```

## 验证服务状态

### 检查端口监听

```powershell
Get-NetTCPConnection -LocalPort 8000,9007,8001 -State Listen -ErrorAction SilentlyContinue | Select-Object LocalPort,State
```

**预期输出：**
```
LocalPort  State
---------  -----
     8000  Listen
     9007  Listen
     8001  Listen
```

### 访问服务

- **前端**: https://localhost:9007
- **后端 API**: http://localhost:8000/api/
- **Swagger 文档**: http://localhost:8000/swagger/

## 停止服务

### 停止特定端口的服务

```powershell
# 停止 Interface (8000)
Get-NetTCPConnection -LocalPort 8000 -State Listen -ErrorAction SilentlyContinue | Select-Object OwningProcess | ForEach-Object { Stop-Process -Id $_.OwningProcess -Force }

# 停止 Frontend (9007)
Get-NetTCPConnection -LocalPort 9007 -State Listen -ErrorAction SilentlyContinue | Select-Object OwningProcess | ForEach-Object { Stop-Process -Id $_.OwningProcess -Force }

# 停止 Engine (8001)
Get-NetTCPConnection -LocalPort 8001 -State Listen -ErrorAction SilentlyContinue | Select-Object OwningProcess | ForEach-Object { Stop-Process -Id $_.OwningProcess -Force }
```

### 停止所有服务

```powershell
.\scripts\stop-all.ps1
```

## 常见问题

### 1. 端口被占用

**现象：**
```
Error: listen EADDRINUSE: address already in use ::1:9007
```

**解决：**
```powershell
# 先停止占用端口的进程
Get-NetTCPConnection -LocalPort 9007 -State Listen | Select-Object OwningProcess | ForEach-Object { Stop-Process -Id $_.OwningProcess -Force }

# 然后重新启动服务
.\scripts\start-frontend.ps1
```

### 2. MySQL 连接失败 (Too many connections)

**现象：**
```
ERROR 1040 (HY000): Too many connections
```

**解决：**
```powershell
# 方法1：重启 MySQL 服务（需要管理员权限）
net stop MySQL80
net start MySQL80

# 方法2：使用 Windows 服务管理器
# Win + R -> services.msc -> 找到 MySQL80 -> 重新启动
```

**预防：**
- 项目已配置 `local_settings.py`，使用 FakeUser 避免数据库连接泄漏
- 中间件不再查询数据库，只使用内存对象

### 3. 频繁的 302 重定向请求

**现象：**
```
INFO "GET /api/bk-login/.../userinfo/ HTTP/1.1" 302 0
（一秒好几次）
```

**解决：**
- 项目已通过 Monkey Patch 禁用 `get_user_timezone` API 调用
- 配置在 `local_settings.py` 中自动生效

**验证：**
启动日志应显示：
```
[DisableLoginMiddleware] 已初始化 - 使用 FakeUser，不查询数据库
[local_settings] 已禁用 get_user_timezone API 调用
```

### 4. 前端编译警告

**现象：**
```
Browserslist: browsers data (caniuse-lite) is 16 months old
```

**解决（可选）：**
```powershell
cd frontend
npx update-browserslist-db@latest
```

**说明：** 这是良性警告，不影响功能，可以忽略。

## 本地开发配置

### local_settings.py

项目根目录下的 `local_settings.py` 包含本地开发的关键配置：

**特性：**
- ✅ 禁用登录验证（使用 FakeUser）
- ✅ 禁用 CSRF 保护
- ✅ 禁用外部 API 调用（bk-login userinfo）
- ✅ 固定时区为 Asia/Shanghai
- ✅ 完全不查询数据库的中间件

**注意：**
- `local_settings.py` 不在版本控制中（已添加到 `.gitignore`）
- 仅用于本地开发，不要部署到生产环境
- 如果文件丢失，可以从 `.claude/local-dev/` 恢复

### 数据库配置

```python
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.mysql",
        "NAME": "bkflow",  # 数据库名等于 APP_CODE
        "USER": "root",
        "PASSWORD": "123456",
        "HOST": "localhost",
        "PORT": "3306",
    },
}
```

## 启动顺序

建议按以下顺序启动服务：

1. **确认 MySQL 服务运行**
   ```powershell
   Get-Service MySQL80 | Select-Object Status
   ```

2. **启动 Interface 服务（后端）**
   ```powershell
   .\scripts\start-interface.ps1
   ```
   
   等待看到：
   ```
   Starting development server at http://0.0.0.0:8000/
   ```

3. **启动 Frontend 服务（前端）**
   ```powershell
   .\scripts\start-frontend.ps1
   ```
   
   等待看到：
   ```
   Compiled successfully
   ```

4. **启动 Engine 服务（可选）**
   ```powershell
   .\scripts\start-engine.ps1
   ```

5. **访问应用**
   - 打开浏览器访问 https://localhost:9007
   - 无需登录，自动使用 admin 用户

## 日志观察

### 正常启动日志（Interface）

```
====================================
BKFlow Interface Service
====================================

[OK] Environment variables loaded
[OK] Module type: interface
[OK] Port: 8000

[local_settings] 本地开发配置已加载
[local_settings] 中间件配置函数已定义，等待 config/dev.py 调用
[DisableLoginMiddleware] 已初始化 - 使用 FakeUser，不查询数据库
[local_settings] 已禁用 get_user_timezone API 调用
[CSRFDebugMiddleware] Initialized

Starting development server at http://0.0.0.0:8000/
```

### 正常运行日志

```
INFO "GET /api/space/?limit=20&offset=0 HTTP/1.1" 200 1737
INFO "GET /api/space/user-preference/favorites/ HTTP/1.1" 200 30
INFO "GET /api/template/admin/?space_id=2&limit=20&offset=0 HTTP/1.1" 200 641
INFO "GET /is_admin_user/ HTTP/1.1" 200 87
```

### 可以忽略的错误

以下错误不影响核心功能：

```
ERROR "GET /notice/announcements/ HTTP/1.1" 500 501
ERROR "GET /api/bk-notice/.../get_current_announcements/..." 500 136
```

**原因：** 本地环境没有配置公告服务，这是正常的。

## 开发工作流

### 修改后端代码

1. 修改 Python 代码
2. Django 自动热重载（无需重启）
3. 刷新浏览器测试

### 修改前端代码

1. 修改 Vue/JS 代码
2. Webpack 自动编译和热重载
3. 浏览器自动刷新

### 数据库迁移

```powershell
cd D:\program\project\BKFlow

# 创建迁移文件
python manage.py makemigrations

# 应用迁移（需要设置环境变量）
$env:BKPAAS_ENVIRONMENT = "dev"
$env:APP_MODULE_NAME = "interface"
python manage.py migrate
```

**注意：** 如果直接运行 `python manage.py` 命令失败，使用启动脚本的环境更可靠。

## Celery 任务队列（可选）

如果需要测试异步任务：

```powershell
# 启动 Celery Worker
.\scripts\start-celery-worker.ps1

# 启动 Celery Beat（定时任务）
.\scripts\start-celery-beat.ps1
```

## 项目结构

```
D:\program\project\BKFlow\
├── bkflow/                 # Django 应用代码
│   ├── space/             # 空间管理（用户偏好、收藏等）
│   ├── template/          # 流程模板
│   └── ...
├── frontend/              # Vue.js 前端代码
│   ├── src/
│   │   ├── components/    # 组件（MenuSelect 等）
│   │   ├── store/         # Vuex 状态管理
│   │   └── views/         # 页面视图
│   └── package.json
├── config/                # Django 配置
│   ├── default.py        # 默认配置
│   └── dev.py            # 开发环境配置
├── scripts/              # 启动脚本（⭐ 重要）
│   ├── start-all.ps1
│   ├── start-interface.ps1
│   ├── start-frontend.ps1
│   └── stop-all.ps1
├── local_settings.py     # 本地开发配置（不在版本控制）
├── .claude/              # Claude/Kiro 项目文档
│   ├── PROJECT_STARTUP.md  # 本文档
│   └── memory/           # 项目记忆
└── owner/                # 项目需求和问题文档
    ├── 需求/
    └── 问题处理/
```

## 相关文档

- [本地开发环境频繁API调用和数据库连接问题.md](../owner/问题处理/本地开发环境频繁API调用和数据库连接问题.md)
- [BKFlow Technical Guide](memory/bkflow-technical-guide.md)
- [Memory Index](memory/MEMORY.md)

## 最后更新

- **日期**: 2026-10-08
- **版本**: v2.0
- **更新内容**: 
  - 添加启动脚本路径
  - 更新服务启动命令
  - 添加常见问题和解决方案
  - 记录本地开发配置的优化
  - 补充完整的验证和日志说明

---

**提示：** 如果遇到启动问题，优先检查：
1. MySQL 服务是否运行
2. 端口是否被占用
3. `local_settings.py` 是否存在
4. 启动日志中是否有错误堆栈
