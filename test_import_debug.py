#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""调试导入过程"""
import os
import sys

# 测试导入 local_settings
print("=" * 60)
print("Testing local_settings import:")
print("=" * 60)

from local_settings import *  # noqa

print(f"\n_setup_middleware in globals(): {('_setup_middleware' in globals())}")
print(f"_setup_middleware in dir(): {('_setup_middleware' in dir())}")

if '_setup_middleware' in globals():
    print("\n✓ _setup_middleware is available in globals()")
else:
    print("\n❌ _setup_middleware is NOT in globals()")
    print("\nAvailable items starting with '_setup':")
    for name in sorted(globals().keys()):
        if 'setup' in name.lower():
            print(f"  - {name}")
