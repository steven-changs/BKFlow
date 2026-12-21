# CSRF 问题验证步骤

## 立即执行的验证

### 1. 检查 Django 和中间件版本差异

```bash
# 在两个分支分别执行
git checkout feature/user-space-preference-merged
grep -E "Django==|django==" requirements.txt

git checkout feature/kms-integration
grep -E "Django==|django==" requirements.txt
```

### 2. 对比中间件配置

```bash
# 检查 config/default.py 中的 MIDDLEWARE 配置
git diff feature/user-space-preference-merged..feature/kms-integration -- config/default.py | grep -A 20 MIDDLEWARE
```

### 3. 检查实际部署环境的环境变量

在 PaaS 容器中添加临时调试代码：

```python
# 在 config/prod.py 最后添加
import os
import logging
logger = logging.getLogger(__name__)

logger.warning("=" * 80)
logger.warning("CSRF Debug Information:")
logger.warning(f"BKPAAS_URL = {os.getenv('BKPAAS_URL', 'NOT SET')}")
logger.warning(f"BKAPP_CSRF_TRUSTED_ORIGINS = {os.getenv('BKAPP_CSRF_TRUSTED_ORIGINS', 'NOT SET')}")
logger.warning(f"CSRF_TRUSTED_ORIGINS = {globals().get('CSRF_TRUSTED_ORIGINS', 'NOT SET')}")
logger.warning(f"ALLOWED_HOSTS = {globals().get('ALLOWED_HOSTS', 'NOT SET')}")
logger.warning("=" * 80)
```

### 4. 对比前端请求方式

检查两个分支的前端代码是否有差异：

```bash
git diff feature/user-space-preference-merged..feature/kms-integration -- frontend/
```

## 深度分析

### 验证假设 1：Django CSRF 中间件版本差异

```python
# 在 Django shell 中执行
python manage.py shell

>>> import django
>>> print(django.VERSION)
>>> from django.middleware.csrf import CsrfViewMiddleware
>>> import inspect
>>> print(inspect.getsourcefile(CsrfViewMiddleware))
```

### 验证假设 2：KMS 初始化影响配置加载

临时注释掉 `config/__init__.py` 中的 KMS 相关代码：

```python
# config/__init__.py
import os

# ========== 临时注释测试 ==========
# if os.environ.get('BKPAAS_KMS_ENABLED', '') == 'true':
#     from bkflow.contrib.kms import decrypt_kms_secrets
#     decrypt_kms_secrets()
# elif os.environ.get('LOCAL_KMS_TEST', '') == 'true':
#     from bkflow.contrib.kms_mock import mock_decrypt_kms_secrets
#     mock_decrypt_kms_secrets()
# ===================================
```

重新部署并测试是否还有 CSRF 错误。

### 验证假设 3：CORS 配置差异

检查 `config/default.py` 中的 CORS 相关配置：

```bash
git diff feature/user-space-preference-merged..feature/kms-integration -- config/default.py | grep -i cors
```

## 最可能的根因

根据分析，我认为最可能的原因是：

**`feature/kms-integration` 分支的 KMS 初始化代码在 Django 配置加载之前执行，可能干扰了环境变量的读取或配置的加载顺序。**

### 测试方法

1. 将 KMS 初始化移到配置加载之后
2. 或者确保 `BKPAAS_URL` 在 KMS 解密之前已经设置

## 快速修复建议

如果验证确认是 KMS 初始化的影响，可以尝试：

```python
# config/__init__.py
import os

# 先保存环境变量
_bkpaas_url = os.getenv('BKPAAS_URL', '')

# 然后执行 KMS 解密
if os.environ.get('BKPAAS_KMS_ENABLED', '') == 'true':
    from bkflow.contrib.kms import decrypt_kms_secrets
    decrypt_kms_secrets()

# 确保 BKPAAS_URL 没有被覆盖
if _bkpaas_url and not os.getenv('BKPAAS_URL'):
    os.environ['BKPAAS_URL'] = _bkpaas_url
```

## 终极验证

在两个分支分别部署，并在启动后立即检查：

```bash
# 在容器中执行
env | grep -E "BKPAAS_URL|CSRF"
```

对比输出结果，找出差异。
