# 本地环境信息快照（BKFlow 本地开发机）

> 采集时间：2026-12-21
> 仓库：`git@github.com:steven-changs/BKFlow.git`（GitHub fork，注意：仓库为 public）
> 传输分支：`transport/local-env-snapshot`（基于 `feature/full-tenant-space-refactor` 的提交 `4036b52862898d7e34f78b00f563f7e03b99a932`）
> 说明：本文件描述当前电脑的完整运行环境，供新电脑/AI 复现使用；配套操作步骤见 `LOCAL_RESTORE_GUIDE.md`。

## 1. 操作系统与工具链

| 项目 | 当前机器实际值 |
|------|----------------|
| 操作系统 | Windows 10.0.26300.10251（x64，Git Bash / MSYS 可用） |
| Git 远端 | origin = `git@github.com:steven-changs/BKFlow.git`；upstream = `https://github.com/TencentBlueKing/BKFlow.git` |
| 当前工作目录 | `D:\program\project\BAK1\BKFlow` |
| uv | 0.11.29（`uv python install 3.11.15` 管理 Python） |
| Python（两套 venv 共用） | CPython 3.11.15，位于 `C:\Users\12202\AppData\Roaming\uv\python\cpython-3.11.15-windows-x86_64-none` |
| Python 运行环境（服务实际使用） | `D:\program\env\bkflow_env_py311`，pip 26.2.1，Django **5.2.18**，143 个包（见 `requirements-lock-py311-live.txt`） |
| Python CLI 环境（管理命令/脚本/pytest） | `D:\program\env\bkflow_env`，pip 26.2.1，Django **4.2.30**，169 个包（见 `requirements-lock-py311-cli.txt`） |
| Node.js | v24.14.1（`.nvmrc` 要求 22.23.4；`frontend/package.json` engines 写 `>=22.23.4 <23`，但本机用 v24.14.1 构建成功） |
| npm | 11.11.0 |
| MySQL | MySQL Community Server **8.0.37**（Win64），安装目录 `D:\MySQL\MySQL Server 8.0`，配置文件 `D:\MySQL\MySQL Server 8.0\my.ini` |
| MySQL Windows 服务 | 服务名 `MySQL80`，自动启动，监听 `0.0.0.0:3306` |
| Redis | Redis server **5.0.14.1**（Windows 版），目录 `C:\Program Files\Redis`，配置文件 `C:\Program Files\Redis\redis.windows-service.conf` |
| Redis Windows 服务 | 服务名 `Redis`，自动启动，监听 `127.0.0.1:6379`，无密码 |
| 前端静态产物 | `frontend/static`（`npm run build` 输出），运行时复制到 `static/bkflow`（本机已验证两者文件列表完全一致，各 160 个文件 / 118 MB） |

## 2. 数据库（MySQL）

- 连接信息（`local_settings.py` 覆盖后的实际生效配置）：
  - host `localhost`，port `3306`，user `root`，password `123456`
  - database `bkflow`（由 `APP_CODE=bkflow` 决定），字符集 `utf8mb4`，共 131 张表
- 注意：`.env` / `.env.common` 里写的是 `MYSQL_USER=bkflow`、`MYSQL_PASSWORD=123456`，但本机 MySQL 用 `bkflow` 用户连接会报 `ERROR 1045 (28000): Access denied for user 'bkflow'@'localhost'`；运行中的配置以 `local_settings.py` 的 `DATABASES`（root/123456）为准。
- 本机还存在 `test_bkflow` 库（pytest 用，0.80 MB），未包含在 dump 中；业务库 `bkflow` 已导出为 `local-transport/bkflow_db.sql`（2.2 MB，SHA256 `a783b20d6cb6060924fa0ebc788bda03c755314513b44ddb9138afc8739cec5a`）。
- dump 内容：131 张表的建表与数据、routines/triggers/events，使用 `--single-transaction --hex-blob --set-gtid-purged=OFF --databases bkflow` 导出，包含 `CREATE DATABASE IF NOT EXISTS bkflow` 与 `USE bkflow`，无 DEFINER 语句。
- 库内已有测试数据：
  - 用户 11 个（见下表），密码统一为 `LocalTest@123456`（`sys_disabled` 为停用用户）。
  - 空间：id 1/2/3/10/11/12/14；其中 id 14 名为 `G`，`tenant_id=system`，`tenant_mode=global`。
  - 任务实例：id 66（space 14，`default_taskflow_instance`，DEBUG 创建）、67（space 14，`system_S_任务_L13`，API）、68（space 14，`S_20261221162402`，API）；此外 space 12 下有若干历史回调测试任务。
  - 周期任务：`task_periodictask` 1 条（id=1，name=S，cron `0 3 * * *`，时区 `Asia/Shanghai`，模板 space_id=13，已启用，模板快照含 `version_marker=published_v1`）。

### 本地测试用户（`local_seed_test_users.py` 种子）

| username | tenant_id | 角色/状态 |
|----------|-----------|-----------|
| admin | system | 平台管理员（默认 FakeUser，也是最常用的登录身份） |
| sys_operator | system | system 普通用户（可建空间） |
| sys_member | system | system 普通用户（可建空间/非管理员） |
| sys_outsider | system | system 普通用户（非应用开发者，不可建空间） |
| sys_disabled | system | 已停用用户（无效用户，用于验证拒绝场景） |
| default_admin | default | default 平台管理员（受租户限制） |
| default_user | default | default 普通用户（可建单租户空间） |
| tenant_a_user | tenant_a | tenant_a 普通用户（跨租户隔离对照） |
| alice | test | test 租户普通用户 |
| bob | test | test 租户普通用户 |
| carol | other | other 租户普通用户 |

密码均为 `LocalTest@123456`（仅首次创建/密码为空时写入；dump 中已带密码）。

## 3. 服务与端口

| 服务 | 端口 | 启动方式 | 说明 |
|------|------|----------|------|
| Interface | 8000 | `.idea/runConfigurations/1__Interface__8000_.xml` 或 `local_service_launcher.py interface` | `manage.py runserver 0.0.0.0:8000`，`BKFLOW_MODULE_TYPE=interface` |
| Engine | 8001 | `2__Engine__8001_.xml` 或 `local_service_launcher.py engine` | `manage.py runserver 0.0.0.0:8001`，`BKFLOW_MODULE_TYPE=engine` |
| Celery Worker | - | `3__Celery_Worker.xml` 或 `local_service_launcher.py worker` | `run_celery_worker.py`：`celery -A config worker -Q celery,default,er_execute_default,er_schedule_default,pipeline,pipeline_additional_task,pipeline_priority,service_schedule,task_common_default,node_auto_retry_default -l info -P gevent -c 100 --without-gossip --without-mingle` |
| Celery Beat | - | `4__Celery_Beat.xml` 或 `local_service_launcher.py beat` | `run_celery_beat.py`：`celery -A config beat -l info --scheduler django_celery_beat.schedulers:DatabaseScheduler` |
| Frontend Dev Server | 9007 | `5__Frontend__9007_.xml` 或 `cd frontend && npm run dev` | 访问 `http://localhost:9007`，`.env.local` 指向 `API_URL=http://localhost:8000` |
| 运行中的其他监听（采集时） | 3306 / 6379 | MySQL80 / Redis 服务 | 采集时 8000、8001、9007 均在监听 |

说明：访问 `http://localhost:8000` 时页面由 Django 渲染 `bkflow/interface/templates/base_vue.html`，前端静态资源从 `/static/bkflow/...` 加载（`STATICFILES_DIRS=[<BASE_DIR>/static]`，`DEBUG=True` 下由 runserver/staticfiles finders 提供），因此需要先把 `frontend/static` 复制到 `static/bkflow`；`staticfiles/` 仅在执行 `collectstatic` 时需要，服务启动不依赖它。

## 4. 关键环境变量（已提交在仓库中）

仓库根目录下与本机运行相关的文件（在传输分支中已纳入版本管理）：

- `.env`：完整本地环境变量（Interface 等），包含：
  - `APP_CODE=bkflow`、`BKPAAS_ENVIRONMENT=dev`、`DEBUG=True`、`ENABLE_SWAGGER_UI=True`
  - `MYSQL_NAME=bkflow`、`MYSQL_USER=bkflow`、`MYSQL_PASSWORD=123456`、`MYSQL_HOST=localhost`、`MYSQL_PORT=3306`（实际被 `local_settings.py` 覆盖为 root/123456）
  - `REDIS_HOST=localhost`、`REDIS_PORT=6379`、`REDIS_DB=0`、`BROKER_URL=CELERY_BROKER_URL=redis://localhost:6379/0`
  - `BKPAAS_MULTI_TENANT_MODE=true`、`ENABLE_MULTI_TENANT_MODE=true`、`BKAPP_ENABLE_GLOBAL_TENANT_SPACE_CREATE=true`
  - `BKFLOW_RESOURCE_ISOLATION_LEVEL=only_calculation`
  - `BKAPP_DIAGNOSTICS_*` 诊断相关开关（recovery/apply 为 false）
  - `SKIP_APIGW_CHECK=True`、`BK_APIGW_REQUIRE_EXEMPT=True`、`APP_INTERNAL_VALIDATION_SKIP=True`、`BKAPP_USE_PLAIN_AUTHENTICATION=True`、`BKPAAS_LOGIN_PLAIN_USERNAME=admin`
- `.env.common`：通用变量（与 `.env` 大部分重合，另含 `DJANGO_SETTINGS_MODULE=config.dev`、`PYTHONUNBUFFERED=1`）
- `.env.interface`：`BKFLOW_MODULE_TYPE=interface`
- `.env.engine`：`BKFLOW_MODULE_TYPE=engine`
- `.env.celery_worker` / `.env.celery_beat`：`BKFLOW_MODULE_TYPE=engine`，`CELERY_RESULT_BACKEND=redis://localhost:6379/1`
- `.env.celery_worker` / `.env.celery_beat` 与 `.idea/runConfigurations/*.xml` 中的 env 是服务启动时的实际注入来源（`local_service_launcher.py` 直接读取 XML 中的 env 与 `SCRIPT_NAME`/`SDK_HOME`）。
- `frontend/.env.local`：`DEV_HOST=localhost`、`API_URL=http://localhost:8000`

本地代码/配置覆盖文件（也在传输分支中提交）：

- `local_settings.py`：由 `config/dev.py` 末尾 `from local_settings import *` 自动加载，关键覆盖：
  - `DATABASES` → root/123456@localhost:3306，NAME=bkflow
  - `DEBUG=True`、`ROOT_URLCONF="local_urls"`、`ENABLE_SWAGGER_UI=True`
  - `STATIC_ROOT=<BASE_DIR>/staticfiles`、`STATICFILES_DIRS=[<BASE_DIR>/static]`
  - `BROKER_URL=redis://localhost:6379/0`、`CELERY_RESULT_BACKEND=redis://localhost:6379/1`
  - Django 4/5 兼容补丁（`index_together`、`_set_choices`、`ugettext_lazy`、`parse_header` 等）
  - 移除 CSRF / 登录中间件并插入 `DisableLoginMiddleware`；将 DRF 认证替换为 `local_settings.CsrfExemptSessionAuthentication`
  - 简化 `LOGGING`
  - PAASV3 / ApiGw / `account.User` 租户校验等本地 Mock，避免依赖真实蓝鲸 PaaS 接口
- `local_urls.py`：本地 `ROOT_URLCONF`，提供 `/local-login/` 多用户登录页（通过 Cookie `bkflow_local_username` 切换用户）、`/logout/` 以及 SPA history 回退。
- `local_seed_test_users.py`：写入/更新上表 11 个测试用户。
- `local_service_launcher.py`：读取 `.idea/runConfigurations/*.xml` 中的 env/SDK_HOME/脚本参数并启动 `interface|engine|worker|beat`。
- `run_interface_with_env.py` / `run_engine_with_env.py` / `run_celery_worker_with_env.py` / `run_celery_beat_with_env.py` + `env_loader.py`：加载 `.env.common` 与 `.env.<service>` 后启动服务的备用方式。
- `run_celery_worker.py` / `run_celery_beat.py`：硬编码 `D:\program\env\bkflow_env_py311\Scripts\celery.exe` 的 Celery 启动包装脚本。
- `.idea/runConfigurations/*.xml`：PyCharm 的 9 个运行配置（Interface/Engine/Worker/Beat 各有一份内联 env 版本和 `*-ENV` 加载 `.env` 版本，外加 Frontend 9007）；`SDK_HOME` 固定为 `D:\program\env\bkflow_env_py311\Scripts\python.exe`。
- `.vscode/launch.json`：VS Code 调试配置（备用）。
- `config/dev.py.local`：本地 dev 配置样本。

## 5. 版本库状态（采集时）

- 当前工作分支：`feature/full-tenant-space-refactor`
- 当前 HEAD：`4036b52862898d7e34f78b00f563f7e03b99a932`（`feat(frontend): 支持全租户空间创建与共享流程只读展示 #9999`）
- 该分支原有未跟踪文件（127 项）与忽略文件（`.env`、`.idea`、`local_*.py` 等）均已复制到传输分支 `transport/local-env-snapshot` 并提交；原分支保留不动。
- `.git/info/exclude` 原本忽略了 `local_urls.py`、`local_seed_test_users.py`、`local_service_launcher.py`（该文件本身不随 git 推送，传输分支中这三个文件已直接纳入版本管理）。
- 已提交文件清单概要：提交 `4036b528` 的全部源码 + 原工作区所有未跟踪文件（根目录分析/说明 md、测试脚本、`owner/` 需求文档、`docs/specs/` 设计稿、`bkflow/__init__.py`、`bkflow/contrib/kms_mock.py`、`bkflow/template/__init__.py`、`bkflow/utils/kms*.py`、`config/csrf_utils.py`、`scripts/start-*.ps1` 等）+ 原忽略的小体积配置/文档（`.env*`、`.idea/`、`.vscode/`、`.claude/`、`.codecc/`、`local_*.py`、`frontend/.env.local`、`bkflow/interface/templates/base_vue.html`）+ 本目录 `local-transport/`。

## 6. 传输分支未提交的内容及原因

以下内容属于可重建产物/机器相关目录，未纳入 git（避免超过 GitHub 单文件 100MB 限制和仓库体积膨胀），按 `LOCAL_RESTORE_GUIDE.md` 重建：

| 排除项 | 大小（本机） | 重建方式 |
|--------|--------------|----------|
| `frontend/node_modules/` | ~485 MB | `cd frontend && npm ci` |
| `frontend/static/` | 118 MB | `cd frontend && npm run build` |
| `static/bkflow/` | 118 MB | 复制 `frontend/static` 内容到 `static/bkflow` |
| `staticfiles/` | 118 MB | 可选：`manage.py collectstatic --noinput`（本地 DEBUG 启动不需要） |
| `D:\program\env\bkflow_env_py311`、`D:\program\env\bkflow_env` | 仓库外 | `uv venv` + `pip install -r local-transport/requirements-lock-*.txt` |
| `programenvbkflow_env_py311/` | 14 MB | 无效的 3.12 venv 残留（pyvenv.cfg 指向不存在的 `D:\program\env\bkflow_env_py312`），不使用，也不提交 |
| `.claude/mcp/bkflow-manager/node_modules/` | 7 MB | 可选：`cd .claude/mcp/bkflow-manager && npm install`（仅 Claude MCP 工具需要） |
| `__pycache__/`、`*.pyc`、`backend.log`、`backend_error.log`、`.pytest_cache/` | - | 运行期临时产物，不提交 |
| MySQL `test_bkflow` 测试库 | 0.8 MB | 测试时由 Django 自动创建；不影响本地启动 |

## 7. 已知注意事项

1. `frontend/package.json` 的 `engines` 要求 Node `>=22.23.4 <23`，但本机是 Node v24.14.1，`npm ci` 与 `npm run build` 均能成功；若新机器 npm 因 engines 报错或构建异常，请按 `.nvmrc` 安装 Node 22.23.4。
2. `local_settings.py` 硬编码了 MySQL root/123456 与两个 venv 路径（`D:\program\env\bkflow_env_py311`）；新机器如果路径不同，需同步修改 `.idea/runConfigurations/*.xml` 的 `SDK_HOME`、`local_service_launcher.py` 的回退路径、`run_celery_worker.py` / `run_celery_beat.py` 的 `celery_exe` 以及 `scripts/start-*.ps1`。
3. 服务运行在 `bkflow_env_py311`（Django 5.2.18）；仓库 `requirements.txt` 锁的是 Django 4.2.30（对应 `bkflow_env`）。两套环境用途不同，不要混用。服务启动脚本内部有 Django 5.x 兼容补丁（`local_settings.py`），因此直接用 py311 运行 `manage.py runserver` 是当前可工作的组合。
4. 运行 `manage.py`/测试脚本时注意 `DJANGO_SETTINGS_MODULE=config.dev` 与 `BKFLOW_MODULE_TYPE`；使用 `local_service_launcher.py` 或 `.idea` 配置可自动注入正确环境。此前排查发现 Engine 配置直接 import `bkflow.template.models`、Interface 配置在 Django 4.2 CLI 下 import `bkflow.task.models` 会出现 app_label 问题，属于本地兼容补丁范围，按本指南启动即可，不要随意更改 settings 模块。
5. 本地依赖 PAASV3/ApiGw 的逻辑均由 `local_settings.py` Mock；无法在本地做真实 APIGW/蓝鲸 PaaS 端到端联调。
6. 前端 8000 端口页面依赖 `static/bkflow`；未构建/未复制时首页可能空白或静态资源 404。9007 是 webpack dev server 的独立入口。
7. 启动日志里的 `[local_settings] ...` 提示、Celery Worker 初始化 30~60 秒、以及 Django DEBUG 下的调试输出属于正常现象。
