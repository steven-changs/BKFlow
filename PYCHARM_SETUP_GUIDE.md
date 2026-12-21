# PyCharm 启动 BKFlow 项目配置指南

## 方式一：使用启动脚本（推荐）✅

### 配置步骤

1. **打开 Run/Debug Configurations**
   - 点击 PyCharm 右上角的 "Add Configuration..." 或 "Edit Configurations..."

2. **添加新的 Python 配置**
   - 点击 "+" 号
   - 选择 "Python"

3. **填写配置信息**
   ```
   Name: BKFlow Interface
   Script path: D:\program\project\BAK1\BKFlow\run_interface_with_env.py
   Python interpreter: D:\program\env\bkflow_env\Scripts\python.exe
   Working directory: D:\program\project\BAK1\BKFlow
   ```

4. **不需要配置环境变量**
   - 启动脚本会自动加载 `.env.common` 和 `.env.interface`

### 优点
- ✅ 环境变量自动加载
- ✅ 配置简单
- ✅ 与其他开发者保持一致

---

## 方式二：直接使用 manage.py（需要手动配置环境变量）

### 配置步骤

1. **打开 Run/Debug Configurations**
   - 点击 PyCharm 右上角的 "Add Configuration..." 或 "Edit Configurations..."

2. **添加新的 Python 配置**
   - 点击 "+" 号
   - 选择 "Python"

3. **填写配置信息**
   ```
   Name: BKFlow Interface (manage.py)
   Script path: D:\program\project\BAK1\BKFlow\manage.py
   Parameters: runserver 0.0.0.0:8000
   Python interpreter: D:\program\env\bkflow_env\Scripts\python.exe
   Working directory: D:\program\project\BAK1\BKFlow
   ```

4. **配置环境变量**
   - 点击 "Environment variables" 右侧的文件夹图标
   - 点击 "+" 号添加以下环境变量，或者使用 "Load from file" 功能

### 需要的环境变量

#### 从 `.env.common` 文件加载（推荐）

PyCharm 支持从 `.env` 文件加载环境变量：

1. 在 Environment variables 对话框中
2. 点击右侧的文件夹图标 📁
3. 选择 `D:\program\project\BAK1\BKFlow\.env.common`
4. PyCharm 会自动加载所有环境变量

#### 或者手动添加关键环境变量

如果不想加载整个文件，至少需要这些关键变量：

```bash
# 必需的环境变量
DJANGO_SETTINGS_MODULE=config.dev
BKPAAS_ENVIRONMENT=dev
APP_CODE=bkflow
APP_INTERNAL_TOKEN=local-dev-token
BKFLOW_DEFAULT_CALLBACK_KEY=jbSH1_3PFsM8WRZZpUXJPhlJuvuA44A7Ov0nPhFk5ZY=

# 数据库配置
MYSQL_NAME=bkflow
MYSQL_USER=bkflow
MYSQL_PASSWORD=123456
MYSQL_HOST=localhost
MYSQL_PORT=3306

# Redis 配置
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0

# 域名配置
BKPAAS_DOMAIN=localhost
BK_APIGW_NETLOC_PATTERN=^(?P<api_name>[\w-]+)\.{hostname}
```

---

## 推荐配置：方式一（启动脚本）

**原因：**
1. ✅ 自动加载所有必需的环境变量
2. ✅ 不需要在 PyCharm 中手动配置环境变量
3. ✅ 与命令行启动方式保持一致
4. ✅ 更容易分享配置给团队成员

---

## PyCharm 环境变量配置截图说明

### 配置界面应该这样设置：

```
┌─────────────────────────────────────────────────────────┐
│ Run/Debug Configurations                                │
├─────────────────────────────────────────────────────────┤
│ Name: BKFlow Interface                                  │
│                                                         │
│ Script path:                                            │
│ [D:\program\project\BAK1\BKFlow\run_interface_with_env.py] [📁] │
│                                                         │
│ Parameters:                                             │
│ [                                                     ] │
│                                                         │
│ Python interpreter:                                     │
│ [Python 3.11 (bkflow_env)                           ] [⚙️] │
│                                                         │
│ Working directory:                                      │
│ [D:\program\project\BAK1\BKFlow                       ] [📁] │
│                                                         │
│ Environment variables:                                  │
│ [                                                     ] [📁] │
│                                                         │
│ ☐ Add content roots to PYTHONPATH                      │
│ ☐ Add source roots to PYTHONPATH                       │
│ ☐ Emulate terminal in output console                   │
└─────────────────────────────────────────────────────────┘
```

---

## 验证配置

启动后应该看到：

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
...
INFO [2026-11-17 11:24:14,278] django.utils.autoreload(667): Watching for file changes with StatReloader
November 17, 2026 - 11:24:17
Starting development server at http://0.0.0.0:8000/
```

---

## 使用的环境变量文件

PyCharm 启动时会按以下顺序加载环境变量：

### 方式一（启动脚本）自动加载：
1. `.env.common` - 通用配置（所有服务共享）
2. `.env.interface` - Interface 服务特定配置

### 方式二（manage.py）需要手动指定：
1. 在 PyCharm 的 Environment variables 中加载 `.env.common`
2. 或手动输入关键环境变量

---

## 环境变量文件说明

### `.env.common`（通用配置）
包含所有服务共享的配置：
- 数据库连接信息
- Redis 配置
- 蓝鲸平台配置
- 认证配置
- **BKFLOW_DEFAULT_CALLBACK_KEY** ✅ (已添加)

### `.env.interface`（Interface 服务配置）
包含 Interface 服务特定的配置：
```bash
# Interface 服务环境变量
BKFLOW_MODULE_TYPE=interface
```

---

## 调试模式

如果需要调试，在 PyCharm 中：
1. 点击配置右侧的 🐛 (Debug) 图标，而不是 ▶️ (Run)
2. 在代码中设置断点
3. 启动后会在断点处暂停

---

## 常见问题

### Q: 启动时提示缺少环境变量？
**A:** 使用方式一（启动脚本），它会自动加载所有环境变量

### Q: 修改了环境变量文件后需要重启吗？
**A:** 是的，需要重新启动服务才能生效

### Q: 如何查看加载了哪些环境变量？
**A:** 启动时会在控制台输出加载的文件和关键配置

---

## 快捷操作

在 PyCharm 中：
- **启动服务**: `Shift + F10`
- **调试服务**: `Shift + F9`
- **停止服务**: `Ctrl + F2`
- **重启服务**: `Ctrl + F5`
