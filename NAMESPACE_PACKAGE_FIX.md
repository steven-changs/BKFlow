# Namespace Package Fix - Django ImportError Resolution

## Problem

When starting the Django server with:
```bash
D:\program\env\bkflow_env\Scripts\python.exe D:\program\project\BAK1\BKFlow\manage.py runserver 0.0.0.0:8000
```

Error encountered:
```
django.core.exceptions.ImproperlyConfigured: The app module <module 'bkflow.template' ...> has multiple filesystem locations 
['D:\\program\\project\\BKFlow\\bkflow\\template', 'D:\\program\\project\\BAK1\\BKFlow\\bkflow\\template']
```

## Root Cause

The `bkflow` and `bkflow.template` directories were **namespace packages** (missing `__init__.py` files). 

Namespace packages in Python are designed to allow the same package to exist in multiple directories, which caused Python's import system to find and combine both:
- `D:\program\project\BAK1\BKFlow\bkflow\template` (current project)
- `D:\program\project\BKFlow\bkflow\template` (other BKFlow installation)

Even though only `D:\program\project\BAK1\BKFlow` was in `sys.path`, Python's namespace package mechanism was detecting the same path twice, resulting in Django's AppConfig failing because it expects exactly one filesystem location per app.

## Solution

Added `__init__.py` files to convert namespace packages to regular packages:

### 1. Created `bkflow/__init__.py`
```python
# -*- coding: utf-8 -*-
"""
TencentBlueKing is pleased to support the open source community by making
蓝鲸流程引擎服务 (BlueKing Flow Engine Service) available.
Copyright (C) 2024 THL A29 Limited,
a Tencent company. All rights reserved.
Licensed under the MIT License (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at http://opensource.org/licenses/MIT
Unless required by applicable law or agreed to in writing,
software distributed under the License is distributed on
an "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND,
either express or implied. See the License for the
specific language governing permissions and limitations under the License.

We undertake not to change the open source license (MIT license) applicable

to the current version of the project delivered to anyone in the future.
"""
```

### 2. Created `bkflow/template/__init__.py`
```python
# -*- coding: utf-8 -*-
"""
TencentBlueKing is pleased to support the open source community by making
蓝鲸流程引擎服务 (BlueKing Flow Engine Service) available.
Copyright (C) 2024 THL A29 Limited,
a Tencent company. All rights reserved.
Licensed under the MIT License (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at http://opensource.org/licenses/MIT
Unless required by applicable law or agreed to in writing,
software distributed under the License is distributed on
an "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND,
either express or implied. See the License for the
specific language governing permissions and limitations under the License.

We undertake not to change the open source license (MIT license) applicable

to the current version of the project delivered to anyone in the future.
"""

default_app_config = "bkflow.template.apps.TemplateConfig"
```

### 3. Added Missing Environment Variable

Added `BKFLOW_DEFAULT_CALLBACK_KEY` to `.env.common`:
```bash
BKFLOW_DEFAULT_CALLBACK_KEY=jbSH1_3PFsM8WRZZpUXJPhlJuvuA44A7Ov0nPhFk5ZY=
```

## Verification

After the fix:
```bash
$ python test_namespace_package.py
Module __path__: ['D:\\program\\project\\BAK1\\BKFlow\\bkflow\\template']
OK: Single path found
```

## Current Status

✅ **FIXED**: Namespace package duplicate path issue
✅ **FIXED**: Missing environment variable issue

⚠️ **NEW ISSUE**: Django compatibility issue with `django_dbconn_retry` package
```
TypeError: Signal.__init__() got an unexpected keyword argument 'providing_args'
```

This is because `django_dbconn_retry` uses deprecated Django Signal API (`providing_args` was removed in Django 4.0+).

## Next Steps

1. Update or patch `django_dbconn_retry` for Django 4.0+ compatibility
2. Or remove/replace the package if not critical

## Files Modified

1. `bkflow/__init__.py` - Created
2. `bkflow/template/__init__.py` - Created
3. `.env.common` - Added BKFLOW_DEFAULT_CALLBACK_KEY

## Recommendation

Check all other subdirectories under `bkflow/` to ensure they have `__init__.py` files to prevent similar issues in the future.
