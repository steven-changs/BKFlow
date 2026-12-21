# -*- coding: utf-8 -*-
"""
本地开发设置：完全禁用登录验证和 CSRF 保护
注意：此文件仅用于本地开发，不应提交到版本控制
"""
import sys
import os
import types

# ========================================
# 禁用蓝鲸通知中心 API 调用（必须在最早时机 patch）
# ========================================
# 方法：在导入之前就 patch，使用 sys.modules 拦截
class FakeBKNoticeClient:
    """假的蓝鲸通知客户端"""
    def __init__(self, *args, **kwargs):
        pass

    @property
    def api(self):
        return self

    def __getattribute__(self, name):
        # 拦截所有方法调用
        if name == 'api':
            return object.__getattribute__(self, name)

        def fake_method(*args, **kwargs):
            sys.stderr.write(f"[local_settings] 拦截 BKNotice API 调用: {name}\n")
            sys.stderr.flush()
            return {"result": True, "data": []}

        return fake_method

# 创建假的 bkapi.bk_notice.client 模块
fake_client_module = types.ModuleType('bkapi.bk_notice.client')
fake_client_module.Client = FakeBKNoticeClient

# 确保 bkapi 和 bkapi.bk_notice 包存在
if 'bkapi' not in sys.modules:
    sys.modules['bkapi'] = types.ModuleType('bkapi')
if 'bkapi.bk_notice' not in sys.modules:
    sys.modules['bkapi.bk_notice'] = types.ModuleType('bkapi.bk_notice')

# 注入假模块
sys.modules['bkapi.bk_notice.client'] = fake_client_module

sys.stderr.write("[local_settings] ✅ 已拦截 bkapi.bk_notice.client 模块\n")
sys.stderr.flush()

# ========================================
# Django 4.2+ 兼容性修复：parse_header 迁移
# ========================================
# 修复 djangorestframework 3.12.x 使用已迁移的 parse_header
try:
    from django.http.multipartparser import parse_header
except ImportError:
    # Django 4.2+ 将 parse_header 移到了 django.utils.http
    from django.utils.http import parse_header_parameters

    # 在 django.http.multipartparser 模块中添加 parse_header 别名
    import django.http.multipartparser
    django.http.multipartparser.parse_header = parse_header_parameters
    sys.stderr.write("[local_settings] Django 4.2+ 兼容性补丁已应用（parse_header）\n")
    sys.stderr.flush()

# ========================================
# Django 4.0+ 兼容性修复：Signal providing_args
# ========================================
# 修复第三方包使用已移除的 Signal(providing_args=...) 参数
from django.dispatch import Signal as DjangoSignal

_original_signal_init = DjangoSignal.__init__

def _patched_signal_init(self, providing_args=None, use_caching=False):
    """忽略 providing_args 参数（Django 4.0+ 已移除）"""
    if providing_args is not None:
        # 忽略 providing_args，只传递 use_caching
        pass
    return _original_signal_init(self, use_caching=use_caching)

DjangoSignal.__init__ = _patched_signal_init
sys.stderr.write("[local_settings] Django 4.0+ 兼容性补丁已应用（Signal.providing_args）\n")
sys.stderr.flush()

# ========================================
# Django 4.0+ 兼容性修复：ugettext_lazy 重命名
# ========================================
# 修复第三方包使用已重命名的 ugettext_lazy
from django.utils import translation

if not hasattr(translation, 'ugettext_lazy'):
    translation.ugettext_lazy = translation.gettext_lazy
    translation.ugettext = translation.gettext
    translation.ungettext_lazy = translation.ngettext_lazy
    translation.ungettext = translation.ngettext
    sys.stderr.write("[local_settings] Django 4.0+ 兼容性补丁已应用（ugettext_lazy）\n")
    sys.stderr.flush()

# ========================================
# Django 4.0+ 兼容性修复：django.conf.urls.url 移除
# ========================================
# 修复第三方包使用已移除的 django.conf.urls.url
import django.conf.urls
from django.urls import re_path

if not hasattr(django.conf.urls, 'url'):
    django.conf.urls.url = re_path
    sys.stderr.write("[local_settings] Django 4.0+ 兼容性补丁已应用（django.conf.urls.url）\n")
    sys.stderr.flush()

# ========================================
# Django 5.x 兼容性修复：允许 index_together
# ========================================
# 修复 bamboo-pipeline 中使用的已废弃的 index_together 选项
from django.db.models.options import Options, EMPTY_RELATION_TREE

# 保存原始的 __init__ 方法
_original_init = Options.__init__

def _patched_init(self, meta, app_label=None):
    """允许 index_together 并在初始化时移除它"""
    # 在 Django 处理之前移除 index_together
    if meta and hasattr(meta, 'index_together'):
        # 保存 index_together 的值（如果将来需要转换）
        index_together_value = getattr(meta, 'index_together', None)
        if index_together_value:
            # 直接删除这个属性
            delattr(meta, 'index_together')
            sys.stderr.write(f"[local_settings] 移除了 Meta.index_together (Django 5.x 不支持)\n")

    # 调用原始的 __init__
    return _original_init(self, meta, app_label)

# 应用补丁
Options.__init__ = _patched_init
sys.stderr.write("[local_settings] Django 5.x 兼容性补丁已应用（index_together）\n")
sys.stderr.flush()

# ========================================
# Django 5.x 兼容性修复：_set_choices 方法
# ========================================
# 修复第三方包（如 django_filters）中使用的已移除的 _set_choices 方法

# 1. 修复 django.db.models.Field（模型字段）
from django.db.models import Field as ModelField

if not hasattr(ModelField, '_set_choices'):
    def _model_set_choices(self, choices):
        """Django 5.x 兼容性 shim：提供 _set_choices 方法（模型字段）"""
        self._choices = choices

    ModelField._set_choices = _model_set_choices
    sys.stderr.write("[local_settings] Django 5.x 兼容性补丁已应用（ModelField._set_choices）\n")
    sys.stderr.flush()

# 2. 修复 django.forms.fields.Field（表单字段）
from django.forms.fields import Field as FormField

if not hasattr(FormField, '_set_choices'):
    def _form_set_choices(self, choices):
        """
        Django 5.x 兼容性 shim：提供 _set_choices 方法（表单字段）

        在 Django 5.x 中，Field._set_choices() 方法已被移除。
        第三方包（如 django_filters）可能仍在使用 super()._set_choices()，导致 AttributeError。
        """
        # 在 Django 5.x 中，choices 现在是一个属性（property）
        # 我们需要设置内部的 _choices 属性
        self._choices = choices

    FormField._set_choices = _form_set_choices
    sys.stderr.write("[local_settings] Django 5.x 兼容性补丁已应用（FormField._set_choices）\n")
    sys.stderr.flush()

# 3. 修复 django.forms.fields.ChoiceField（选择字段）
from django.forms.fields import ChoiceField

if not hasattr(ChoiceField, '_set_choices'):
    def _choice_set_choices(self, choices):
        """Django 5.x 兼容性 shim：提供 _set_choices 方法（选择字段）"""
        self._choices = self.widget.choices = list(choices)

    ChoiceField._set_choices = _choice_set_choices
    sys.stderr.write("[local_settings] Django 5.x 兼容性补丁已应用（ChoiceField._set_choices）\n")
    sys.stderr.flush()

# 设置必需的环境变量
os.environ.setdefault('APP_ID', 'bkflow')
os.environ.setdefault('APP_CODE', 'bkflow')
os.environ.setdefault('APP_TOKEN', 'dummy-token-for-local-dev')
os.environ.setdefault('BK_PAAS_HOST', 'http://localhost:8000')
os.environ.setdefault('BKPAAS_MAJOR_VERSION', '3')
os.environ.setdefault('BK_APIGW_NETLOC_PATTERN', '^(?P<api_name>[\w-]+).{hostname}')
os.environ.setdefault('BKPAAS_DOMAIN', 'example.com')
os.environ.setdefault('BKPAAS_ENGINE_REGION', 'default')


# 创建一个全局的 FakeUser，避免每次请求都创建
class FakeUser:
    """模拟的管理员用户"""
    is_authenticated = True
    is_anonymous = False
    is_staff = True
    is_superuser = True
    is_active = True
    username = 'admin'
    nickname = 'admin'
    avatar_url = ''
    pk = 1
    id = 1
    tenant_id = 'system'  # 本地全租户空间联调：默认用户切到 system 租户

    def get_username(self):
        return self.username

    def get_full_name(self):
        return self.nickname or self.username

    def has_perm(self, perm, obj=None):
        return True

    def has_module_perms(self, app_label):
        return True

    def __str__(self):
        return 'admin'

    def __repr__(self):
        return '<FakeUser: admin>'


# 本地多用户登录：通过 cookie 选择当前登录用户，未设置时回退到 FakeUser(admin)
LOCAL_TEST_USER_COOKIE = "bkflow_local_username"

# 本地 PAASV3 应用开发者 Mock 名单：这些非平台管理员用户可创建空间；
# 不在名单中的用户（如 sys_outsider）用于验证「非应用开发者不能创建空间」。
LOCAL_TEST_DEVELOPER_USERNAMES = (
    "admin",
    "sys_operator",
    "sys_member",
    "default_admin",
    "default_user",
    "tenant_a_user",
    "alice",
    "bob",
    "carol",
)

# 全局单例
_FAKE_USER = FakeUser()


def _get_local_user_from_db(username):
    """按用户名从 account_user 表加载真实用户；失败时返回 None 由调用方回退。

    当前运行环境（bkflow_env_py311）安装的 blueapps User 模型可能未声明 tenant_id 字段，
    但数据库表有该列，因此这里通过原生 SQL 读取并挂到用户对象上，保证多租户逻辑可用。
    """
    if not isinstance(username, str) or not username.strip():
        return None
    try:
        from django.apps import apps

        User = apps.get_model("account", "User")
        user = User.objects.filter(username=username).first()
        if user is None:
            return None
        if "tenant_id" in {field.name for field in User._meta.fields}:
            return user
        from django.db import connection

        with connection.cursor() as cursor:
            cursor.execute("SELECT tenant_id FROM account_user WHERE username=%s LIMIT 1", [username])
            row = cursor.fetchone()
        user.tenant_id = (row[0] if row and row[0] else "")
        return user
    except Exception as exc:  # 数据库未就绪 / 迁移过程中不阻塞请求
        sys.stderr.write(f"[DisableLoginMiddleware] 加载本地用户 {username} 失败: {exc}\n")
        sys.stderr.flush()
        return None


class DisableLoginMiddleware:
    """本地登录中间件：按 cookie 切换登录用户；未选择或解析失败时使用 FakeUser(admin)。"""

    def __init__(self, get_response):
        self.get_response = get_response
        sys.stderr.write("[DisableLoginMiddleware] 已初始化 - 支持 cookie 切换本地测试用户\n")
        sys.stderr.flush()

    def __call__(self, request):
        username = request.COOKIES.get(LOCAL_TEST_USER_COOKIE)
        user = _get_local_user_from_db(username) if username else None
        request.user = user if user is not None else _FAKE_USER

        response = self.get_response(request)
        return response


# ========================================
# 登录验证配置
# ========================================
IS_AJAX_PLAIN_MODE = True
LOGIN_EXEMPT_WHITE_LIST = ['*']

# 禁用所有认证后端的登录要求
AUTHENTICATION_BACKENDS = (
    'django.contrib.auth.backends.ModelBackend',
)

# ========================================
# CSRF 保护配置
# ========================================
CSRF_COOKIE_SECURE = False
CSRF_TRUSTED_ORIGINS = ['https://localhost:9007', 'http://localhost:8000']

# 创建一个禁用 CSRF 检查的 SessionAuthentication
from rest_framework.authentication import SessionAuthentication

class CsrfExemptSessionAuthentication(SessionAuthentication):
    """禁用 CSRF 检查的 SessionAuthentication"""
    def enforce_csrf(self, request):
        return  # 不执行 CSRF 检查


# ========================================
# REST Framework 配置
# ========================================
# 使用禁用 CSRF 的认证类
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'local_settings.CsrfExemptSessionAuthentication',
    ],
}

# 禁用 CSRF 验证
CSRF_COOKIE_SECURE = False
CSRF_TRUSTED_ORIGINS = ['https://localhost:9007', 'http://localhost:8000']

sys.stderr.write("[local_settings] 本地开发配置已加载\n")
sys.stderr.flush()

# ========================================
# 中间件配置 - 在配置末尾修改
# ========================================
def setup_middleware():
    """修改中间件配置"""
    import sys

    # 获取 config.dev 模块，直接修改它的 MIDDLEWARE 变量
    config_dev = sys.modules.get('config.dev')
    if not config_dev or not hasattr(config_dev, 'MIDDLEWARE'):
        sys.stderr.write("[local_settings] 错误: 无法找到 config.dev.MIDDLEWARE\n")
        sys.stderr.flush()
        return

    middleware_list = list(config_dev.MIDDLEWARE)
    original_count = len(middleware_list)

    # 1. 移除 CSRF 中间件
    middleware_list = [m for m in middleware_list if 'CsrfViewMiddleware' not in m]

    # 2. 移除所有登录相关的中间件
    middleware_list = [
        m for m in middleware_list
        if 'LoginRequired' not in m
        and 'RioLogin' not in m
        and 'WeixinLogin' not in m
        and 'blueapps.account.middlewares' not in m
    ]

    # 3. 移除 CSRF 调试中间件（稍后会重新添加到正确位置）
    middleware_list = [m for m in middleware_list if 'CSRFDebugMiddleware' not in m]

    # 4. 找到 AuthenticationMiddleware 的位置
    auth_index = -1
    for i, m in enumerate(middleware_list):
        if 'AuthenticationMiddleware' in m:
            auth_index = i
            break

    # 5. 在 AuthenticationMiddleware 之后插入我们的中间件
    if auth_index >= 0:
        # 插入位置：AuthenticationMiddleware 之后
        insert_pos = auth_index + 1
        middleware_list.insert(insert_pos, 'local_settings.DisableLoginMiddleware')
        sys.stderr.write(f"[local_settings] DisableLoginMiddleware 已插入到 AuthenticationMiddleware 之后（位置 {insert_pos}）\n")
    else:
        # 如果找不到 AuthenticationMiddleware，添加到最前面（回退方案）
        middleware_list.insert(0, 'local_settings.DisableLoginMiddleware')
        sys.stderr.write("[local_settings] 警告: 未找到 AuthenticationMiddleware，使用回退方案\n")

    sys.stderr.flush()

    # 修改模块级别的 MIDDLEWARE 变量
    config_dev.MIDDLEWARE = tuple(middleware_list)

    sys.stderr.write(f"\n[local_settings] 中间件已配置: {original_count} -> {len(config_dev.MIDDLEWARE)}\n")
    sys.stderr.write(f"[local_settings] - CSRF 中间件已移除\n")
    sys.stderr.write(f"[local_settings] - 登录中间件已移除\n")
    sys.stderr.flush()


# ========================================
# Celery 配置 - 使用 Redis 作为 Broker
# ========================================
BROKER_URL = "redis://localhost:6379/0"
CELERY_RESULT_BACKEND = "redis://localhost:6379/1"

# Celery 5.x 新配置名称（兼容）
broker_url = "redis://localhost:6379/0"
result_backend = "redis://localhost:6379/1"

# ========================================
# 数据库配置（本地开发覆盖）
# ========================================
import os
APP_CODE = os.getenv('APP_CODE', 'bkflow')

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.mysql",
        "NAME": APP_CODE,
        "USER": "root",
        "PASSWORD": "123456",
        "HOST": "localhost",
        "PORT": "3306",
    },
}

# 覆盖环境配置（如果需要）
ENVIRONMENT = 'dev'  # 强制设置为开发环境
IS_LOCAL = True  # 启用本地开发模式（用于静态文件服务等）
DEBUG = True  # 启用 DEBUG 模式（Django 静态文件服务需要）

# 本地开发：使用 local_urls.py 为 Vue Router history 深层路由提供 SPA 回退
ROOT_URLCONF = "local_urls"

# 本地前端构建产物目录（见 .ai/docs/guides/dev-guide.md）
# open 版 settings 默认把 STATIC_ROOT 置为 None，这里显式指向 staticfiles，
# 让 static.serve 能正确服务 favicon 等静态资源。
# DEBUG=True 下 runserver 通过 staticfiles finders 从 STATICFILES_DIRS 提供 /static/，
# 因此前端产物放在 static/bkflow（.gitignore 已忽略）；STATIC_ROOT 不能同时出现在 STATICFILES_DIRS 中。
_BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_ROOT = os.path.join(_BASE_DIR, "staticfiles")
STATICFILES_DIRS = [os.path.join(_BASE_DIR, "static")]

# 覆盖 Swagger UI 开关
ENABLE_SWAGGER_UI = True  # 本地开发始终启用 Swagger

# 修复 pipeline.eri logging 问题：移除可能导致问题的 pipeline log handler
import logging.config
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '%(levelname)s [%(asctime)s] %(name)s(%(lineno)d): %(message)s'
        },
        'simple': {
            'format': '%(levelname)s %(message)s'
        },
    },
    'handlers': {
        'console': {
            'level': 'DEBUG',
            'class': 'logging.StreamHandler',
            'formatter': 'verbose'
        },
    },
    'loggers': {
        'root': {
            'handlers': ['console'],
            'level': 'INFO',
            'propagate': True,
        },
        'django': {
            'handlers': ['console'],
            'level': 'INFO',
            'propagate': False,
        },
        'pipeline': {
            'handlers': ['console'],
            'level': 'INFO',
            'propagate': False,
        },
    },
}
sys.stderr.write("[local_settings] 已配置简化的 LOGGING，避免 pipeline.eri 初始化问题\n")
sys.stderr.flush()

# ========================================
# Celery 配置（本地开发覆盖）
# ========================================
# 使用 Redis 作为 Broker（不使用 RabbitMQ）
BROKER_URL = "redis://localhost:6379/0"
CELERY_BROKER_URL = "redis://localhost:6379/0"

# ========================================
# 禁用 API Gateway 和外部服务调用
# ========================================
# 避免频繁调用 bk-login userinfo API
USE_APIGW = False

# 本地开发环境变量覆盖
import os
os.environ.setdefault('BK_APIGW_NETLOC_PATTERN', 'apigw.example.com')
os.environ.setdefault('BKPAAS_DOMAIN', 'example.com')
os.environ.setdefault('BKPAAS_ENGINE_REGION', 'default')

# 强制使用本地时区，不查询用户偏好
TIME_ZONE = 'Asia/Shanghai'

# 禁用登录验证相关配置
IS_AJAX_PLAIN_MODE = True
LOGIN_EXEMPT_WHITE_LIST = ['*']
AUTHENTICATION_BACKENDS = []

# 禁用蓝鲸通知中心（本地开发环境没有此服务）
BK_NOTICE_ENABLED = False
ENABLE_BK_NOTICE = False

# Monkey patch: 禁用 get_user_timezone 中的 API 调用
import bkflow.utils.time_zone
def _fake_get_user_timezone(request, use_cache=True):
    """本地开发直接返回固定时区，不调用 API"""
    return 'Asia/Shanghai'

bkflow.utils.time_zone.get_user_timezone = _fake_get_user_timezone
sys.stderr.write("[local_settings] 已禁用 get_user_timezone API 调用\n")
sys.stderr.flush()

# ========================================
# 本地开发：全租户空间创建的 PAASV3 应用身份校验 Mock
# ========================================
# 本地没有 paasv3 网关，创建全租户空间时 SpaceViewSet.create 会查询应用信息；
# 这里仅拦截 uni_applications/query/by_id 接口，返回全租户应用身份，其他网关请求保持原逻辑。
try:
    import bkflow.utils.api_client as _local_api_client

    _orig_apigw_request = _local_api_client.ApiGwClient.request

    def _local_apigw_request(self, url, method, data=None, headers=None, *args, **kwargs):
        if "/uni_applications/query/by_id/" in str(url):
            app_code = (data or {}).get("id") or ""
            return _local_api_client.HttpRequestResult(
                result=True,
                json_resp=[
                    {
                        "id": app_code,
                        "app_code": app_code,
                        "app_tenant_mode": "global",
                        "app_tenant_id": "",
                        "developers": list(LOCAL_TEST_DEVELOPER_USERNAMES),
                    }
                ],
            )
        return _orig_apigw_request(self, url, method, data=data, headers=headers, *args, **kwargs)

    _local_api_client.ApiGwClient.request = _local_apigw_request
    sys.stderr.write("[local_settings] 已启用本地全租户空间应用身份校验 Mock\n")
except Exception as _e:
    sys.stderr.write(f"[local_settings] 配置全租户空间应用身份 Mock 失败: {_e}\n")
sys.stderr.flush()

# ========================================
# 本地开发：兼容 account.User 模型缺少 tenant_id 字段
# ========================================
# 本地库 account_user 表已有 tenant_id 列，但当前安装的 blueapps User 模型未声明该字段，
# 直接 ORM filter 会抛 FieldError；这里仅本地用原生 SQL 做同样的 system 租户有效用户校验。
try:
    import bkflow.space.tenant as _local_space_tenant

    def _local_is_effective_system_user(username):
        if not isinstance(username, str) or not username.strip() or username != username.strip():
            return False
        from django.db import connection

        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT 1 FROM account_user WHERE username=%s AND is_active=1 AND tenant_id=%s LIMIT 1",
                    [username, _local_space_tenant.GLOBAL_TENANT_ID],
                )
                return cursor.fetchone() is not None
        except Exception:
            return False

    _local_space_tenant.is_effective_system_user = _local_is_effective_system_user
    sys.stderr.write("[local_settings] 已启用 account.User system 租户校验本地兼容补丁\n")
except Exception as _e:
    sys.stderr.write(f"[local_settings] 配置 account.User 租户校验补丁失败: {_e}\n")
sys.stderr.flush()

# ========================================
# 自动调用中间件配置（在文件末尾执行）
# ========================================
# 注意：此时 config.dev 已经完成导入（因为 local_settings 是在 config.dev 末尾导入的）
# 但是 MIDDLEWARE 可能还没有被完全初始化，所以我们需要检查
sys.stderr.write("[local_settings] 准备配置中间件...\n")
sys.stderr.flush()

# 立即尝试配置中间件
try:
    # 检查是否可以访问 config.dev 模块
    config_dev = sys.modules.get('config.dev')
    if config_dev and hasattr(config_dev, 'MIDDLEWARE'):
        setup_middleware()
        sys.stderr.write("[local_settings] ✅ 中间件配置成功\n")
    else:
        sys.stderr.write("[local_settings] ⚠️ MIDDLEWARE 尚未初始化，跳过中间件配置\n")
        sys.stderr.write("[local_settings] 💡 提示：DisableLoginMiddleware 可能未生效\n")
except Exception as e:
    sys.stderr.write(f"[local_settings] ❌ 中间件配置失败: {e}\n")
sys.stderr.flush()

