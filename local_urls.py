"""本地开发专用 URLConf：多用户登录页、退出入口和 SPA history 回退。

仅由 local_settings.ROOT_URLCONF 引用，不进入版本库。
"""
import html
import re

from django.apps import apps
from django.http import Http404, HttpResponse, HttpResponseRedirect
from django.urls import re_path
from django.views.decorators.csrf import csrf_exempt

from urls import handler404, urlpatterns as _base_urlpatterns  # noqa: F401

LOCAL_TEST_USER_COOKIE = "bkflow_local_username"

_EXCLUDED_PREFIXES = (
    "api/",
    "apigw/",
    "account/",
    "i18n/",
    "bkflow_admin/",
    "static/",
    "media/",
    "swagger",
    "redoc",
    "favicon.ico",
    "local-login/",
    "logout/",
    "is_admin_user/",
    "is_current_space_admin/",
    "callback/",
    "itsm_approve/",
    "itsm_approve_new/",
    "openapi/",
    "notice/",
    "version_log/",
    "bkvision/",
    "task/",
    "task_admin/",
    "task_system_superuser/",
)


def _safe_next_url(request):
    next_url = request.POST.get("next") or request.GET.get("next") or "/"
    if (
        not isinstance(next_url, str)
        or not next_url.startswith("/")
        or next_url.startswith("//")
        or "\\" in next_url
        or not re.match(r"^/[A-Za-z0-9_\-./?&=#%]*$", next_url)
    ):
        return "/"
    return next_url


def _render_login_page(request, error_message=""):
    try:
        User = apps.get_model("account", "User")
        users = list(User.objects.all().order_by("id"))
    except Exception as exc:
        return f"<h1>无法读取用户列表</h1><pre>{html.escape(str(exc))}</pre>"

    selected = request.COOKIES.get(LOCAL_TEST_USER_COOKIE, "")
    next_url = _safe_next_url(request)
    next_escaped = html.escape(next_url, quote=True)

    rows = []
    for user in users:
        username = html.escape(user.username, quote=True)
        nickname = html.escape(getattr(user, "nickname", "") or "")
        tenant_id = html.escape(getattr(user, "tenant_id", "") or "")
        role = "平台管理员" if user.is_superuser else "普通用户"
        status = "启用" if user.is_active else "已停用"
        current_tag = " <span class='tag current'>当前</span>" if user.username == selected else ""
        inactive_tag = (
            " <span class='tag warn'>无效用户，用于验证被拒绝场景</span>" if not user.is_active else ""
        )
        rows.append(
            f"""<tr>
  <td><b>{username}</b>{current_tag}</td>
  <td>{nickname}{inactive_tag}</td>
  <td>{tenant_id}</td>
  <td>{role}</td>
  <td>{status}</td>
  <td>
    <form method="post" action="/local-login/" style="margin:0">
      <input type="hidden" name="username" value="{username}">
      <input type="hidden" name="next" value="{next_escaped}">
      <button type="submit">以此用户登录</button>
    </form>
  </td>
</tr>"""
        )

    current_desc = "默认 FakeUser(admin)"
    if selected:
        current_desc = selected
    elif users:
        matched = [u for u in users if u.username == "admin"]
        if matched:
            current_desc = "admin（默认，未选择测试用户）"

    error_html = (
        f"<div class='error'>{html.escape(error_message)}</div>" if error_message else ""
    )

    return f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>BKFlow 本地测试用户登录</title>
<style>
body {{ font-family: -apple-system, "Microsoft YaHei", sans-serif; background: #f5f7fa; margin: 0; padding: 32px; color: #333; }}
.wrap {{ max-width: 1100px; margin: 0 auto; background: #fff; border-radius: 6px; padding: 24px 28px; box-shadow: 0 1px 4px rgba(0,0,0,.08); }}
h1 {{ font-size: 20px; margin: 0 0 8px; }}
.tip {{ color: #666; font-size: 13px; line-height: 1.7; margin-bottom: 16px; }}
.error {{ background: #fff1f0; border: 1px solid #ffa39e; color: #cf1322; padding: 8px 12px; border-radius: 4px; margin-bottom: 12px; }}
table {{ width: 100%; border-collapse: collapse; font-size: 13px; }}
th, td {{ border-bottom: 1px solid #eef0f3; padding: 10px 8px; text-align: left; vertical-align: middle; }}
th {{ background: #fafafa; color: #666; font-weight: 500; }}
button {{ background: #3a84ff; color: #fff; border: none; border-radius: 3px; padding: 5px 12px; cursor: pointer; }}
button:hover {{ background: #2b6fe0; }}
.tag {{ display: inline-block; font-size: 12px; border-radius: 2px; padding: 1px 6px; margin-left: 6px; }}
.tag.current {{ background: #e6f0ff; color: #3a84ff; }}
.tag.warn {{ background: #fff7e6; color: #d46b08; }}
.bar {{ margin-top: 16px; font-size: 13px; display: flex; justify-content: space-between; }}
a {{ color: #3a84ff; text-decoration: none; }}
</style>
</head>
<body>
<div class="wrap">
  <h1>BKFlow 本地测试用户登录</h1>
  <div class="tip">
    当前登录：<b>{html.escape(current_desc)}</b>。点击下方按钮即可切换登录用户（写入 cookie <code>{LOCAL_TEST_USER_COOKIE}</code>）并跳转到目标页面。<br>
    未选择用户时默认使用 FakeUser <code>admin</code>；如需恢复默认，点击右上角退出或清除该 cookie。<br>
    已停用用户仅用于验证「无效用户被拒绝」相关权限场景；如需重新造数，执行 <code>D:/program/env/bkflow_env/Scripts/python.exe local_seed_test_users.py</code>。
  </div>
  {error_html}
  <table>
    <thead><tr><th>用户名</th><th>昵称/用途</th><th>租户</th><th>角色</th><th>状态</th><th>操作</th></tr></thead>
    <tbody>
      {''.join(rows)}
    </tbody>
  </table>
  <div class="bar">
    <span>登录后跳转：<a href="{next_escaped}">{next_escaped}</a></span>
    <a href="/logout/">退出登录（清除当前测试用户，回到默认 admin）</a>
  </div>
</div>
</body>
</html>"""


@csrf_exempt
def local_login(request):
    if request.method == "POST":
        username = (request.POST.get("username") or "").strip()
        try:
            User = apps.get_model("account", "User")
            exists = bool(username) and User.objects.filter(username=username).exists()
        except Exception:
            exists = False
        if not exists:
            page = _render_login_page(request, f"用户不存在：{username}")
            return HttpResponse(page, status=400, content_type="text/html; charset=utf-8")
        response = HttpResponseRedirect(_safe_next_url(request))
        response.set_cookie(
            LOCAL_TEST_USER_COOKIE,
            username,
            max_age=7 * 24 * 3600,
            path="/",
            samesite="Lax",
        )
        return response
    page = _render_login_page(request)
    return HttpResponse(page, content_type="text/html; charset=utf-8")


@csrf_exempt
def local_logout(request):
    response = HttpResponseRedirect("/local-login/")
    response.delete_cookie(LOCAL_TEST_USER_COOKIE, path="/")
    return response


def local_spa_fallback(request, *args, **kwargs):
    """前端 GET 深层路由回退到 Vue 入口页；后端 API 等前缀继续返回 404。"""
    normalized_path = request.path.lstrip("/")
    if request.method not in ("GET", "HEAD") or normalized_path.startswith(_EXCLUDED_PREFIXES):
        raise Http404()
    # 延迟导入 Interface 视图，避免 Engine 模块（未安装 interface/admin 应用）加载失败
    from bkflow.interface.views import home

    return home(request)


urlpatterns = [
    re_path(r"^local-login/?$", local_login),
    re_path(r"^logout/?$", local_logout),
] + list(_base_urlpatterns) + [re_path(r"^.*$", local_spa_fallback)]
