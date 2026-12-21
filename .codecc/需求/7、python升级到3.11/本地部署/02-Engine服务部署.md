# Engine 服务本地部署指南

**模块**: Engine (流程引擎服务)  
**端口**: 8001  
**模块类型**: `BKFLOW_MODULE_TYPE=engine`  
**启动脚本**: `scripts/start-engine.ps1`

---

## 📋 问题列表

### 问题 1: 环境变量未加载导致启动失败

**症状**：
```
AttributeError: 'NoneType' object has no attribute 'format'
```

**根本原因**：
- 直接运行 `python manage.py runserver 8001` 时，`.env` 文件未被加载
- 缺少必需的环境变量（如 `BK_APIGW_NETLOC_PATTERN`、`BKPAAS_ENGINE_REGION` 等）
- Django 初始化时在 `config/default.py` 第258行尝试访问 `None` 对象的方法

**解决方案**：

**必须使用启动脚本**，不要直接运行 `python manage.py runserver`。

启动脚本会：
1. 激活虚拟环境
2. 加载 `.env` 文件中的所有环境变量
3. 设置 `BKFLOW_MODULE_TYPE=engine`
4. 设置 `DJANGO_SETTINGS_MODULE=config.dev`

**验证方法**：

```powershell
# 测试环境变量是否正确加载
cd D:\program\project\BAK1\BKFlow
$env:Path = "D:\program\env\bkflow_env_py311\Scripts;" + $env:Path
Get-Content .env | ForEach-Object {
    if ($_ -match '^\s*([^#][^=]+)=(.*)$') {
        $name = $matches[1].Trim()
        $value = $matches[2].Trim()
        [Environment]::SetEnvironmentVariable($name, $value, "Process")
    }
}
$env:BKFLOW_MODULE_TYPE = "engine"
$env:DJANGO_SETTINGS_MODULE = "config.dev"

python -c "import django; django.setup(); print('✅ Django 初始化成功')"
```

预期输出：
```
[local_settings] 本地开发配置已加载
update bk_approve component model
...
✅ Django 初始化成功
```

---

### 问题 2: Django 5.x 兼容性问题

**症状**：
与 Interface 服务相同，可能在使用 django-filter 的 API 时报错：
```
AttributeError: 'super' object has no attribute '_set_choices'
```

**解决方案**：

确保 `local_settings.py` 中已添加 Django 5.x 兼容性补丁（同 Interface 服务）。

**验证方法**：

启动日志应显示：
```
[local_settings] Django 5.x 兼容性补丁已应用（ModelField._set_choices）
[local_settings] Django 5.x 兼容性补丁已应用（FormField._set_choices）
```

---

### 问题 3: INSTALLED_APPS 配置问题

**症状**：
Engine 服务启动时可能出现模型未注册或导入错误。

**根本原因**：
- Engine 模块的 `INSTALLED_APPS` 配置由 `module_settings.py` 动态添加
- 当 `BKFLOW_MODULE_TYPE=engine` 时，会添加 `pipeline.eri`、`bkflow.task` 等应用
- 如果环境变量未正确设置，这些应用不会被加载

**关键代码** (`module_settings.py` 第146-247行)：
```python
if env.BKFLOW_MODULE_TYPE == BKFLOWModuleType.engine.value:
    INSTALLED_APPS += (
        "pipeline.eri",
        "pipeline.engine",
        "bkflow.task",
        "bkflow.contrib.api",
        "bkflow.contrib.operation",
        # ... 更多应用
    )
```

**解决方案**：

确保启动脚本中正确设置了：
```powershell
$env:BKFLOW_MODULE_TYPE = "engine"
```

**验证方法**：

```powershell
python -c "import os; os.environ['DJANGO_SETTINGS_MODULE']='config.dev'; os.environ['BKFLOW_MODULE_TYPE']='engine'; import django; django.setup(); from django.conf import settings; print('Engine INSTALLED_APPS:', len(settings.INSTALLED_APPS))"
```

预期输出应该显示约 40-50 个应用（比 Interface 多出 pipeline 相关应用）。

---

## 🚀 启动步骤

### 方式 1: 使用启动脚本（推荐）

```powershell
# 在项目根目录执行
cd D:\program\project\BAK1\BKFlow

# 在新窗口启动
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd D:\program\project\BAK1\BKFlow; .\scripts\start-engine.ps1"
```

### 方式 2: 直接执行脚本

```powershell
cd D:\program\project\BAK1\BKFlow
.\scripts\start-engine.ps1
```

---

## ✅ 验证服务状态

### 检查端口是否监听

```powershell
Get-NetTCPConnection -LocalPort 8001 -State Listen -ErrorAction SilentlyContinue
```

预期输出：
```
LocalAddress  LocalPort  RemoteAddress  RemotePort  State
------------  ---------  -------------  ----------  -----
0.0.0.0       8001       0.0.0.0        0           Listen
```

### 访问测试接口

```powershell
# 测试健康检查
curl http://localhost:8001/healthz

# 测试 Engine API
curl http://localhost:8001/api/engine/
```

### 检查启动日志

启动成功后应看到：
```
====================================
BKFlow Engine Service
====================================

[OK] Loading .env file
[OK] Module type: engine
[OK] Port: 8001

[local_settings] 本地开发配置已加载
[local_settings] Django 5.x 兼容性补丁已应用（ModelField._set_choices）
[local_settings] Django 5.x 兼容性补丁已应用（FormField._set_choices）
[DisableLoginMiddleware] 已初始化 - 使用 FakeUser，不查询数据库
[local_settings] 已禁用 get_user_timezone API 调用

update bk_approve component model
update debug_plugin component model
update bk_display component model
... (更新组件模型)
update component models finish
update bk_user_selector variable model
... (更新变量模型)
update variable models finish

Starting Engine service...
Django version 4.2.30, using settings 'config.dev'
Starting development server at http://0.0.0.0:8001/
Quit the server with CTRL-BREAK.
```

**关键检查点**：
- ✅ `Module type: engine`
- ✅ `[local_settings] 本地开发配置已加载`
- ✅ `update component models finish` (表示 pipeline 组件加载成功)
- ✅ `Starting development server at http://0.0.0.0:8001/`

---

## 🐛 常见问题排查

### 问题: Django 初始化失败 - `AttributeError: 'NoneType'`

**排查步骤**：

1. 检查是否使用了启动脚本
2. 检查 `.env` 文件是否存在
3. 手动验证环境变量加载：

```powershell
Get-Content .env | Select-String "BK_APIGW_NETLOC_PATTERN"
Get-Content .env | Select-String "BKPAAS_ENGINE_REGION"
```

### 问题: 组件模型未更新

**症状**: 启动日志中没有 `update component models` 相关信息

**原因**: `BKFLOW_MODULE_TYPE` 未设置为 `engine`

**解决方案**: 确认启动脚本中有：
```powershell
$env:BKFLOW_MODULE_TYPE = "engine"
```

### 问题: 端口被占用

**症状**：
```
Error: That port is already in use.
```

**解决方案**：

```powershell
# 查找占用 8001 端口的进程
Get-NetTCPConnection -LocalPort 8001 -State Listen -ErrorAction SilentlyContinue | Select-Object OwningProcess

# 停止该进程
Stop-Process -Id <PID> -Force
```

---

## 📁 相关文件

### 核心配置文件

| 文件 | 作用 | 关键配置 |
|------|------|----------|
| `config/dev.py` | 开发环境配置 | 导入 `local_settings` 和 `module_settings` |
| `module_settings.py` | 模块特定配置 | 根据 `BKFLOW_MODULE_TYPE` 添加应用 |
| `local_settings.py` | 本地开发配置 | Django 5.x 补丁、禁用登录验证 |
| `.env` | 环境变量 | 所有环境变量配置 |

### 启动脚本

| 脚本 | 位置 | 说明 |
|------|------|------|
| `start-engine.ps1` | `scripts/` | Engine 服务启动脚本 |

---

## 📝 启动脚本完整内容

参见：`本地部署/scripts/start-engine.ps1`

---

## 🔗 参考文档

- `owner/需求/7、python升级到3.11/总结/celery-worker 问题处理.md` - 环境变量加载问题（Engine 和 Celery Worker 共享相同的问题）
- `.claude/memory/bkflow-technical-guide.md` - BKFlow 技术文档

---

## ⚠️ 注意事项

1. **必须使用启动脚本**：直接运行 `python manage.py runserver 8001` 会失败
2. **模块类型必须正确**：`BKFLOW_MODULE_TYPE=engine`（不是 `interface`）
3. **端口不要冲突**：Engine (8001) 和 Interface (8000) 使用不同端口
4. **依赖 Redis**：Engine 服务需要 Redis 用于 Celery（虽然不直接使用，但配置中引用）
5. **组件模型更新**：首次启动会更新所有组件和变量模型，这是正常现象

---

## 🔄 与其他服务的关系

### Engine 依赖的服务

- **MySQL**: 数据库（必需）
- **Redis**: Celery broker（必需）

### 依赖 Engine 的服务

- **Celery Worker**: 需要 Engine 提供的任务定义
- **Celery Beat**: 需要 Engine 提供的定时任务配置
- **Interface**: 通过 API 调用 Engine 的功能

### 建议启动顺序

1. **Interface** (8000) - 先启动后端 API
2. **Engine** (8001) - 再启动流程引擎
3. **Celery Worker** - 然后启动任务执行器
4. **Celery Beat** - 接着启动定时调度器
5. **Frontend** (9007) - 最后启动前端界面

---

**最后更新**: 2026-10-20  
**Python 版本**: 3.11.15  
**Django 版本**: 4.2.30
