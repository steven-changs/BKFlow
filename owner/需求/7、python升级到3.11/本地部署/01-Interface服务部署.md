# Interface 服务本地部署指南

**模块**: Interface (后端 API 服务)  
**端口**: 8000  
**模块类型**: `BKFLOW_MODULE_TYPE=interface`  
**启动脚本**: `scripts/start-interface.ps1`

---

## 📋 问题列表

### 问题 1: 登录重定向循环

**症状**：
```
INFO "GET /notice/announcements/ HTTP/1.1" 302 0
WARNING "GET /login/?c_url=http%3A//localhost%3A8000/notice/announcements/&app_code=bkflow HTTP/1.1" 404 25186
INFO "GET /notice/announcements/ HTTP/1.1" 302 0
(无限循环...)
```

**根本原因**：
1. `local_settings.py` 中定义了 `_setup_middleware()` 函数（下划线前缀）
2. Python 的 `from local_settings import *` 不会导入下划线开头的函数
3. 导致 `DisableLoginMiddleware` 从未被添加到中间件列表
4. 登录验证中间件仍然生效，强制所有请求重定向到 `/login/`

**解决方案**：

修改 `config/dev.py`，在导入 `local_settings` 后手动调用函数：

```python
# config/dev.py (约第 28 行)

try:
    from local_settings import *  # noqa
    # ✅ 手动调用中间件配置函数
    from local_settings import setup_middleware
    setup_middleware()
except ImportError:
    pass
```

同时修改 `local_settings.py`，去掉函数名的下划线：

```python
# local_settings.py (约第 107 行)

# ❌ 原来的函数名
# def _setup_middleware():

# ✅ 修改后的函数名（去掉下划线）
def setup_middleware():
    """修改中间件配置，禁用登录验证"""
    global MIDDLEWARE
    
    # 移除所有登录相关中间件
    MIDDLEWARE = [
        m for m in MIDDLEWARE
        if 'LoginRequired' not in m and 'CsrfView' not in m
    ]
    
    # 在第一个位置添加 DisableLoginMiddleware
    MIDDLEWARE.insert(0, 'local_settings.DisableLoginMiddleware')
    
    sys.stderr.write("[local_settings] 中间件配置完成：已添加 DisableLoginMiddleware\n")
    sys.stderr.flush()
```

**验证方法**：

```powershell
# 创建测试脚本 test_middleware_config.py
python test_middleware_config.py
```

预期输出：
```
✓ DisableLoginMiddleware present: True  ✅
⚠ LoginRequired middleware present: False  ✅
⚠ CSRF middleware present: False  ✅
```

**关键文件**：
- `config/dev.py` - 需要手动调用 `setup_middleware()`
- `local_settings.py` - 包含 `DisableLoginMiddleware` 和 `setup_middleware()` 函数

---

### 问题 2: Django 5.x 兼容性 - `_set_choices` 方法缺失

**症状**：
```json
{
  "result": false,
  "message": "'super' object has no attribute '_set_choices'",
  "code": 500
}
```

**错误堆栈**：
```python
File "django_filters/fields.py", line 264, in _set_choices
    super()._set_choices(value)
AttributeError: 'super' object has no attribute '_set_choices'
```

**根本原因**：
- Django 5.x 移除了内部 API `_set_choices()` 方法
- 第三方包 `django-filter` 依赖该方法
- 升级到 Django 5.x 后代码报错

**解决方案**：

在 `local_settings.py` 文件开头添加 Monkey Patch：

```python
# local_settings.py (第 37-77 行)

import sys

# ========================================
# Django 5.x 兼容性修复：_set_choices 方法
# ========================================

# 1. 修复 django.db.models.Field（模型字段）
from django.db.models import Field as ModelField

if not hasattr(ModelField, '_set_choices'):
    def _model_set_choices(self, choices):
        """Django 5.x 兼容性 shim：提供 _set_choices 方法（模型字段）"""
        self._choices = choices

    ModelField._set_choices = _model_set_choices
    sys.stderr.write("[local_settings] Django 5.x 兼容性补丁已应用（ModelField._set_choices）\n")
    sys.stderr.flush()

# 2. 修复 django.forms.fields.Field（表单字段）
from django.forms.fields import Field as FormField

if not hasattr(FormField, '_set_choices'):
    def _form_set_choices(self, choices):
        """Django 5.x 兼容性 shim：提供 _set_choices 方法（表单字段）"""
        self._choices = choices

    FormField._set_choices = _form_set_choices
    sys.stderr.write("[local_settings] Django 5.x 兼容性补丁已应用（FormField._set_choices）\n")
    sys.stderr.flush()
```

**验证方法**：

启动 Interface 服务后，日志应显示：
```
[local_settings] Django 5.x 兼容性补丁已应用（ModelField._set_choices）
[local_settings] Django 5.x 兼容性补丁已应用（FormField._set_choices）
```

访问任何 API 接口不应再报 `_set_choices` 错误。

---

## 🚀 启动步骤

### 方式 1: 使用启动脚本（推荐）

```powershell
# 在项目根目录执行
cd D:\program\project\BAK1\BKFlow

# 在新窗口启动
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd D:\program\project\BAK1\BKFlow; .\scripts\start-interface.ps1"
```

### 方式 2: 直接执行脚本

```powershell
cd D:\program\project\BAK1\BKFlow
.\scripts\start-interface.ps1
```

---

## ✅ 验证服务状态

### 检查端口是否监听

```powershell
Get-NetTCPConnection -LocalPort 8000 -State Listen -ErrorAction SilentlyContinue
```

预期输出：
```
LocalAddress  LocalPort  RemoteAddress  RemotePort  State
------------  ---------  -------------  ----------  -----
0.0.0.0       8000       0.0.0.0        0           Listen
```

### 访问测试接口

```powershell
# 测试健康检查
curl http://localhost:8000/healthz

# 测试 API
curl http://localhost:8000/api/
```

### 检查启动日志

启动成功后应看到：
```
====================================
BKFlow Interface Service
====================================

[OK] Loading .env file
[OK] Module type: interface
[OK] Port: 8000

[local_settings] 本地开发配置已加载
[local_settings] Django 5.x 兼容性补丁已应用（ModelField._set_choices）
[local_settings] Django 5.x 兼容性补丁已应用（FormField._set_choices）
[DisableLoginMiddleware] 已初始化 - 使用 FakeUser，不查询数据库
[local_settings] 已禁用 get_user_timezone API 调用
[local_settings] 中间件配置完成：已添加 DisableLoginMiddleware

Starting Interface service...
Django version 4.2.30, using settings 'config.dev'
Starting development server at http://0.0.0.0:8000/
Quit the server with CTRL-BREAK.
```

**关键检查点**：
- ✅ `[local_settings] 本地开发配置已加载`
- ✅ `Django 5.x 兼容性补丁已应用`
- ✅ `DisableLoginMiddleware 已初始化`
- ✅ `中间件配置完成`
- ✅ 没有出现 302 重定向循环

---

## 🐛 常见问题排查

### 问题: 仍然出现登录重定向

**排查步骤**：

1. 检查 `config/dev.py` 是否调用了 `setup_middleware()`
2. 检查启动日志是否有 `[local_settings] 中间件配置完成`
3. 运行测试脚本验证中间件配置：

```powershell
python test_middleware_config.py
```

### 问题: 仍然报 `_set_choices` 错误

**排查步骤**：

1. 检查 `local_settings.py` 是否在文件开头添加了兼容性补丁
2. 检查启动日志是否有 `Django 5.x 兼容性补丁已应用`
3. 确认补丁在导入 Django 模型之前执行

### 问题: Django 初始化失败

**错误信息**：
```
AttributeError: 'NoneType' object has no attribute 'format'
```

**原因**: 环境变量未加载

**解决方案**: 确保使用启动脚本，不要直接运行 `python manage.py runserver`

---

## 📁 相关文件

### 核心配置文件

| 文件 | 作用 | 关键配置 |
|------|------|----------|
| `config/dev.py` | 开发环境配置 | 导入 `local_settings` 并调用 `setup_middleware()` |
| `local_settings.py` | 本地开发配置 | Django 5.x 补丁、`DisableLoginMiddleware`、`setup_middleware()` |
| `.env` | 环境变量 | `BKFLOW_MODULE_TYPE=interface` |

### 启动脚本

| 脚本 | 位置 | 说明 |
|------|------|------|
| `start-interface.ps1` | `scripts/` | Interface 服务启动脚本 |

---

## 📝 启动脚本完整内容

参见：`本地部署/scripts/start-interface.ps1`

---

## 🔗 参考文档

- `owner/需求/7、python升级到3.11/总结/interface认证问题处理.md` - 详细的问题诊断过程
- `owner/需求/7、python升级到3.11/总结/Django5.x兼容性修复总结-2025-01.md` - Django 5.x 兼容性问题
- `.claude/INTERFACE_LOGIN_ISSUE.md` - Interface 登录问题文档

---

## ⚠️ 注意事项

1. **必须使用启动脚本**：不要直接运行 `python manage.py runserver`，否则环境变量不会加载
2. **`local_settings.py` 不要提交到版本控制**：该文件仅用于本地开发
3. **Django 5.x 补丁必须在文件开头**：确保在任何 Django 模型导入之前执行
4. **中间件顺序很重要**：`DisableLoginMiddleware` 必须在第一位

---

**最后更新**: 2026-10-20  
**Python 版本**: 3.11.15  
**Django 版本**: 4.2.30
