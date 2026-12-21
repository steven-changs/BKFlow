# Engine 容器部署 CSRF 403 错误修复文档

## 问题描述

### 错误现象

前端页面请求 Engine 服务接口时返回 403 错误：

```
请求网址: https://apps.paas3-dev.bktencent.com/bkflow-eng-svc/task_admin/get_tasks_states/
请求方法: POST
状态代码: 403 Forbidden

错误信息:
{
    "detail": "CSRF Failed: Origin checking failed - https://apps.paas3-dev.bktencent.com does not match any trusted origins."
}
```

### 请求荷载

```json
{
    "space_id": 1,
    "task_ids": [8435, 8434, 8433, ...]
}
```

## 问题分析

### 环境对比

| 项目 | 旧版本（正常） | 新版本（报错） |
|------|--------------|--------------|
| Python 版本 | 3.9 | 3.11 |
| Django 版本 | 旧版本 | 3.2+ |
| 部署环境 | PaaS 容器 | PaaS 容器 |
| 访问域名 | apps.paas3-dev.bktencent.com | apps.paas3-dev.bktencent.com |
| 状态 | ✅ 200 OK | ❌ 403 Forbidden |

### 根本原因

**Django 3.2+ 版本对跨域 POST 请求进行严格的 CSRF Origin 检查，要求配置 `CSRF_TRUSTED_ORIGINS`。**

升级 Python 3.11 时同步升级了 Django 版本，导致原本没有配置 `CSRF_TRUSTED_ORIGINS` 的代码在新环境中无法通过 CSRF 验证。

### 容器内验证结果

```bash
# 环境信息
BKFLOW_MODULE_TYPE: engine
BKPAAS_ENVIRONMENT: prod
DJANGO_SETTINGS_MODULE: (未设置)

# 检查配置文件
$ grep -A 5 "CSRF_TRUSTED_ORIGINS" /app/config/prod.py
(无输出 - 说明没有配置)

$ grep -A 5 "CSRF_TRUSTED_ORIGINS" /app/config/stag.py
(无输出 - 说明没有配置)
```

## 解决方案

### 1. 修改配置文件

#### config/prod.py（生产环境）

在文件末尾的 `CSRF_COOKIE_NAME` 后添加：

```python
CSRF_COOKIE_NAME = APP_CODE + "_csrftoken"

# CSRF 可信来源配置 - 支持 PaaS 容器部署
CSRF_TRUSTED_ORIGINS = [
    "https://apps.paas3.bktencent.com",  # 生产环境域名
    "http://apps.paas3.bktencent.com",
]

# 允许的主机名（生产环境应严格限制）
ALLOWED_HOSTS = [
    "apps.paas3.bktencent.com",
    ".bktencent.com",
]

try:
    from module_settings import *  # noqa
except ImportError:
    pass
```

#### config/stag.py（预发布环境）

在文件末尾的 `CSRF_COOKIE_NAME` 后添加：

```python
CSRF_COOKIE_NAME = APP_CODE + "_csrftoken"

# CSRF 可信来源配置 - 支持 PaaS 容器部署
CSRF_TRUSTED_ORIGINS = [
    "https://apps.paas3-dev.bktencent.com",
    "http://apps.paas3-dev.bktencent.com",
]

# 允许的主机名
ALLOWED_HOSTS = [
    "apps.paas3-dev.bktencent.com",
    ".bktencent.com",  # 允许所有 bktencent.com 子域名
    "*",  # 预发布环境允许所有主机（生产环境应限制）
]

try:
    from module_settings import *  # noqa
except ImportError:
    pass
```

### 2. 提交代码

```bash
# 添加修改的文件
git add config/prod.py config/stag.py

# 提交
git commit -m "fix: 添加 CSRF_TRUSTED_ORIGINS 配置支持 PaaS 容器部署

- 添加 CSRF_TRUSTED_ORIGINS 配置允许来自 PaaS 平台的跨域请求
- 生产环境: apps.paas3.bktencent.com
- 预发布环境: apps.paas3-dev.bktencent.com
- 添加 ALLOWED_HOSTS 配置
- 修复 Engine 模块 Python 3.11 升级后 403 CSRF 错误

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"

# 推送到远程仓库
git push origin feature/kms-integration
```

### 3. 在 PaaS 平台重新部署

1. 登录蓝鲸 PaaS 开发者中心
2. 进入应用 → 模块管理
3. 选择 `default-engine` 模块
4. 点击"部署" → 选择 `feature/kms-integration` 分支
5. 点击"部署到预发布环境"或"部署到生产环境"

### 4. 部署后验证

#### 方式 1：进入容器验证配置

```bash
# 进入 Engine Web 容器
$ grep -A 5 "CSRF_TRUSTED_ORIGINS" /app/config/prod.py
# 应该能看到配置内容

# 验证 Django 配置
$ export DJANGO_SETTINGS_MODULE=config.prod
$ python -c "import django; django.setup(); from django.conf import settings; print('CSRF_TRUSTED_ORIGINS:', settings.CSRF_TRUSTED_ORIGINS)"
# 应该输出: CSRF_TRUSTED_ORIGINS: ['https://apps.paas3.bktencent.com', ...]
```

#### 方式 2：测试接口

在浏览器中访问前端页面，查看之前报 403 的接口是否正常返回 200。

```
请求网址: https://apps.paas3-dev.bktencent.com/bkflow-eng-svc/task_admin/get_tasks_states/
请求方法: POST
预期状态: 200 OK ✅
```

## 技术说明

### Django CSRF 保护机制

Django 的 CSRF 保护在处理 POST 请求时会检查：

1. **CSRF Token** - 表单或请求头中的 token 是否有效
2. **Origin/Referer** - 请求来源是否在可信列表中

从 **Django 3.2 开始**，对于跨域请求，必须配置 `CSRF_TRUSTED_ORIGINS`，否则即使 token 有效也会被拒绝。

### CSRF_TRUSTED_ORIGINS 格式

- Django 4.0+：必须包含协议（`https://` 或 `http://`）
- Django 3.2-3.x：可以只写域名，但建议包含协议

### ALLOWED_HOSTS 说明

`ALLOWED_HOSTS` 控制 Django 接受哪些 Host 头：

- 生产环境：应严格限制为实际使用的域名
- 预发布环境：可以适当放宽（如 `*`）方便测试

## 注意事项

### 本地开发 vs 容器部署

**重要：本地开发配置与容器部署配置不同！**

| 配置项 | 本地开发 | 容器部署 |
|--------|---------|---------|
| Broker | Redis | RabbitMQ |
| Celery App | `-A config` | `-A blueapps.core.celery` |
| Celery Pool | `-P gevent` | `-P threads` |
| 配置文件 | `config/dev.py` | `config/stag.py` 或 `config/prod.py` |

本地的 `.claude/memory/` 文档是为了本地 Windows 开发环境优化的，**容器部署必须以 `app_desc.yaml` 为准**。

### 不要修改 app_desc.yaml

`app_desc.yaml` 中的 Celery 配置是蓝鲸 PaaS 平台的标准配置，已经过验证：

```yaml
# 正确的容器配置（不要修改）
command: celery -A blueapps.core.celery worker -P threads -Q ... -c 100 -l info
```

## 相关文档

- Django CSRF 文档：https://docs.djangoproject.com/en/stable/ref/csrf/
- 蓝鲸 PaaS 开发指南：https://bk.tencent.com/docs/
- 本地开发启动指南：`.claude/memory/bkflow-startup-guide.md`

## 问题记录

- **发现时间**：2026-10-22
- **影响范围**：Engine 模块 Python 3.11 升级后的 PaaS 容器部署
- **解决方案**：添加 `CSRF_TRUSTED_ORIGINS` 配置
- **状态**：待部署验证
