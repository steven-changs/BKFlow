# BKFlow 本地开发环境配置问题解决方案

## 问题总结

在 PyCharm 中启动 BKFlow 项目时遇到两个主要问题：

### 1. 命名空间包导致的路径重复问题
**错误信息**：
```
django.core.exceptions.ImproperlyConfigured: The app module <module 'bkflow.template'> has multiple filesystem locations
```

**原因**：
- `bkflow` 和 `bkflow.template` 目录缺少 `__init__.py` 文件，成为了命名空间包
- Python 的命名空间包机制会搜索所有匹配的目录，导致找到重复路径

**解决方案**：
创建 `__init__.py` 文件将命名空间包转换为普通包：
- `bkflow/__init__.py`
- `bkflow/template/__init__.py`

### 2. Django 4.2 兼容性问题
由于项目使用了较旧的第三方包，这些包不兼容 Django 4.2+。

**解决方案**：
在 `local_settings.py` 中添加兼容性补丁，而不是修改第三方包源码。

## 修改的文件

### 1. `bkflow/__init__.py` (新建)
```python
# -*- coding: utf-8 -*-
"""
TencentBlueKing is pleased to support the open source community by making
蓝鲸流程引擎服务 (BlueKing Flow Engine Service) available.
...
"""
```

### 2. `bkflow/template/__init__.py` (新建)
```python
# -*- coding: utf-8 -*-
"""
TencentBlueKing is pleased to support the open source community by making
蓝鲸流程引擎服务 (BlueKing Flow Engine Service) available.
...
"""

default_app_config = "bkflow.template.apps.TemplateConfig"
```

### 3. `.env.common` (添加环境变量)
```bash
BKFLOW_DEFAULT_CALLBACK_KEY=jbSH1_3PFsM8WRZZpUXJPhlJuvuA44A7Ov0nPhFk5ZY=
```

### 4. `local_settings.py` (添加兼容性补丁)

在文件开头添加了以下 Django 4.2+ 兼容性补丁：

#### a. parse_header 迁移补丁
```python
# Django 4.2+ 将 parse_header 移到了 django.utils.http
try:
    from django.http.multipartparser import parse_header
except ImportError:
    from django.utils.http import parse_header_parameters
    import django.http.multipartparser
    django.http.multipartparser.parse_header = parse_header_parameters
```

#### b. Signal providing_args 补丁
```python
# Django 4.0+ 移除了 Signal(providing_args=...) 参数
from django.dispatch import Signal as DjangoSignal
_original_signal_init = DjangoSignal.__init__

def _patched_signal_init(self, providing_args=None, use_caching=False):
    if providing_args is not None:
        pass  # 忽略 providing_args
    return _original_signal_init(self, use_caching=use_caching)

DjangoSignal.__init__ = _patched_signal_init
```

#### c. ugettext_lazy 重命名补丁
```python
# Django 4.0+ 将 ugettext_lazy 重命名为 gettext_lazy
from django.utils import translation

if not hasattr(translation, 'ugettext_lazy'):
    translation.ugettext_lazy = translation.gettext_lazy
    translation.ugettext = translation.gettext
    translation.ungettext_lazy = translation.ngettext_lazy
    translation.ungettext = translation.ngettext
```

#### d. django.conf.urls.url 移除补丁
```python
# Django 4.0+ 移除了 django.conf.urls.url，改用 re_path
import django.conf.urls
from django.urls import re_path

if not hasattr(django.conf.urls, 'url'):
    django.conf.urls.url = re_path
```

## 启动方式

### 方式一：使用启动脚本（推荐）
```bash
python run_interface_with_env.py
```
此脚本会自动加载 `.env.common` 和 `.env.interface` 中的环境变量。

### 方式二：在 PyCharm 中配置
1. 在 PyCharm 的 Run Configuration 中
2. 设置 Script path: `D:\program\project\BAK1\BKFlow\run_interface_with_env.py`
3. 设置 Python interpreter: `D:\program\env\bkflow_env\Scripts\python.exe`
4. Working directory: `D:\program\project\BAK1\BKFlow`

## 验证

服务成功启动的标志：
```
INFO [2026-11-17 11:24:14,278] django.utils.autoreload(667): Watching for file changes with StatReloader
November 17, 2026 - 11:24:17
Starting development server at http://0.0.0.0:8000/
```

访问地址：http://localhost:8000/

## 关键点

1. **不修改第三方包源码**：所有兼容性问题都通过 `local_settings.py` 中的 monkey patch 解决
2. **命名空间包问题**：通过添加 `__init__.py` 文件彻底解决
3. **环境变量加载**：使用 `run_interface_with_env.py` 脚本确保所有环境变量正确加载
4. **本地配置优先**：`local_settings.py` 在 `config/dev.py` 末尾被导入，可以覆盖任何配置

## 影响的第三方包

以下第三方包得益于兼容性补丁：
- `django-dbconn-retry` - Signal providing_args 问题
- `djangorestframework 3.12.4` - parse_header 迁移问题
- `version_log` - ugettext_lazy 重命名问题
- `webhook` - Signal providing_args 问题
- `version_log` - django.conf.urls.url 移除问题

## 注意事项

1. `local_settings.py` 仅用于本地开发，不应提交到版本控制
2. 生产环境不需要这些补丁（使用正确版本的依赖包）
3. 如果其他开发者遇到同样问题，只需复制这个配置文件即可

## 文件清单

需要提交到版本控制的文件：
- ✅ `bkflow/__init__.py` (新建)
- ✅ `bkflow/template/__init__.py` (新建)
- ✅ `.env.common` (添加 BKFLOW_DEFAULT_CALLBACK_KEY)

不应提交的文件：
- ❌ `local_settings.py` (已在 .gitignore 中)

## 后续建议

1. 考虑升级第三方包到兼容 Django 4.2 的版本
2. 将 `local_settings.py.example` 作为模板提交，方便其他开发者参考
3. 在项目文档中说明本地开发环境配置步骤
