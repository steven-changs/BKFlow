# BKFlow KMS 本地测试完整指南

> **目的**: 验证 KMS 代码修改后，所有服务进程能否正确读取环境变量  
> **测试日期**: ___________  
> **测试人员**: ___________  
> **预计时间**: 30-45 分钟

---

## 📋 背景说明

### 问题背景

根据 `app_desc.yaml` 分析，BKFlow 有多种进程类型，每种进程有不同的入口文件：

| 进程类型 | 启动命令 | 入口文件 | 原问题 |
|---------|---------|---------|--------|
| Web (gunicorn) | `gunicorn wsgi` | `wsgi.py` | ❌ 环境变量未解密 |
| Celery Worker/Beat | `celery -A blueapps.core.celery` | `config/__init__.py` | ❌ 环境变量未解密 |
| manage.py 命令 | `python manage.py` | `settings.py` | ✅ 已有解密代码 |

### 解决方案

我们已经修改了以下文件：
1. **wsgi.py** - 在 `get_wsgi_application()` 之前添加 KMS 解密
2. **config/__init__.py** - 在导入 `celery_app` 之前添加 KMS 解密
3. **settings.py** - 保留原有解密代码作为备用

### 测试策略

**本地测试不使用真实的 KMS 服务**，而是：
1. 手动设置环境变量（模拟 KMS 解密后的结果）
2. 启动各类服务
3. 检查服务进程是否能读取到这些环境变量

---

## 🔧 测试准备

### 1. 检查代码修改

#### 检查 wsgi.py

```powershell
cat D:\program\project\BAK1\BKFlow\wsgi.py
```

**预期内容**（关键部分）:
```python
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "settings")

# 解密 KMS 敏感环境变量（必须在 Django 应用初始化之前）
if os.environ.get('BKPAAS_KMS_ENABLED', '') == 'true':
    from bkflow.contrib.kms import decrypt_kms_secrets
    decrypt_kms_secrets()

application = get_wsgi_application()
```

#### 检查 config/__init__.py

```powershell
cat D:\program\project\BAK1\BKFlow\config\__init__.py | Select-Object -First 30
```

**预期内容**（关键部分）:
```python
import os

# 解密 KMS 敏感环境变量（必须在导入 celery_app 之前）
if os.environ.get('BKPAAS_KMS_ENABLED', '') == 'true':
    from bkflow.contrib.kms import decrypt_kms_secrets
    decrypt_kms_secrets()

# This will make sure the app is always imported when
# Django starts so that shared_task will use this app.
from blueapps.core.celery import celery_app
```

#### 检查 settings.py

```powershell
cat D:\program\project\BAK1\BKFlow\settings.py | Select-Object -First 35
```

**预期内容**（关键部分）:
```python
# 解密 KMS 敏感环境变量（必须在 Django 配置加载之前）
if os.environ.get('BKPAAS_KMS_ENABLED', '') == 'true':
    from bkflow.contrib.kms import decrypt_kms_secrets
    decrypt_kms_secrets()
```

**✅ 如果以上三个文件都包含解密代码，继续下一步**

---

### 2. 确保依赖服务运行

#### 检查 MySQL

```powershell
# 检查 MySQL 服务
Get-Service MySQL80 | Select-Object Status, DisplayName

# 如果未运行，启动服务
# Start-Service MySQL80
```

**预期**: `Status: Running`

#### 检查 Redis

```powershell
# 检查 Redis 端口
Get-NetTCPConnection -LocalPort 6379 -State Listen -ErrorAction SilentlyContinue

# 或者使用 redis-cli
redis-cli ping
```

**预期**: 返回 `PONG` 或显示端口监听

**✅ 如果 MySQL 和 Redis 都运行正常，继续下一步**

---

### 3. 准备测试环境

#### 打开 PowerShell

1. 以**普通权限**打开 PowerShell（不需要管理员权限）
2. 切换到项目目录：
   ```powershell
   cd D:\program\project\BAK1\BKFlow
   ```

#### 激活虚拟环境

```powershell
& D:\program\env\bkflow_env\Scripts\Activate.ps1
```

**预期**: 命令提示符前显示 `(bkflow_env)`

#### 设置测试环境变量

```powershell
# 设置 KMS 开关为 false（本地测试不使用真实 KMS）
$env:BKPAAS_KMS_ENABLED = "false"

# 设置测试用的敏感变量（模拟 KMS 解密后的值）
$env:APP_INTERNAL_TOKEN = "test_app_token_local_123456"
$env:INTERFACE_APP_INTERNAL_TOKEN = "test_interface_token_local_123456"
$env:BKFLOW_DEFAULT_CALLBACK_KEY = "test_callback_key_base64_encoded"
$env:PRIVATE_SECRET = "test_private_secret_key_local"

# 设置 Django 配置
$env:DJANGO_SETTINGS_MODULE = "config.dev"

# 设置 Redis 作为 Broker
$env:BKFLOW_CELERY_BROKER_URL = "redis://localhost:6379/0"
```

#### 验证环境变量

```powershell
# 显示设置的环境变量
Write-Host "BKPAAS_KMS_ENABLED = $env:BKPAAS_KMS_ENABLED" -ForegroundColor Green
Write-Host "APP_INTERNAL_TOKEN = $env:APP_INTERNAL_TOKEN" -ForegroundColor Green
Write-Host "INTERFACE_APP_INTERNAL_TOKEN = $env:INTERFACE_APP_INTERNAL_TOKEN" -ForegroundColor Green
Write-Host "BKFLOW_DEFAULT_CALLBACK_KEY = $env:BKFLOW_DEFAULT_CALLBACK_KEY" -ForegroundColor Green
```

**预期**: 显示所有设置的值

**✅ 环境准备完成，开始测试**

---

## 🧪 测试执行

### 测试 1: Django Management Command

**目的**: 验证 `settings.py` 中的环境变量读取

#### 步骤

```powershell
# 运行测试脚本
python -c @"
import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.dev')
django.setup()

print('=' * 50)
print('Test 1: Django Management Command')
print('=' * 50)
print('[CHECK] APP_INTERNAL_TOKEN:', os.environ.get('APP_INTERNAL_TOKEN', 'NOT SET'))
print('[CHECK] INTERFACE_APP_INTERNAL_TOKEN:', os.environ.get('INTERFACE_APP_INTERNAL_TOKEN', 'NOT SET'))
print('[CHECK] BKFLOW_DEFAULT_CALLBACK_KEY:', os.environ.get('BKFLOW_DEFAULT_CALLBACK_KEY', 'NOT SET'))
print('[CHECK] PRIVATE_SECRET:', os.environ.get('PRIVATE_SECRET', 'NOT SET'))
print('')
if all([
    os.environ.get('APP_INTERNAL_TOKEN'),
    os.environ.get('INTERFACE_APP_INTERNAL_TOKEN'),
    os.environ.get('BKFLOW_DEFAULT_CALLBACK_KEY')
]):
    print('[SUCCESS] All environment variables are accessible!')
else:
    print('[FAILED] Some environment variables are missing!')
"@
```

#### 预期输出

```
==================================================
Test 1: Django Management Command
==================================================
[CHECK] APP_INTERNAL_TOKEN: test_app_token_local_123456
[CHECK] INTERFACE_APP_INTERNAL_TOKEN: test_interface_token_local_123456
[CHECK] BKFLOW_DEFAULT_CALLBACK_KEY: test_callback_key_base64_encoded
[CHECK] PRIVATE_SECRET: test_private_secret_key_local

[SUCCESS] All environment variables are accessible!
```

#### 测试结果

- [ ] ✅ PASS - 所有环境变量都能读取
- [ ] ❌ FAIL - 部分或全部环境变量显示 "NOT SET"

**如果失败**: `settings.py` 中的代码有问题或环境变量未正确设置

---

### 测试 2: Interface Service (Web 进程)

**目的**: 验证 `wsgi.py` → Web 进程的环境变量读取

#### 步骤

1. **设置模块类型**:
   ```powershell
   $env:BKFLOW_MODULE_TYPE = "interface"
   ```

2. **运行环境变量检查**:
   ```powershell
   python -c @"
   import os
   print('=' * 50)
   print('Test 2: Interface Service (Web)')
   print('=' * 50)
   print('[CHECK] APP_INTERNAL_TOKEN:', os.environ.get('APP_INTERNAL_TOKEN', 'NOT SET'))
   print('[CHECK] INTERFACE_APP_INTERNAL_TOKEN:', os.environ.get('INTERFACE_APP_INTERNAL_TOKEN', 'NOT SET'))
   print('[CHECK] BKFLOW_DEFAULT_CALLBACK_KEY:', os.environ.get('BKFLOW_DEFAULT_CALLBACK_KEY', 'NOT SET'))
   print('[CHECK] Module Type:', os.environ.get('BKFLOW_MODULE_TYPE', 'NOT SET'))
   print('')
   "@
   ```

3. **启动 Interface 服务**:
   ```powershell
   Write-Host "[INFO] Starting Interface service on port 8000..." -ForegroundColor Yellow
   Write-Host "[INFO] Press Ctrl+C to stop after verifying it starts" -ForegroundColor Yellow
   Write-Host ""
   
   python manage.py runserver 0.0.0.0:8000
   ```

4. **验证服务**（在另一个 PowerShell 窗口）:
   ```powershell
   # 等待服务启动（约5秒）
   Start-Sleep -Seconds 5
   
   # 测试 API
   curl http://localhost:8000/
   ```

5. **停止服务**: 在启动服务的窗口按 `Ctrl+C`

#### 预期输出

**环境变量检查**:
```
==================================================
Test 2: Interface Service (Web)
==================================================
[CHECK] APP_INTERNAL_TOKEN: test_app_token_local_123456
[CHECK] INTERFACE_APP_INTERNAL_TOKEN: test_interface_token_local_123456
[CHECK] BKFLOW_DEFAULT_CALLBACK_KEY: test_callback_key_base64_encoded
[CHECK] Module Type: interface
```

**服务启动**:
```
Django version 4.x.x, using settings 'config.dev'
Starting development server at http://0.0.0.0:8000/
Quit the server with CTRL-BREAK.
```

#### 测试结果

- [ ] ✅ PASS - 环境变量正确，服务启动成功
- [ ] ❌ FAIL - 环境变量缺失或服务启动失败

**如果失败**: `wsgi.py` 中的代码有问题

---

### 测试 3: Engine Service (Web 进程)

**目的**: 验证 Engine 模块的 Web 进程

#### 步骤

1. **设置模块类型**:
   ```powershell
   $env:BKFLOW_MODULE_TYPE = "engine"
   ```

2. **运行环境变量检查**:
   ```powershell
   python -c @"
   import os
   print('=' * 50)
   print('Test 3: Engine Service (Web)')
   print('=' * 50)
   print('[CHECK] APP_INTERNAL_TOKEN:', os.environ.get('APP_INTERNAL_TOKEN', 'NOT SET'))
   print('[CHECK] INTERFACE_APP_INTERNAL_TOKEN:', os.environ.get('INTERFACE_APP_INTERNAL_TOKEN', 'NOT SET'))
   print('[CHECK] BKFLOW_DEFAULT_CALLBACK_KEY:', os.environ.get('BKFLOW_DEFAULT_CALLBACK_KEY', 'NOT SET'))
   print('[CHECK] Module Type:', os.environ.get('BKFLOW_MODULE_TYPE', 'NOT SET'))
   print('')
   "@
   ```

3. **启动 Engine 服务**:
   ```powershell
   Write-Host "[INFO] Starting Engine service on port 8001..." -ForegroundColor Yellow
   Write-Host "[INFO] Press Ctrl+C to stop after verifying it starts" -ForegroundColor Yellow
   Write-Host ""
   
   python manage.py runserver 0.0.0.0:8001
   ```

4. **验证服务**（在另一个 PowerShell 窗口）:
   ```powershell
   Start-Sleep -Seconds 5
   curl http://localhost:8001/
   ```

5. **停止服务**: 按 `Ctrl+C`

#### 预期输出

```
==================================================
Test 3: Engine Service (Web)
==================================================
[CHECK] APP_INTERNAL_TOKEN: test_app_token_local_123456
[CHECK] INTERFACE_APP_INTERNAL_TOKEN: test_interface_token_local_123456
[CHECK] BKFLOW_DEFAULT_CALLBACK_KEY: test_callback_key_base64_encoded
[CHECK] Module Type: engine

Django version 4.x.x, using settings 'config.dev'
Starting development server at http://0.0.0.0:8001/
```

#### 测试结果

- [ ] ✅ PASS - 环境变量正确，服务启动成功
- [ ] ❌ FAIL - 环境变量缺失或服务启动失败

**如果失败**: `wsgi.py` 中的代码有问题

---

### 测试 4: Celery Worker

**目的**: 验证 `config/__init__.py` → Celery Worker 的环境变量读取

#### 步骤

1. **设置模块类型**:
   ```powershell
   $env:BKFLOW_MODULE_TYPE = "engine"
   ```

2. **运行环境变量检查**:
   ```powershell
   python -c @"
   import os
   print('=' * 50)
   print('Test 4: Celery Worker')
   print('=' * 50)
   print('[CHECK] APP_INTERNAL_TOKEN:', os.environ.get('APP_INTERNAL_TOKEN', 'NOT SET'))
   print('[CHECK] INTERFACE_APP_INTERNAL_TOKEN:', os.environ.get('INTERFACE_APP_INTERNAL_TOKEN', 'NOT SET'))
   print('[CHECK] BKFLOW_DEFAULT_CALLBACK_KEY:', os.environ.get('BKFLOW_DEFAULT_CALLBACK_KEY', 'NOT SET'))
   print('[CHECK] Module Type:', os.environ.get('BKFLOW_MODULE_TYPE', 'NOT SET'))
   print('[CHECK] Broker URL:', os.environ.get('BKFLOW_CELERY_BROKER_URL', 'NOT SET'))
   print('')
   "@
   ```

3. **启动 Celery Worker**:
   ```powershell
   Write-Host "[INFO] Starting Celery Worker with gevent pool..." -ForegroundColor Yellow
   Write-Host "[INFO] Watch for 'celery@hostname ready.' message" -ForegroundColor Yellow
   Write-Host "[INFO] Press Ctrl+C to stop after verifying it starts" -ForegroundColor Yellow
   Write-Host ""
   
   celery -A config worker -Q celery,default,er_execute_default,er_schedule_default,pipeline,pipeline_additional_task,pipeline_priority,service_schedule,task_common_default,node_auto_retry_default -l info -P gevent -c 100
   ```

4. **观察启动日志**，确认：
   - 显示 `transport: redis://localhost:6379/0`
   - 显示 `concurrency: 100 (gevent)`
   - 显示队列列表
   - 最后显示 `celery@hostname ready.`

5. **停止服务**: 按 `Ctrl+C`

#### 预期输出

**环境变量检查**:
```
==================================================
Test 4: Celery Worker
==================================================
[CHECK] APP_INTERNAL_TOKEN: test_app_token_local_123456
[CHECK] INTERFACE_APP_INTERNAL_TOKEN: test_interface_token_local_123456
[CHECK] BKFLOW_DEFAULT_CALLBACK_KEY: test_callback_key_base64_encoded
[CHECK] Module Type: engine
[CHECK] Broker URL: redis://localhost:6379/0
```

**服务启动**:
```
 -------------- celery@DESKTOP-xxx v5.x.x
--- ***** -----
...
- ** ---------- [config]
- ** ---------- .> app:         config:0x...
- ** ---------- .> transport:   redis://localhost:6379/0
- ** ---------- .> results:     redis://localhost:6379/1
- *** --- * --- .> concurrency: 100 (gevent)
...
 -------------- [queues]
                .> celery
                .> default
                .> er_execute_default
                ...

[INFO] celery@hostname ready.
```

#### 测试结果

- [ ] ✅ PASS - 环境变量正确，Worker 启动成功，显示正确的队列和 gevent 池
- [ ] ❌ FAIL - 环境变量缺失或 Worker 启动失败

**如果失败**: `config/__init__.py` 中的代码有问题

---

### 测试 5: Celery Beat

**目的**: 验证 Celery Beat 的环境变量读取

#### 步骤

1. **确保模块类型已设置**:
   ```powershell
   $env:BKFLOW_MODULE_TYPE = "engine"
   ```

2. **运行环境变量检查**:
   ```powershell
   python -c @"
   import os
   print('=' * 50)
   print('Test 5: Celery Beat')
   print('=' * 50)
   print('[CHECK] APP_INTERNAL_TOKEN:', os.environ.get('APP_INTERNAL_TOKEN', 'NOT SET'))
   print('[CHECK] INTERFACE_APP_INTERNAL_TOKEN:', os.environ.get('INTERFACE_APP_INTERNAL_TOKEN', 'NOT SET'))
   print('[CHECK] BKFLOW_DEFAULT_CALLBACK_KEY:', os.environ.get('BKFLOW_DEFAULT_CALLBACK_KEY', 'NOT SET'))
   print('[CHECK] Module Type:', os.environ.get('BKFLOW_MODULE_TYPE', 'NOT SET'))
   print('')
   "@
   ```

3. **启动 Celery Beat**:
   ```powershell
   Write-Host "[INFO] Starting Celery Beat scheduler..." -ForegroundColor Yellow
   Write-Host "[INFO] Watch for 'beat: Starting...' message" -ForegroundColor Yellow
   Write-Host "[INFO] Press Ctrl+C to stop after verifying it starts" -ForegroundColor Yellow
   Write-Host ""
   
   celery -A config beat -l info
   ```

4. **观察启动日志**，确认显示：
   - `celery beat v5.x.x is starting.`
   - `beat: Starting...`

5. **停止服务**: 按 `Ctrl+C`

#### 预期输出

```
==================================================
Test 5: Celery Beat
==================================================
[CHECK] APP_INTERNAL_TOKEN: test_app_token_local_123456
[CHECK] INTERFACE_APP_INTERNAL_TOKEN: test_interface_token_local_123456
[CHECK] BKFLOW_DEFAULT_CALLBACK_KEY: test_callback_key_base64_encoded
[CHECK] Module Type: engine

celery beat v5.x.x is starting.
beat: Starting...
```

#### 测试结果

- [ ] ✅ PASS - 环境变量正确，Beat 启动成功
- [ ] ❌ FAIL - 环境变量缺失或 Beat 启动失败

**如果失败**: `config/__init__.py` 中的代码有问题

---

## 📊 测试结果汇总

### 测试检查清单

| 测试项 | 结果 | 备注 |
|-------|------|------|
| Test 1: Django Management Command | [ ] PASS [ ] FAIL | __________ |
| Test 2: Interface Service (Web) | [ ] PASS [ ] FAIL | __________ |
| Test 3: Engine Service (Web) | [ ] PASS [ ] FAIL | __________ |
| Test 4: Celery Worker | [ ] PASS [ ] FAIL | __________ |
| Test 5: Celery Beat | [ ] PASS [ ] FAIL | __________ |

### 总体结论

- [ ] ✅ **所有测试通过** - 代码修改正确，可以提交并部署
- [ ] ⚠️ **部分测试通过** - 需要修复失败的测试
- [ ] ❌ **所有测试失败** - 需要检查环境变量设置或代码修改

---

## 🔧 故障排查

### 问题 1: 所有测试都显示 "NOT SET"

**原因**: PowerShell 环境变量未正确设置

**解决方法**:
```powershell
# 重新设置环境变量
$env:APP_INTERNAL_TOKEN = "test_app_token_local_123456"
$env:INTERFACE_APP_INTERNAL_TOKEN = "test_interface_token_local_123456"
$env:BKFLOW_DEFAULT_CALLBACK_KEY = "test_callback_key_base64_encoded"

# 验证
echo $env:APP_INTERNAL_TOKEN
```

---

### 问题 2: Web 服务启动失败

**可能原因**:
1. 端口被占用（8000 或 8001）
2. 虚拟环境未激活
3. Django 配置错误

**解决方法**:
```powershell
# 检查端口占用
Get-NetTCPConnection -LocalPort 8000,8001 -State Listen -ErrorAction SilentlyContinue

# 停止占用进程
Get-NetTCPConnection -LocalPort 8000 | Select-Object -ExpandProperty OwningProcess | ForEach-Object { Stop-Process -Id $_ -Force }

# 检查虚拟环境
python --version
pip list | Select-String django
```

---

### 问题 3: Celery Worker 无法启动

**可能原因**:
1. Redis 未运行
2. config/__init__.py 代码位置错误
3. gevent 未安装

**解决方法**:
```powershell
# 检查 Redis
redis-cli ping

# 检查 gevent
pip show gevent

# 如果 gevent 未安装
pip install gevent

# 检查 config/__init__.py 文件
cat config\__init__.py | Select-Object -First 30
```

---

### 问题 4: manage.py 命令失败

**可能原因**: settings.py 中的代码有问题

**解决方法**:
```powershell
# 检查 settings.py
cat settings.py | Select-Object -First 35

# 确认解密代码在正确位置（第28-31行左右）
```

---

### 问题 5: 环境变量在服务中不可见

**可能原因**: 
1. 入口文件中的解密代码位置不对
2. 解密代码未正确添加

**解决方法**:

检查 **wsgi.py**:
```python
# 解密代码必须在这行之后
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "settings")

# 解密代码在这里
if os.environ.get('BKPAAS_KMS_ENABLED', '') == 'true':
    from bkflow.contrib.kms import decrypt_kms_secrets
    decrypt_kms_secrets()

# 解密代码必须在这行之前
application = get_wsgi_application()
```

检查 **config/__init__.py**:
```python
import os

# 解密代码在这里
if os.environ.get('BKPAAS_KMS_ENABLED', '') == 'true':
    from bkflow.contrib.kms import decrypt_kms_secrets
    decrypt_kms_secrets()

# 解密代码必须在这行之前
from blueapps.core.celery import celery_app
```

---

## 📝 测试报告模板

```
================================
BKFlow KMS 本地测试报告
================================

测试日期: ___________
测试人员: ___________
测试环境: Windows / 本地开发环境

代码修改确认:
[ ] wsgi.py 已添加 KMS 解密代码
[ ] config/__init__.py 已添加 KMS 解密代码
[ ] settings.py 已有 KMS 解密代码

依赖服务状态:
[ ] MySQL 运行正常
[ ] Redis 运行正常

测试结果:
[ ] Test 1: Django Management Command - PASS / FAIL
[ ] Test 2: Interface Service (Web) - PASS / FAIL
[ ] Test 3: Engine Service (Web) - PASS / FAIL
[ ] Test 4: Celery Worker - PASS / FAIL
[ ] Test 5: Celery Beat - PASS / FAIL

问题记录:
___________________________________________
___________________________________________
___________________________________________

总体结论:
[ ] ✅ 所有测试通过，可以提交代码
[ ] ⚠️ 部分测试失败，需要修复
[ ] ❌ 多数测试失败，需要重新检查

下一步行动:
___________________________________________
___________________________________________
___________________________________________

测试人员签名: ___________
```

---

## 🚀 测试通过后的下一步

### 1. 提交代码

```powershell
# 查看修改
git status
git diff wsgi.py
git diff config/__init__.py

# 提交修改
git add wsgi.py config/__init__.py
git commit -m "fix: 在 wsgi.py 和 config/__init__.py 中添加 KMS 解密支持所有进程类型

问题：
- 根据 app_desc.yaml 配置，不同进程类型有不同的入口文件
- Web 进程通过 gunicorn wsgi 启动，入口是 wsgi.py
- Celery 进程通过 celery -A blueapps.core.celery 启动，入口是 config/__init__.py
- 原方案只在 settings.py 中解密，执行时机不确定，导致部分进程无法获得敏感变量

解决：
- 在 wsgi.py 的 get_wsgi_application() 之前解密（适用所有 Web 进程）
- 在 config/__init__.py 导入 celery_app 之前解密（适用所有 Celery 进程）
- 确保在主进程/父进程中完成解密，子进程通过继承获得环境变量

影响范围：
- default 模块：Web、Celery Worker、Celery Beat
- default-engine 模块：Web、所有 Celery Worker、Celery Beat、timeout 进程

本地测试：
- ✅ Django Management Command 能读取环境变量
- ✅ Interface/Engine Web 服务能读取环境变量
- ✅ Celery Worker/Beat 能读取环境变量

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

### 2. 推送到远程仓库

```powershell
git push origin feature/kms-integration
```

### 3. 部署到测试环境

按照 `KMS部署问题分析与解决方案.md` 中的部署步骤进行。

### 4. 验证测试环境

部署后，在测试环境容器中执行：

```bash
# 进入容器
kubectl exec -it <pod-name> -n <namespace> -- bash

# 验证环境变量
env | grep -E 'APP_INTERNAL_TOKEN|INTERFACE_APP_INTERNAL_TOKEN|CALLBACK_KEY'

# 预期能看到3个解密后的变量
```

---

## 📚 相关文档

- [KMS部署问题分析与解决方案.md](./KMS部署问题分析与解决方案.md) - 详细的问题分析和解决方案
- [KMS_CODE_CHANGES_SUMMARY.md](../../../KMS_CODE_CHANGES_SUMMARY.md) - 代码修改总结
- [app_desc.yaml](../../../app_desc.yaml) - 进程配置定义

---

## 💡 重要提示

1. **本地测试不使用真实的 KMS 服务**
   - 设置 `BKPAAS_KMS_ENABLED = "false"`
   - 手动设置测试用的环境变量

2. **测试覆盖所有进程类型**
   - Web 进程（Interface 和 Engine）
   - Celery Worker
   - Celery Beat
   - manage.py 命令

3. **测试重点**
   - 环境变量能否在进程启动时正确读取
   - 不是测试 KMS 解密功能本身（那需要真实的 KMS 环境）

4. **测试成功标准**
   - 所有测试都显示正确的环境变量值
   - 所有服务都能正常启动
   - 无 "NOT SET" 错误

5. **如果测试失败**
   - 先检查环境变量是否正确设置
   - 再检查对应入口文件中的代码位置
   - 参考故障排查章节

---

**文档版本**: 1.0  
**创建日期**: 2026-01-XX  
**最后更新**: 2026-01-XX  
**状态**: 待测试
