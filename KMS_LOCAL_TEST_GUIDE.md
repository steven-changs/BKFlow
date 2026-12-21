# KMS 本地测试指南

> **目的**: 在本地环境测试所有服务是否能正确读取注入的环境变量，验证 KMS 解密代码的位置是否正确

---

## 📋 测试准备

### 1. 确保服务正常运行

- ✅ MySQL (端口 3306)
- ✅ Redis (端口 6379)

### 2. 测试脚本

已创建测试脚本：`scripts\test-kms-local.ps1`

---

## 🧪 测试方案

### 测试原理

**本地测试不使用真实的 KMS 服务**，而是：
1. 手动设置环境变量（模拟 KMS 解密后的结果）
2. 启动各类服务
3. 检查服务进程是否能读取到这些环境变量

**关键环境变量**:
```powershell
$env:BKPAAS_KMS_ENABLED = "false"  # 本地测试设为 false
$env:APP_INTERNAL_TOKEN = "test_app_internal_token_123456"
$env:INTERFACE_APP_INTERNAL_TOKEN = "test_interface_token_123456"
$env:BKFLOW_DEFAULT_CALLBACK_KEY = "test_callback_key_base64_encoded_value"
```

### 测试覆盖范围

| 服务类型 | 入口文件 | 预期结果 |
|---------|---------|---------|
| Interface (Web) | `wsgi.py` → `settings.py` | ✅ 能读到环境变量 |
| Engine (Web) | `wsgi.py` → `settings.py` | ✅ 能读到环境变量 |
| Celery Worker | `config/__init__.py` → `settings.py` | ✅ 能读到环境变量 |
| Celery Beat | `config/__init__.py` → `settings.py` | ✅ 能读到环境变量 |
| manage.py 命令 | `settings.py` | ✅ 能读到环境变量 |

---

## 🚀 测试步骤

### 测试 1: Django Management Command

**目的**: 验证 `settings.py` 中的环境变量读取

```powershell
.\scripts\test-kms-local.ps1 -Service manage
```

**预期输出**:
```
[CHECK] APP_INTERNAL_TOKEN: test_app_internal_token_123456
[CHECK] INTERFACE_APP_INTERNAL_TOKEN: test_interface_token_123456
[CHECK] BKFLOW_DEFAULT_CALLBACK_KEY: test_callback_key_base64_encoded_value
[SUCCESS] Django shell can access environment variables!
```

**如果失败**: settings.py 中的代码有问题

---

### 测试 2: Interface Service (Web)

**目的**: 验证 `wsgi.py` → Web 进程的环境变量读取

```powershell
.\scripts\test-kms-local.ps1 -Service interface
```

**预期输出**:
```
[CHECK] APP_INTERNAL_TOKEN: test_app_internal_token_123456
[CHECK] INTERFACE_APP_INTERNAL_TOKEN: test_interface_token_123456
[CHECK] BKFLOW_DEFAULT_CALLBACK_KEY: test_callback_key_base64_encoded_value
[CHECK] Module Type: interface

Django version 4.x.x, using settings 'config.dev'
Starting development server at http://0.0.0.0:8000/
```

**验证方法**:
1. 服务启动后，打开另一个 PowerShell 窗口
2. 运行：
   ```powershell
   curl http://localhost:8000/api/healthz/
   ```
3. 检查服务日志，确认无认证错误

**如果失败**: wsgi.py 中的代码有问题

---

### 测试 3: Engine Service (Web)

**目的**: 验证 Engine 模块的 Web 进程

```powershell
.\scripts\test-kms-local.ps1 -Service engine
```

**预期输出**:
```
[CHECK] APP_INTERNAL_TOKEN: test_app_internal_token_123456
[CHECK] INTERFACE_APP_INTERNAL_TOKEN: test_interface_token_123456
[CHECK] BKFLOW_DEFAULT_CALLBACK_KEY: test_callback_key_base64_encoded_value
[CHECK] Module Type: engine

Django version 4.x.x, using settings 'config.dev'
Starting development server at http://0.0.0.0:8001/
```

**验证方法**:
```powershell
curl http://localhost:8001/api/healthz/
```

**如果失败**: wsgi.py 中的代码有问题

---

### 测试 4: Celery Worker

**目的**: 验证 `config/__init__.py` → Celery Worker 的环境变量读取

```powershell
.\scripts\test-kms-local.ps1 -Service celery-worker
```

**预期输出**:
```
[CHECK] APP_INTERNAL_TOKEN: test_app_internal_token_123456
[CHECK] INTERFACE_APP_INTERNAL_TOKEN: test_interface_token_123456
[CHECK] BKFLOW_DEFAULT_CALLBACK_KEY: test_callback_key_base64_encoded_value
[CHECK] Module Type: engine
[CHECK] Broker URL: redis://localhost:6379/0

 -------------- celery@DESKTOP-xxx v5.x.x
--- ***** -----
-- ******* ---- Windows-xxx
...
.> transport:   redis://localhost:6379/0
.> concurrency: 100 (gevent)
...
[queues]
  .> celery
  .> default
  .> er_execute_default
  ...
```

**验证方法**:
1. Worker 启动后，检查日志中是否显示正确的队列
2. 创建一个测试任务，观察是否能正常执行

**如果失败**: config/__init__.py 中的代码有问题

---

### 测试 5: Celery Beat

**目的**: 验证 Celery Beat 的环境变量读取

```powershell
.\scripts\test-kms-local.ps1 -Service celery-beat
```

**预期输出**:
```
[CHECK] APP_INTERNAL_TOKEN: test_app_internal_token_123456
[CHECK] INTERFACE_APP_INTERNAL_TOKEN: test_interface_token_123456
[CHECK] BKFLOW_DEFAULT_CALLBACK_KEY: test_callback_key_base64_encoded_value
[CHECK] Module Type: engine

celery beat v5.x.x is starting.
```

**如果失败**: config/__init__.py 中的代码有问题

---

## ✅ 测试检查清单

### 所有测试都应该通过

- [ ] Django Management Command - 能读取环境变量
- [ ] Interface Service (8000) - 能读取环境变量并启动
- [ ] Engine Service (8001) - 能读取环境变量并启动
- [ ] Celery Worker - 能读取环境变量并正常启动
- [ ] Celery Beat - 能读取环境变量并正常启动

### 如果某个测试失败

1. **检查对应的入口文件**：
   - Web 进程失败 → 检查 `wsgi.py`
   - Celery 进程失败 → 检查 `config/__init__.py`
   - manage.py 失败 → 检查 `settings.py`

2. **确认代码位置正确**：
   ```python
   # wsgi.py - 必须在 get_wsgi_application() 之前
   os.environ.setdefault("DJANGO_SETTINGS_MODULE", "settings")
   # KMS 解密代码在这里
   application = get_wsgi_application()
   
   # config/__init__.py - 必须在导入 celery_app 之前
   import os
   # KMS 解密代码在这里
   from blueapps.core.celery import celery_app
   ```

3. **检查环境变量是否正确设置**：
   ```powershell
   # 在启动服务前运行
   $env:APP_INTERNAL_TOKEN
   $env:INTERFACE_APP_INTERNAL_TOKEN
   $env:BKFLOW_DEFAULT_CALLBACK_KEY
   ```

---

## 🎯 测试成功标准

### 1. 环境变量检查通过

所有服务启动前的环境变量检查都显示：
```
[CHECK] APP_INTERNAL_TOKEN: test_app_internal_token_123456
[CHECK] INTERFACE_APP_INTERNAL_TOKEN: test_interface_token_123456
[CHECK] BKFLOW_DEFAULT_CALLBACK_KEY: test_callback_key_base64_encoded_value
```

### 2. 服务启动成功

- Web 服务能监听端口（8000/8001）
- Celery Worker 显示队列列表
- Celery Beat 正常启动调度器

### 3. 功能测试通过

- API 调用不返回认证错误
- 创建流程任务能正常执行
- Celery 任务不卡住

---

## 🔧 故障排查

### 问题 1: 环境变量为 "NOT SET"

**原因**: PowerShell 环境变量未正确设置

**解决**:
```powershell
# 手动设置环境变量
$env:APP_INTERNAL_TOKEN = "test_app_internal_token_123456"
$env:INTERFACE_APP_INTERNAL_TOKEN = "test_interface_token_123456"
$env:BKFLOW_DEFAULT_CALLBACK_KEY = "test_callback_key_base64_encoded_value"

# 验证
echo $env:APP_INTERNAL_TOKEN
```

### 问题 2: Celery Worker 启动失败

**可能原因**:
1. Redis 未启动
2. config/__init__.py 中的解密代码位置错误

**解决**:
```powershell
# 检查 Redis
redis-cli ping

# 检查 config/__init__.py 中的代码顺序
# 必须在 "from blueapps.core.celery import celery_app" 之前
```

### 问题 3: Web 服务启动但无法访问

**可能原因**: 端口被占用

**解决**:
```powershell
# 检查端口占用
Get-NetTCPConnection -LocalPort 8000,8001 -State Listen

# 停止占用进程
Get-Process -Id <PID> | Stop-Process -Force
```

---

## 📝 测试记录模板

```
测试日期: ___________
测试人员: ___________

[ ] Test 1: Django Management Command
    结果: PASS / FAIL
    备注: ___________

[ ] Test 2: Interface Service
    结果: PASS / FAIL
    备注: ___________

[ ] Test 3: Engine Service
    结果: PASS / FAIL
    备注: ___________

[ ] Test 4: Celery Worker
    结果: PASS / FAIL
    备注: ___________

[ ] Test 5: Celery Beat
    结果: PASS / FAIL
    备注: ___________

总结:
✅ 所有测试通过，代码修改正确
❌ 存在失败测试，需要修复: ___________
```

---

## 🚀 下一步

本地测试全部通过后：
1. 提交代码到 Git
2. 部署到测试环境
3. 在测试环境容器中验证真实的 KMS 解密
4. 按照 `KMS部署问题分析与解决方案.md` 中的验证步骤检查

---

**测试脚本**: `scripts\test-kms-local.ps1`  
**相关文档**: 
- `KMS_CODE_CHANGES_SUMMARY.md`
- `owner\需求\8、KMS\KMS部署问题分析与解决方案.md`
