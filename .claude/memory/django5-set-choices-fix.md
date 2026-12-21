---
name: django5-set-choices-fix
description: Django 5.x _set_choices 兼容性修复 - 为 Field 类添加已移除的方法
metadata:
  type: feedback
  date: 2025-01-XX
---

# Django 5.x _set_choices 兼容性修复

**问题**: Django 5.2.18 移除了 `Field._set_choices()` 方法，导致第三方包（bamboo-pipeline）调用 `super()._set_choices()` 时报错。

**错误信息**: `'super' object has no attribute '_set_choices'`

## 解决方案

**位置**: `local_settings.py` 第 37-54 行

**修复代码**:
```python
from django.db.models import Field

if not hasattr(Field, '_set_choices'):
    def _set_choices(self, choices):
        """Django 5.x 兼容性 shim：提供 _set_choices 方法"""
        self._choices = choices
        sys.stderr.write(f"[local_settings] Field._set_choices() called for {self.__class__.__name__}\n")
    
    Field._set_choices = _set_choices
    sys.stderr.write("[local_settings] Django 5.x 兼容性补丁已应用（_set_choices）\n")
```

## Why 这很重要

- Django 5.x 重构了 Field 类，移除了内部 API `_set_choices()`
- 第三方包可能依赖这个内部 API
- 通过 monkey patch 提供兼容性 shim，避免 AttributeError
- 这是继 [[bkflow-celery-worker-fix]] 之后的第二个 Django 5.x 兼容性修复

## How to apply

1. 补丁已添加到 `local_settings.py` 文件开头
2. 必须在 Django 初始化之前应用（import 语句后）
3. 重启 Interface 服务使其生效
4. 启动日志会显示: `[local_settings] Django 5.x 兼容性补丁已应用（_set_choices）`

## 验证方法

```python
from django.db.models import Field
print(hasattr(Field, '_set_choices'))  # 应该输出: True
```

## 相关修复

与 [[bkflow-technical-guide]] 中提到的 `index_together` 修复类似，都是 Django 5.x 升级带来的兼容性问题。

**完整文档**: `.claude/DJANGO5_SET_CHOICES_FIX.md`
