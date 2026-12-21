# Engine 容器部署问题修复指南

## 问题诊断

### 1. CSRF 错误（已修复 ✅）

**错误信息：**
```
CSRF Failed: Origin checking failed - https://apps.paas3-dev.bktencent.com does not match any trusted origins.
```

**修复：**
已在 `config/stag.py` 和 `config/prod.py` 中添加：
```python
CSRF_TRUSTED_ORIGINS = [
    "https://apps.paas3-dev.bktencent.com",
    "http://apps.paas3-dev.bktencent.com",
]

ALLOWED_HOSTS = [
    "apps.paas3-dev.bktencent.com",
    ".bktencent.com",
    "*",
]
```

### 2. Engine 启动错误（待提供具体错误日志）

**需要检查的配置：**

#### A. app_desc.yaml 中的 Celery 配置

**当前配置（可能有问题）：**
```yaml
# 第 119 行
er-e:
  command: celery -A blueapps.core.celery worker -P threads -Q er_execute_${BKFLOW_MODULE_CODE} -n er_e_worker@%h -c 100 -l info
```

**潜在问题：**
1. `-A blueapps.core.celery` 可能应该改为 `-A config`
2. 某些场景下 `-P threads` 可能需要改为 `-P gevent`（根据本地验证经验）

**建议修改（需要根据实际错误日志确认）：**
```yaml
er-e:
  command: celery -A config worker -P gevent -Q er_execute_${BKFLOW_MODULE_CODE} -n er_e_worker@%h -c 100 -l info
```

#### B. 环境变量配置

确保以下环境变量正确设置：
```yaml
env_variables:
  - key: BKFLOW_MODULE_TYPE
    value: engine
  - key: DJANGO_SETTINGS_MODULE
    value: config.stag  # 预发布环境
```

#### C. 容器启动命令

**Web 进程（第 135 行）：**
```yaml
web:
  command: bin/start_web.sh
```

检查 `bin/start_web.sh` 是否存在且可执行。

## 排查步骤

### 1. 查看容器启动日志

登录到 PaaS 平台，查看 Engine 模块的启动日志：
- Web 进程日志
- Worker 进程日志（er-e, er-s, cworker 等）
- Beat 进程日志

### 2. 常见启动错误

#### 错误 A：Import Error
```
ModuleNotFoundError: No module named 'xxx'
```
**解决：** 检查 `requirements.txt` 是否包含所有依赖

#### 错误 B：Database Connection Error
```
django.db.utils.OperationalError: (2003, "Can't connect to MySQL server")
```
**解决：** 检查 MySQL 服务配置和连接信息

#### 错误 C：Celery App Not Found
```
Error: Unable to load celery application.
```
**解决：** 检查 Celery 启动命令中的 `-A` 参数

#### 错误 D：KMS 配置错误
```
KMS initialization failed
```
**解决：** 检查环境变量：
```yaml
- key: BKPAAS_KMS_ENABLED
  value: "true"  # 或 "false" 如果不使用 KMS
```

### 3. CSRF 验证

修改配置后，重新部署并测试接口：

```bash
curl -X POST https://apps.paas3-dev.bktencent.com/bkflow-eng-svc/task_admin/get_tasks_states/ \
  -H "Content-Type: application/json" \
  -H "Origin: https://apps.paas3-dev.bktencent.com" \
  -d '{"space_id":1,"task_ids":[8435]}'
```

**预期：** 应该返回正常数据，而不是 403 错误。

## 部署检查清单

- [ ] `config/stag.py` 添加了 `CSRF_TRUSTED_ORIGINS`
- [ ] `config/stag.py` 添加了 `ALLOWED_HOSTS`
- [ ] `app_desc.yaml` 中的 Celery 命令正确（确认后勾选）
- [ ] 环境变量 `BKFLOW_MODULE_TYPE=engine` 已设置
- [ ] MySQL 服务已启用并可连接
- [ ] RabbitMQ 服务已启用并可连接
- [ ] Redis 服务已启用并可连接
- [ ] `bin/start_web.sh` 脚本存在且可执行
- [ ] 所有依赖包已安装（`requirements.txt`）

## 下一步

**请提供：**
1. Engine 容器的完整启动日志
2. 具体的错误信息和堆栈跟踪
3. 使用的环境（stag/prod）

有了这些信息，我可以提供更精确的修复方案。

## 快速测试

部署后，可以通过以下方式测试：

### 1. 测试 CSRF 配置
在浏览器控制台执行：
```javascript
fetch('/bkflow-eng-svc/task_admin/get_tasks_states/', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    space_id: 1,
    task_ids: [8435]
  })
}).then(r => r.json()).then(console.log)
```

### 2. 测试 Engine Web 服务
```bash
curl https://apps.paas3-dev.bktencent.com/bkflow-eng-svc/
```

应该返回 200 状态码。

## 参考

- 本地启动文档：`.claude/memory/bkflow-startup-guide.md`
- Celery 配置修复：`.claude/memory/bkflow-celery-worker-fix.md`
- 技术文档：`.claude/memory/bkflow-technical-guide.md`
