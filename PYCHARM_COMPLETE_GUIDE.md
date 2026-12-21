# BKFlow PyCharm 启动配置 - 完整解决方案

## ✅ 已完成的修改

### 1. 核心问题修复

#### a. 命名空间包问题
- ✅ 创建 `bkflow/__init__.py`
- ✅ 创建 `bkflow/template/__init__.py`

#### b. Django 4.2 兼容性补丁（在 `local_settings.py` 中）
- ✅ `parse_header` 迁移补丁（DRF 兼容）
- ✅ `Signal providing_args` 补丁
- ✅ `ugettext_lazy` 重命名补丁
- ✅ `django.conf.urls.url` 移除补丁

#### c. 环境变量配置
- ✅ `.env.common` 添加 `BKFLOW_DEFAULT_CALLBACK_KEY`
- ✅ 所有 PyCharm 配置文件已更新

#### d. 认证跳过配置（在 `local_settings.py` 中）
- ✅ `FakeUser` 类（模拟 admin 用户）
- ✅ `DisableLoginMiddleware` 中间件
- ✅ 认证白名单配置
- ✅ 自动中间件配置

### 2. 更新的 PyCharm 配置文件

| 配置文件 | 状态 | 说明 |
|---------|------|------|
| `1__Interface__8000_.xml` | ✅ 已更新 | Interface 服务（使用 manage.py） |
| `1_ENV__Interface__8000_.xml` | ✅ 无需更新 | Interface 服务（使用脚本自动加载） |
| `2__Engine__8001_.xml` | ✅ 已更新 | Engine 服务 |
| `2_ENV__Engine__8001_.xml` | ✅ 无需更新 | Engine 服务（使用脚本自动加载） |
| `3__Celery_Worker.xml` | ✅ 已更新 | Celery Worker |
| `3_ENV__Celery_Worker.xml` | ✅ 无需更新 | Celery Worker（使用脚本自动加载） |
| `4__Celery_Beat.xml` | ✅ 已更新 | Celery Beat |
| `4_ENV__Celery_Beat.xml` | ✅ 无需更新 | Celery Beat（使用脚本自动加载） |
| `5__Frontend__9007_.xml` | ℹ️ 不需要 | 前端服务（不需要后端环境变量） |

## 🚀 PyCharm 启动配置推荐

### 推荐配置组合（推荐）⭐⭐⭐⭐⭐

使用带 "ENV" 前缀的配置，它们会自动加载环境变量：

1. **1-ENV. Interface (8000)** - 后端 API 服务
   - 脚本：`run_interface_with_env.py`
   - 自动加载：`.env.common` + `.env.interface`
   
2. **2-ENV. Engine (8001)** - Engine 服务（如果需要）
   - 脚本：`run_engine_with_env.py`
   - 自动加载：`.env.common` + `.env.engine`
   
3. **3-ENV. Celery Worker** - 异步任务处理
   - 脚本：`run_celery_worker_with_env.py`
   - 自动加载：`.env.common` + `.env.celery_worker`
   
4. **4-ENV. Celery Beat** - 定时任务调度
   - 脚本：`run_celery_beat_with_env.py`
   - 自动加载：`.env.common` + `.env.celery_beat`
   
5. **5. Frontend (9007)** - 前端开发服务器
   - 前端通过 proxy 访问后端 API

**优点**：
- ✅ 环境变量自动加载，无需手动配置
- ✅ 配置集中管理在 `.env` 文件中
- ✅ 团队协作友好，所有人使用相同配置
- ✅ 易于维护和更新

### 备选配置组合（完整环境变量）⭐⭐⭐

使用不带 "ENV" 的配置，环境变量直接写在 PyCharm 配置中：

1. **1. Interface (8000)** - 已包含完整环境变量
2. **2. Engine (8001)** - 已包含完整环境变量
3. **3. Celery Worker** - 已包含完整环境变量
4. **4. Celery Beat** - 已包含完整环境变量
5. **5. Frontend (9007)** - 前端服务

**优点**：
- ✅ 所有配置在 PyCharm 中可见
- ✅ 可以针对特定服务快速调整环境变量

**缺点**：
- ⚠️ 配置冗长，难以维护
- ⚠️ 更新环境变量需要修改多个配置

## 📋 启动步骤

### 完整开发环境启动

1. **启动 Interface 服务（必需）**
   - PyCharm 中选择 "1-ENV. Interface (8000)"
   - 点击运行按钮 ▶️
   - 等待启动完成，看到 `Starting development server at http://0.0.0.0:8000/`

2. **启动 Celery Worker（可选，处理异步任务）**
   - PyCharm 中选择 "3-ENV. Celery Worker"
   - 点击运行按钮 ▶️
   - 看到 `celery@xxx ready.` 表示启动成功

3. **启动 Celery Beat（可选，定时任务）**
   - PyCharm 中选择 "4-ENV. Celery Beat"
   - 点击运行按钮 ▶️
   - 看到 `beat: Starting...` 表示启动成功

4. **启动前端服务（如果需要前端开发）**
   - PyCharm 中选择 "5. Frontend (9007)"
   - 点击运行按钮 ▶️
   - 访问 https://localhost:9007

### 仅后端 API 开发（最简启动）

只需启动：
- **1-ENV. Interface (8000)**

然后访问：
- Swagger UI: http://localhost:8000/swagger/
- Admin: http://localhost:8000/admin/
- API: http://localhost:8000/api/

## ✅ 验证配置是否生效

### 1. 检查启动日志

启动服务后，在 PyCharm 的 Run 窗口中查看日志，应该看到：

```
============================================================
Loading environment for: interface
============================================================
[OK] Loading D:\program\project\BAK1\BKFlow\.env.common
[OK] Loading D:\program\project\BAK1\BKFlow\.env.interface
------------------------------------------------------------
[OK] Module Type: interface
[OK] Django Settings: config.dev
[OK] Broker: redis://localhost:6379/0
============================================================

[local_settings] Django 4.2+ 兼容性补丁已应用（parse_header）
[local_settings] Django 4.0+ 兼容性补丁已应用（Signal.providing_args）
[local_settings] Django 4.0+ 兼容性补丁已应用（ugettext_lazy）
[local_settings] Django 4.0+ 兼容性补丁已应用（django.conf.urls.url）
[local_settings] 本地开发配置已加载
[local_settings] ✅ 中间件配置成功
[DisableLoginMiddleware] 已初始化 - 使用 FakeUser，不查询数据库
...
INFO [2026-11-17 xx:xx:xx,xxx] django.utils.autoreload(667): Watching for file changes with StatReloader
November 17, 2026 - xx:xx:xx
Starting development server at http://0.0.0.0:8000/
```

### 2. 测试认证跳过

访问以下 API，应该返回 200 而不是 401：

#### 测试 1：is_admin_user
```bash
curl http://localhost:8000/is_admin_user/
```

预期返回：
```json
{
    "result": true,
    "data": {
        "is_admin": true,
        "is_space_superuser": false
    },
    "message": ""
}
```

#### 测试 2：is_manager
```bash
curl http://localhost:8000/api/bk_plugin/is_manager/
```

预期返回：
```json
{
    "result": true,
    "message": null,
    "data": {
        "is_manager": false
    }
}
```

### 3. 检查请求日志

每个请求都应该在日志中显示：
```
[DisableLoginMiddleware] request.user.is_superuser=True, type=FakeUser
```

## 🔧 常见问题解决

### Q1: 仍然返回 401 Unauthorized

**可能原因：**
1. `local_settings.py` 没有被导入
2. 中间件没有正确配置
3. 环境变量缺失

**解决方案：**
```bash
# 1. 检查 config/dev.py 是否导入了 local_settings
grep "from local_settings import" config/dev.py

# 2. 检查启动日志中是否有 DisableLoginMiddleware
# 应该看到：[DisableLoginMiddleware] 已初始化

# 3. 确认环境变量已加载
# 启动日志中应该看到：[OK] Loading .env.common
```

### Q2: 中间件配置失败

**日志显示：**
```
[local_settings] ⚠️ MIDDLEWARE 尚未初始化，跳过中间件配置
```

**解决方案：**
在 `config/dev.py` 末尾手动添加：
```python
# 在最后一行添加
try:
    from local_settings import setup_middleware
    setup_middleware()
except: pass
```

### Q3: 缺少 BKFLOW_DEFAULT_CALLBACK_KEY

**错误信息：**
```
ERROR: Critical environment variables are missing or empty: BKFLOW_DEFAULT_CALLBACK_KEY
```

**解决方案：**
1. 检查 `.env.common` 是否包含该变量
2. 重新运行 `update_pycharm_configs.py`
3. 在 PyCharm 中重新加载配置（File > Reload All from Disk）

### Q4: 前端访问后端 API 失败

**检查清单：**
- [ ] Interface 服务是否在 8000 端口运行
- [ ] 前端服务是否在 9007 端口运行
- [ ] 浏览器访问 https://localhost:9007（注意是 https）
- [ ] 检查前端的 proxy 配置是否正确

## 📝 环境变量说明

### 关键环境变量

| 变量名 | 作用 | 默认值 |
|--------|------|--------|
| `BKFLOW_DEFAULT_CALLBACK_KEY` | 回调加密密钥 | `jbSH1_3PFsM8WRZZpUXJPhlJuvuA44A7Ov0nPhFk5ZY=` |
| `APP_INTERNAL_TOKEN` | 内部服务通信令牌 | `local-dev-token` |
| `DJANGO_SETTINGS_MODULE` | Django 配置模块 | `config.dev` |
| `BKFLOW_MODULE_TYPE` | 模块类型 | `interface` / `engine` |
| `DEBUG` | 调试模式 | `True` |
| `MYSQL_HOST` | 数据库地址 | `localhost` |
| `MYSQL_PORT` | 数据库端口 | `3306` |
| `MYSQL_USER` | 数据库用户 | `bkflow` |
| `MYSQL_PASSWORD` | 数据库密码 | `123456` |
| `REDIS_HOST` | Redis 地址 | `localhost` |
| `REDIS_PORT` | Redis 端口 | `6379` |

### 环境变量文件

| 文件 | 作用 | 优先级 |
|------|------|--------|
| `.env.common` | 所有服务共享的配置 | 基础配置 |
| `.env.interface` | Interface 服务特定配置 | 覆盖 common |
| `.env.engine` | Engine 服务特定配置 | 覆盖 common |
| `.env.celery_worker` | Celery Worker 特定配置 | 覆盖 common |
| `.env.celery_beat` | Celery Beat 特定配置 | 覆盖 common |

## 🎯 快速命令参考

### PyCharm 快捷键

| 操作 | Windows/Linux | macOS |
|------|---------------|-------|
| 运行配置 | `Shift + F10` | `Ctrl + R` |
| 调试配置 | `Shift + F9` | `Ctrl + D` |
| 停止服务 | `Ctrl + F2` | `Cmd + F2` |
| 重启服务 | `Ctrl + F5` | `Cmd + R` |
| 查看运行窗口 | `Alt + 4` | `Cmd + 4` |

### 命令行启动（备选）

```bash
# Interface 服务
python run_interface_with_env.py

# Engine 服务
python run_engine_with_env.py

# Celery Worker
python run_celery_worker_with_env.py

# Celery Beat
python run_celery_beat_with_env.py
```

## 📚 相关文档

- `LOCAL_DEV_SETUP_SOLUTION.md` - 详细的问题分析和解决方案
- `PYCHARM_SETUP_GUIDE.md` - PyCharm 配置详细指南
- `PYCHARM_401_FIX.md` - 401 认证问题解决方案
- `NAMESPACE_PACKAGE_FIX.md` - 命名空间包问题解决方案

## ✅ 最终检查清单

启动服务前，确认以下事项：

- [ ] MySQL 服务已启动（localhost:3306）
- [ ] Redis 服务已启动（localhost:6379）
- [ ] 数据库 `bkflow` 已创建
- [ ] 虚拟环境 `bkflow_env` 已激活
- [ ] `.env.common` 包含 `BKFLOW_DEFAULT_CALLBACK_KEY`
- [ ] `local_settings.py` 存在且包含兼容性补丁
- [ ] PyCharm 配置已更新（运行过 `update_pycharm_configs.py`）

## 🎉 完成！

现在你可以在 PyCharm 中启动 BKFlow 项目了！

**推荐启动顺序：**
1. 选择 "1-ENV. Interface (8000)" 配置
2. 点击运行 ▶️
3. 等待服务启动完成
4. 访问 http://localhost:8000/swagger/ 查看 API 文档
5. 测试 http://localhost:8000/is_admin_user/ 确认认证跳过生效

祝开发顺利！🚀
