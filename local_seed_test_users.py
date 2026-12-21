# -*- coding: utf-8 -*-
"""本地多租户测试用户种子脚本（仅本地使用，不进入版本库）。

用法（在项目根目录执行）：
    D:/program/env/bkflow_env/Scripts/python.exe local_seed_test_users.py

脚本会读取本地 .env 配置并向 account_user 表写入/更新测试用户，可重复执行。
"""
import os
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)


def _load_dotenv_file(filename):
    path = os.path.join(BASE_DIR, filename)
    if not os.path.exists(path):
        return
    with open(path, "r", encoding="utf-8") as fh:
        for raw_line in fh:
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            key = key.strip()
            value = value.strip().strip('"').strip("'")
            if key and key not in os.environ:
                os.environ[key] = value


for _env_file in (".env.common", ".env", ".env.interface"):
    _load_dotenv_file(_env_file)

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "settings")

import django  # noqa: E402

django.setup()

from django.apps import apps  # noqa: E402
from django.utils import timezone  # noqa: E402

# 测试用户矩阵：覆盖 system / default / tenant_a 以及平台管理员、空间管理员、无效用户等角色。
# in_developers=False 的用户不会出现在本地 PAASV3 应用开发者 Mock 中，用于验证「非开发者不能创建空间」。
TEST_USERS = [
    {
        "username": "admin",
        "nickname": "admin-平台管理员(system)",
        "tenant_id": "system",
        "is_superuser": True,
        "is_active": True,
        "in_developers": True,
    },
    {
        "username": "sys_operator",
        "nickname": "system 普通用户(可建空间)",
        "tenant_id": "system",
        "is_superuser": False,
        "is_active": True,
        "in_developers": True,
    },
    {
        "username": "sys_member",
        "nickname": "system 普通用户(可建空间/非管理员)",
        "tenant_id": "system",
        "is_superuser": False,
        "is_active": True,
        "in_developers": True,
    },
    {
        "username": "sys_outsider",
        "nickname": "system 普通用户(非应用开发者)",
        "tenant_id": "system",
        "is_superuser": False,
        "is_active": True,
        "in_developers": False,
    },
    {
        "username": "sys_disabled",
        "nickname": "system 已停用用户(无效 system 用户)",
        "tenant_id": "system",
        "is_superuser": False,
        "is_active": False,
        "in_developers": False,
    },
    {
        "username": "default_admin",
        "nickname": "default 平台管理员(受租户限制)",
        "tenant_id": "default",
        "is_superuser": True,
        "is_active": True,
        "in_developers": True,
    },
    {
        "username": "default_user",
        "nickname": "default 普通用户(可建单租户空间)",
        "tenant_id": "default",
        "is_superuser": False,
        "is_active": True,
        "in_developers": True,
    },
    {
        "username": "tenant_a_user",
        "nickname": "tenant_a 普通用户(跨租户隔离对照)",
        "tenant_id": "tenant_a",
        "is_superuser": False,
        "is_active": True,
        "in_developers": True,
    },
    {
        "username": "alice",
        "nickname": "alice-test 租户普通用户",
        "tenant_id": "test",
        "is_superuser": False,
        "is_active": True,
        "in_developers": True,
    },
    {
        "username": "bob",
        "nickname": "bob-test 租户普通用户",
        "tenant_id": "test",
        "is_superuser": False,
        "is_active": True,
        "in_developers": True,
    },
    {
        "username": "carol",
        "nickname": "carol-other 租户普通用户",
        "tenant_id": "other",
        "is_superuser": False,
        "is_active": True,
        "in_developers": True,
    },
]


def main():
    User = apps.get_model("account", "User")
    created, updated = [], []
    for spec in TEST_USERS:
        defaults = {
            "nickname": spec["nickname"],
            "tenant_id": spec["tenant_id"],
            "is_superuser": spec["is_superuser"],
            "is_active": spec["is_active"],
            "is_staff": False,
            "date_joined": timezone.now(),
        }
        user, is_new = User.objects.update_or_create(username=spec["username"], defaults=defaults)
        if is_new or not user.password:
            user.set_password("LocalTest@123456")
            user.save(update_fields=["password"])
        (created if is_new else updated).append(spec["username"])
    print("==== 测试用户就绪 ====")
    print("新增:", ", ".join(created) or "-")
    print("更新:", ", ".join(updated) or "-")
    print("应用开发者 Mock 名单:", [u["username"] for u in TEST_USERS if u["in_developers"]])
    print("登录入口: http://localhost:8000/local-login/")


if __name__ == "__main__":
    main()
