# BKFlow 关闭 KMS 验证方案

> **目的**: 验证在不开启 KMS 的情况下，应用是否能正常运行  
> **执行时间**: 2026-10-21  
> **执行者**: 在新会话中执行

---

## 📋 前提条件

- ✅ 当前 KMS 方案的代码已提交但**未部署**
- ✅ 平台 KMS 开关已关闭（或即将关闭）

---

## 🔄 步骤 1：恢复原始配置文件

### 1.1 恢复 app_desc.yaml

```bash
cd D:\program\project\BAK1\BKFlow

# 恢复备份
cp owner/需求/8、KMS/app_desc.yaml.backup app_desc.yaml

# 确认恢复成功
git diff app_desc.yaml | head -50
```

**预期**：应该看到恢复了敏感变量的明文定义

---

## 🔄 步骤 2：回退代码修改

### 2.1 回退 wsgi.py（移除 KMS 解密代码）

打开 `wsgi.py`，删除以下行：

```python
# 删除这几行（第 36-39 行）
# 解密 KMS 敏感环境变量（必须在 Django 应用初始化之前）
if os.environ.get('BKPAAS_KMS_ENABLED', '') == 'true':
    from bkflow.contrib.kms import decrypt_kms_secrets
    decrypt_kms_secrets()
```

**或者直接从 git 恢复**：
```bash
git checkout HEAD -- wsgi.py
```

### 2.2 删除 celery_app.py

```bash
# 删除新创建的文件
rm celery_app.py

# 或重命名备份
mv celery_app.py celery_app.py.kms_backup
```

### 2.3 恢复 app_desc.yaml 的 celery 命令

确认 `app_desc.yaml` 中的 celery 命令都是：
```yaml
celery -A blueapps.core.celery worker ...
celery -A blueapps.core.celery beat ...
```

**而不是**：
```yaml
celery -A celery_app worker ...  # ← 这是 KMS 方案的
```

---

## 🔄 步骤 3：配置平台环境变量（明文方式）

### 3.1 default 模块环境变量

**进入**: 蓝鲸开发者中心 → BKFlow → default 模块 → 环境变量配置

**配置以下变量** ❌ **不要勾选"敏感"**：

```bash
APP_INTERNAL_TOKEN=df1da1fc5b134858b0743838d7db256b
DEFAULT_ENGINE_APP_INTERNAL_TOKEN=a35230d7a282485dba66a867e07d8125
BKFLOW_DEFAULT_CALLBACK_KEY=jbSH1_3PFsM8WRZZpUXJPhlJuvuA44A7Ov0nPhFk5ZY=
CSRF_TRUSTED_ORIGINS=https://apps.paas3-dev.bktencent.com
```

### 3.2 default-engine 模块环境变量

**进入**: 蓝鲸开发者中心 → BKFlow → default-engine 模块 → 环境变量配置

**配置以下变量** ❌ **不要勾选"敏感"**：

```bash
APP_INTERNAL_TOKEN=a35230d7a282485dba66a867e07d8125
INTERFACE_APP_INTERNAL_TOKEN=df1da1fc5b134858b0743838d7db256b
BKFLOW_DEFAULT_CALLBACK_KEY=jbSH1_3PFsM8WRZZpUXJPhlJuvuA44A7Ov0nPhFk5ZY=
CSRF_TRUSTED_ORIGINS=https://apps.paas3-dev.bktencent.com
```

**注意**：
- ❌ 不勾选"敏感"
- ⚠️ 如果之前勾选了"敏感"，需要先删除变量，再重新添加（不勾选）

---

## 🔄 步骤 4：确认 KMS 开关状态

**联系平台管理员确认**：
- ✅ 应用的 KMS 特性已关闭
- ✅ 或平台的 `PAAS_SAAS_KMS_ENABLED` 已关闭

---

## 🔄 步骤 5：提交代码并部署

### 5.1 提交回退后的代码

```bash
git status

# 应该看到：
# modified: app_desc.yaml (恢复原始)
# modified: wsgi.py (移除 KMS 代码)
# deleted: celery_app.py (如果用 git rm)

git add app_desc.yaml wsgi.py
git rm celery_app.py  # 如果存在

git commit -m "revert: 临时回退 KMS 方案用于验证非 KMS 环境

- 恢复 app_desc.yaml 中的敏感变量明文定义
- 移除 wsgi.py 中的 KMS 解密代码
- 删除 celery_app.py
- 平台环境变量改为明文注入（不勾选敏感）

目的：验证关闭 KMS 后应用是否正常运行

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"

git push
```

### 5.2 完整部署两个模块

**部署**：
1. default 模块（Interface）
2. default-engine 模块（Engine）

---

## ✅ 步骤 6：验证部署结果

### 6.1 验证环境变量（Web 进程）

进入 Engine Web 容器：

```bash
# 1. 确认 KMS 未开启
env | grep BKPAAS_KMS_ENABLED
# 预期：无输出，或输出 false

# 2. 确认 /etc/secrets 不存在
ls /etc/secrets/
# 预期：No such file or directory

# 3. 确认环境变量存在（明文注入）
env | grep APP_INTERNAL_TOKEN
# 预期：APP_INTERNAL_TOKEN=a35230d7a282485dba66a867e07d8125

env | grep INTERFACE_APP_INTERNAL_TOKEN
# 预期：INTERFACE_APP_INTERNAL_TOKEN=df1da1fc5b134858b0743838d7db256b

env | grep BKFLOW_DEFAULT_CALLBACK_KEY
# 预期：BKFLOW_DEFAULT_CALLBACK_KEY=jbSH1_3PFsM8WRZZpUXJPhlJuvuA44A7Ov0nPhFk5ZY=

# 4. 统计变量数量
env | grep -E 'APP_INTERNAL_TOKEN|INTERFACE_APP_INTERNAL_TOKEN|CALLBACK_KEY' | wc -l
# 预期：3 (Engine 模块)
```

### 6.2 验证环境变量（Celery Worker）

进入任意 Worker 容器（如 er-e, cworker, clean-worker）：

```bash
env | grep -E 'APP_INTERNAL_TOKEN|INTERFACE_APP_INTERNAL_TOKEN|CALLBACK_KEY' | wc -l
# 预期：3
```

### 6.3 验证功能

1. **前端访问测试**
   - 访问前端页面
   - 测试接口调用
   - 确认无 CSRF 错误

2. **模块间调用测试**
   - Engine 调用 Interface 接口
   - 查看日志是否有认证错误

3. **任务执行测试**
   - 创建一个流程任务
   - 查看任务是否正常执行
   - 确认 Worker 能正常处理

---

## 📊 验证结果判断

### ✅ 验证通过的标准

- ✅ 所有进程（Web/Worker）都能获取到环境变量
- ✅ 环境变量数量正确（Engine: 3, Interface: 2-3）
- ✅ 前端访问正常，无 CSRF 错误
- ✅ 模块间调用正常，无认证错误
- ✅ 流程任务能正常创建和执行

### ❌ 如果验证失败

**可能的问题**：
1. 平台环境变量未生效（勾选了"敏感"）
2. app_desc.yaml 中的变量定义有问题
3. 其他非 KMS 相关的问题

**处理**：
- 检查平台配置是否正确
- 检查部署日志是否有错误
- 在当前会话中反馈问题

---

## 🔄 步骤 7：验证通过后的操作

### 如果非 KMS 环境验证通过

**说明**：应用本身没问题，可以继续实施 KMS 方案

**下一步**：
1. 切换回 KMS 方案的代码
2. 重新部署 KMS 方案
3. 验证 KMS 环境

---

## 📝 验证记录模板

```
## 非 KMS 环境验证记录

**验证时间**: 2026-10-21

### 环境配置
- KMS 开关: 关闭 ✅
- app_desc.yaml: 已恢复明文 ✅
- wsgi.py: 已移除 KMS 代码 ✅
- celery_app.py: 已删除 ✅
- 平台变量: 明文注入（未勾选敏感）✅

### 验证结果

#### Web 进程
- [ ] 环境变量存在
- [ ] 变量数量正确
- [ ] 进程启动正常

#### Worker 进程
- [ ] 环境变量存在
- [ ] 变量数量正确
- [ ] 进程启动正常

#### 功能测试
- [ ] 前端访问正常
- [ ] 接口调用正常
- [ ] 模块间调用正常
- [ ] 任务执行正常

### 结论
- [ ] 验证通过，应用在非 KMS 环境下正常运行
- [ ] 验证失败，问题：_______________

### 备注
_______________________________________________
```

---

## ⚠️ 重要提醒

1. **这是临时验证方案**，验证完成后需要切换回 KMS 方案
2. **敏感信息明文暴露**，仅用于测试，不能长期运行
3. **记录验证结果**，便于分析问题
4. **验证完成后通知原会话**，以便继续 KMS 方案实施

---

## 🔗 相关文档

- [KMS部署问题分析与解决方案.md](./KMS部署问题分析与解决方案.md) - KMS 方案详细分析
- [BKFlow_KMS敏感变量配置清单.md](./BKFlow_KMS敏感变量配置清单.md) - 配置清单
- [app_desc.yaml.backup](./app_desc.yaml.backup) - 原始配置备份

---

**文档版本**: 1.0  
**创建日期**: 2026-10-21  
**用途**: 验证非 KMS 环境
