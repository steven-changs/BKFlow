#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""测试中间件配置是否正确加载"""
import os
import sys

# 设置环境变量
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.dev')
os.environ.setdefault('BKFLOW_MODULE_TYPE', 'interface')

# 初始化 Django
import django
django.setup()

from django.conf import settings

print("=" * 60)
print("Django Settings Module:", settings.SETTINGS_MODULE)
print("=" * 60)
print()

print("=" * 60)
print("MIDDLEWARE Configuration:")
print("=" * 60)
has_disable_login = False
has_login_required = False
has_csrf = False

for i, m in enumerate(settings.MIDDLEWARE):
    marker = ""
    if 'DisableLogin' in m:
        marker = "  ← ✓ DisableLoginMiddleware"
        has_disable_login = True
    elif 'LoginRequired' in m or 'RioLogin' in m or 'WeixinLogin' in m:
        marker = "  ← ⚠ Login middleware (should be removed)"
        has_login_required = True
    elif 'CsrfView' in m:
        marker = "  ← ⚠ CSRF middleware (should be removed)"
        has_csrf = True
    elif 'Authentication' in m:
        marker = "  ← Django Auth"

    print(f"{i:2d}: {m}{marker}")

print()
print("=" * 60)
print("Summary:")
print("=" * 60)
print(f"✓ DisableLoginMiddleware present: {has_disable_login}")
print(f"⚠ LoginRequired middleware present: {has_login_required}")
print(f"⚠ CSRF middleware present: {has_csrf}")
print()

print("=" * 60)
print("Authentication Settings:")
print("=" * 60)
print(f"IS_AJAX_PLAIN_MODE: {getattr(settings, 'IS_AJAX_PLAIN_MODE', 'not set')}")
print(f"LOGIN_EXEMPT_WHITE_LIST: {getattr(settings, 'LOGIN_EXEMPT_WHITE_LIST', 'not set')}")
print()

print("=" * 60)
print("Test Result:")
print("=" * 60)
if has_disable_login and not has_login_required and not has_csrf:
    print("✓ Configuration looks correct!")
else:
    print("❌ Configuration has issues:")
    if not has_disable_login:
        print("   - DisableLoginMiddleware is missing")
    if has_login_required:
        print("   - Login middleware was not removed")
    if has_csrf:
        print("   - CSRF middleware was not removed")
