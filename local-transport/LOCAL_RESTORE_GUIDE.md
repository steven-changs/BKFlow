# BKFlow 本地环境完整恢复指南（新电脑 / AI 复现用）

本指南用于把当前电脑的 BKFlow 本地开发环境完整复现到一台新 Windows 电脑上：拉取代码、恢复数据库、重建虚拟环境与前端产物、启动全部服务并验证。环境事实细节见同目录 `environment-info.md`。

- 方案：通过 GitHub fork 上的传输分支 `transport/local-env-snapshot` 携带全部源码、本地配置（`.env*`、`local_settings.py`、`.idea` 运行配置等）、脚本、本地文档、Python 依赖锁文件和 MySQL dump；`node_modules`、前端构建产物、venv 在新电脑按锁文件重建。
- 基线：分支基于 `feature/full-tenant-space-refactor` 的提交 `4036b52862898d7e34f78b00f563f7e03b99a932`，**不要把它合并回功能分支**。
- 远程：`origin = git@github.com:steven-changs/BKFlow.git`（public 仓库，已包含本地密钥/配置）。
- 本指南默认目录：仓库 `D:\program\project\BAK1\BKFlow`，虚拟环境 `D:\program\env\bkflow_env_py311` 与 `D:\program\env\bkflow_env`。如果新电脑放在别的盘/路径，**必须全局替换**这些路径（见第 9 节）。

---

## 1. 新电脑需要先安装的软件

| 软件 | 版本要求 | 本机实际版本 | 说明 |
|------|----------|--------------|------|
| Git | 任意较新版本 | - | 需要能通过 SSH 访问 GitHub（或改用 HTTPS clone） |
| MySQL | 8.0.x | 8.0.37 | 端口 3306；root 密码设为 `123456`（或改 `local_settings.py`）；字符集 `utf8mb4` |
| Redis | 5.x / 6.x / 7.x 均可 | 5.0.14.1 | 端口 6379，无密码；本机使用 Windows 服务 `Redis` |
| uv（或 Python 3.11） | Python 3.11.15 | uv 0.11.29 / CPython 3.11.15 | 用于创建两个虚拟环境，建议保持 3.11.15 |
| Node.js + npm | `.nvmrc` 为 22.23.4；engines `>=22.23.4 <23` | Node v24.14.1 / npm 11.11.0 | 本机用 24.14.1 构建成功；若构建异常请换 22.23.4 |
| PyCharm（可选） | 任意较新版本 | - | 若不使用 PyCharm，可直接用命令行启动脚本 |

Windows 服务启动（管理员 PowerShell）：

```powershell
Start-Service MySQL80
Start-Service Redis
Get-Service MySQL80, Redis
```

如果不是通过 Windows 服务安装，请自行启动 `mysqld`（读取 `my.ini`，3306）和 `redis-server`（6379）。

---

## 2. 拉取代码（传输分支）

```powershell
cd D:\program\project\BAK1
git clone git@github.com:steven-changs/BKFlow.git BKFlow
cd BKFlow
git checkout transport/local-env-snapshot
git log -1 --oneline
```

若没有配置 GitHub SSH key，改用 HTTPS：

```powershell
git clone https://github.com/steven-changs/BKFlow.git BKFlow
```

期望 `git log -1 --oneline` 显示传输分支最新提交（父提交为 `4036b528 feat(frontend): 支持全租户空间创建与共享流程只读展示 #9999`）。

可选：如需要保留上游仓库关联：

```powershell
git remote add upstream https://github.com/TencentBlueKing/BKFlow.git
```

说明：在传输分支上，`.env`、`.idea/`、`.vscode/`、`.claude/`、`.codecc/`、`local_settings.py`、`local_urls.py`、`local_seed_test_users.py`、`local_service_launcher.py`、`frontend/.env.local`、`bkflow/interface/templates/base_vue.html` 等原本被忽略的文件都**已被 git 跟踪**，clone 后直接存在，无需手动补文件。

---

## 3. 恢复 MySQL 数据库

仓库自带完整 dump：`local-transport/bkflow_db.sql`（2.2 MB，131 张表，含建库语句）。

1）确认 MySQL root 密码为 `123456`（`local_settings.py` 中 `DATABASES` 使用 `root/123456@localhost:3306`）。

- 如果新机器 root 密码不同，任选其一：
  - 修改 MySQL root 密码：`ALTER USER 'root'@'localhost' IDENTIFIED BY '123456';`
  - 或编辑 `local_settings.py` 中 `DATABASES["default"]` 的 `USER`/`PASSWORD`。

2）导入 dump（两种等价写法，任选其一）：

```powershell
# PowerShell 推荐：使用 mysql 客户端 source 命令
& "D:\MySQL\MySQL Server 8.0\bin\mysql.exe" --default-character-set=utf8mb4 -h 127.0.0.1 -P 3306 -u root -p123456 -e "source D:/program/project/BAK1/BKFlow/local-transport/bkflow_db.sql"
```

```bash
# Git Bash / cmd 重定向写法
mysql --default-character-set=utf8mb4 -h 127.0.0.1 -P 3306 -u root -p123456 < local-transport/bkflow_db.sql
```

3）校验导入结果：

```powershell
& "D:\MySQL\MySQL Server 8.0\bin\mysql.exe" -h 127.0.0.1 -P 3306 -u root -p123456 -N -e "SELECT COUNT(*) FROM information_schema.tables WHERE table_schema='bkflow'; SELECT COUNT(*) FROM bkflow.account_user;"
```

期望：表数量 `131`，用户数 `11`。

说明：
- 无需再执行 `migrate`（dump 已包含全部表结构与 `django_migrations` 记录）；如确需检查：`D:\program\env\bkflow_env_py311\Scripts\python.exe manage.py showmigrations --plan`（需先注入 `.env` 环境变量，见第 6 节）。
- `test_bkflow`（pytest 测试库）不在 dump 中，测试运行时会自动创建。
- dump 里 `CREATE DATABASE IF NOT EXISTS \`bkflow\` ... utf8mb4`，如果目标实例已存在同名库，会重建其中表。

---

## 4. 重建两个 Python 3.11 虚拟环境

项目需要两套虚拟环境（用途不同，不要合并）：

| 路径 | 用途 | Django |
|------|------|--------|
| `D:\program\env\bkflow_env_py311` | Interface / Engine / Celery Worker / Beat 实际运行环境 | 5.2.18 |
| `D:\program\env\bkflow_env` | CLI 管理脚本、`local_seed_test_users.py`、pytest 等 | 4.2.30 |

安装（在仓库根目录执行）：

```powershell
# 1) 安装 Python 3.11.15（如已安装可跳过）
uv python install 3.11.15

# 2) 创建两个虚拟环境
uv venv D:\program\env\bkflow_env_py311 --python 3.11.15
uv venv D:\program\env\bkflow_env --python 3.11.15

# 3) 安装依赖（使用提交在 local-transport 的精确锁文件）
D:\program\env\bkflow_env_py311\Scripts\python.exe -m pip install -r local-transport\requirements-lock-py311-live.txt
D:\program\env\bkflow_env\Scripts\python.exe -m pip install -r local-transport\requirements-lock-py311-cli.txt
```

如果 `pip install` 在 `bk-kms-sdk==1.0.0` 处失败（该包可能不在公共 PyPI），先安装仓库自带的 wheel，再重试锁文件：

```powershell
D:\program\env\bkflow_env_py311\Scripts\python.exe -m pip install .\bk_kms_sdk-1.0.0-py3-none-any.whl
D:\program\env\bkflow_env\Scripts\python.exe -m pip install .\bk_kms_sdk-1.0.0-py3-none-any.whl
D:\program\env\bkflow_env_py311\Scripts\python.exe -m pip install -r local-transport\requirements-lock-py311-live.txt
D:\program\env\bkflow_env\Scripts\python.exe -m pip install -r local-transport\requirements-lock-py311-cli.txt
```

校验版本：

```powershell
D:\program\env\bkflow_env_py311\Scripts\python.exe --version
D:\program\env\bkflow_env_py311\Scripts\python.exe -c "import django; print(django.get_version())"
D:\program\env\bkflow_env\Scripts\python.exe -c "import django; print(django.get_version())"
```

期望：两套均为 `Python 3.11.15`；Django 分别为 `5.2.18`（py311）和 `4.2.30`（cli）。

> 不要使用仓库里遗留的 `programenvbkflow_env_py311/` 目录：它是无效的 3.12 venv 残留（`pyvenv.cfg` 指向不存在的 `D:\program\env\bkflow_env_py312`），未提交到传输分支。

---

## 5. 构建前端并复制到运行时静态目录

服务访问 `http://localhost:8000` 使用 `static/bkflow` 下的构建产物（由 `npm run build` 输出到 `frontend/static`，两者内容一致）。`frontend/node_modules`、`frontend/static`、`static/bkflow`、`staticfiles` 均未提交。

```powershell
cd D:\program\project\BAK1\BKFlow\frontend
npm ci
npm run build
```

构建完成后复制产物（仍在 `frontend` 目录执行）：

```powershell
Remove-Item -Recurse -Force ..\static\bkflow -ErrorAction SilentlyContinue
New-Item -ItemType Directory -Force ..\static\bkflow | Out-Null
Copy-Item -Recurse -Force .\static\* ..\static\bkflow\
cd ..
```

Git Bash 等价写法：

```bash
rm -rf static/bkflow && mkdir -p static/bkflow && cp -r frontend/static/. static/bkflow/
```

验证：

```powershell
Test-Path static\bkflow\index-prod.html
(Get-ChildItem -Recurse -File static\bkflow).Count
```

期望文件数约 160（本机为 160 个文件 / 118 MB）。`staticfiles/` 目录只在需要执行 `collectstatic` 时生成，本机 `DEBUG=True` 的 runserver 直接通过 `STATICFILES_DIRS=[<BASE_DIR>/static]` 提供 `/static/`，**不生成 `staticfiles/` 也能正常访问**。

如果 `npm ci` 因 Node 版本（engines `>=22.23.4 <23`）报错，请安装 `.nvmrc` 指定的 Node 22.23.4 后重试。

---

## 6. 启动服务

### 方式 A（推荐，命令行启动）：使用 `local_service_launcher.py`

该脚本会解析 `.idea/runConfigurations/*.xml` 中内联的环境变量、`SDK_HOME`、脚本与参数，自动合并 Interface 通用 env 后启动目标服务。打开 **4 个 PowerShell 窗口**，均在仓库根目录 `D:\program\project\BAK1\BKFlow` 执行：

```powershell
# 窗口 1：Interface（8000）
cd D:\program\project\BAK1\BKFlow
& "D:\program\env\bkflow_env_py311\Scripts\python.exe" local_service_launcher.py interface
```

```powershell
# 窗口 2：Engine（8001）
cd D:\program\project\BAK1\BKFlow
& "D:\program\env\bkflow_env_py311\Scripts\python.exe" local_service_launcher.py engine
```

```powershell
# 窗口 3：Celery Worker（初始化约 30~60 秒）
cd D:\program\project\BAK1\BKFlow
& "D:\program\env\bkflow_env_py311\Scripts\python.exe" local_service_launcher.py worker
```

```powershell
# 窗口 4：Celery Beat
cd D:\program\project\BAK1\BKFlow
& "D:\program\env\bkflow_env_py311\Scripts\python.exe" local_service_launcher.py beat
```

可选：前端开发服务器（9007，仅需要热更新调试前端时启动；日常直接用 8000 端口的构建产物即可）：

```powershell
cd D:\program\project\BAK1\BKFlow\frontend
npm run dev
```

### 方式 B（PyCharm）

用 PyCharm 打开仓库目录，`.idea/runConfigurations` 已随分支提交，运行列表中会有：

- `1. Interface (8000)` / `1-ENV. Interface (8000)`
- `2. Engine (8001)` / `2-ENV. Engine (8001)`
- `3. Celery Worker` / `3-ENV. Celery Worker`
- `4. Celery Beat` / `4-ENV. Celery Beat`
- `5. Frontend (9007)`

直接依次运行非 `-ENV` 版本即可（env 已内联在 XML 中，`SDK_HOME` 指向 `D:\program\env\bkflow_env_py311\Scripts\python.exe`）。`-ENV` 版本通过 `run_*_with_env.py` + `env_loader.py` 加载 `.env.common` / `.env.<service>`，是备用方式。

启动顺序：Interface → Engine → Celery Worker → Celery Beat。停服务可运行仓库自带脚本：

```powershell
cd D:\program\project\BAK1\BKFlow
.\scripts\stop-all.ps1
```

（该脚本会结束占用 8000/8001/9007 的进程和名称含 `celery` 的进程，不会停止 MySQL/Redis。）

### 环境变量是如何加载的

- `.idea/runConfigurations/*.xml` 中的 `<env>` 就是 `.env` / `.env.common` / `.env.<service>` 的对应内容（含 `DJANGO_SETTINGS_MODULE=config.dev`、`BKFLOW_MODULE_TYPE`、`APP_CODE=bkflow`、Redis/MQ、诊断开关等）。
- `DJANGO_SETTINGS_MODULE=config.dev` → `config/dev.py` 末尾自动 `from local_settings import *` → 应用 root/123456 数据库、`ROOT_URLCONF=local_urls`、Django 5.x 兼容补丁、禁用登录/CSRF 中间件、本地 Mock 等。
- `.env` 文件保留在仓库根目录供 `env_loader.py` 与人工脚本读取；注意 `.env` 中 `MYSQL_USER=bkflow` 在本机不可用，实际生效值是 `local_settings.py` 的 `root/123456`。

---

## 7. 验证环境

1）端口监听检查：

```powershell
Get-NetTCPConnection -LocalPort 3306,6379,8000,8001,9007 -State Listen -ErrorAction SilentlyContinue |
  Select-Object LocalAddress, LocalPort, OwningProcess | Format-Table -AutoSize
```

期望至少能看到 3306、6379、8000（以及 8001；若启用了前端 dev server 则还有 9007）。

2）启动日志关键字：

- Interface/Engine 日志出现 `[local_settings] 本地开发配置已加载`、`Starting development server at http://0.0.0.0:8000/`（Engine 为 8001）。
- Celery Worker 出现 `celery@... ready.`（需等待 30~60 秒）。
- Celery Beat 正常调度，无数据库连接错误。

3）页面与登录验证：

- 打开 `http://localhost:8000/local-login/`，页面会列出 11 个本地测试用户（admin、sys_operator、sys_member、sys_outsider、sys_disabled、default_admin、default_user、tenant_a_user、alice、bob、carol），点击“以此用户登录”即可切换身份（通过 Cookie `bkflow_local_username`）。
- 默认未选择时以 FakeUser(admin) 身份访问 `/`。
- 登录后访问 `http://localhost:8000/` 应能看到 BKFlow 前端页面（依赖 `static/bkflow` 构建产物）。
- Swagger UI 已启用：`http://localhost:8000/swagger/`。
- 测试数据：空间 id 14（名称 `G`，`tenant_mode=global`，`tenant_id=system`）；space 14 下有任务实例 id 66/67/68；周期任务 id 1（cron `0 3 * * *`，Asia/Shanghai，已启用）；历史回调测试数据在 space 12。

4）可选：重置测试用户密码/补齐测试用户（dump 已包含，重复执行幂等）：

```powershell
cd D:\program\project\BAK1\BKFlow
D:\program\env\bkflow_env\Scripts\python.exe local_seed_test_users.py
```

脚本输出 “==== 测试用户就绪 ====”，密码统一重置为 `LocalTest@123456`（仅对新建或密码为空的用户写入）。

5）可选：调用本地 API 冒烟（示例，登录 Cookie 可用浏览器获取）：

```powershell
Invoke-WebRequest http://localhost:8000/local-login/ -UseBasicParsing | Select-Object StatusCode
```

---

## 8. 给新电脑上 AI 的复现提示词

可以直接把下面这段发给新电脑上的 AI 代理：

```text
你在 Windows 上工作，目标是在本机复现 BKFlow 本地开发环境并成功启动。
1. 先阅读仓库根目录 local-transport/LOCAL_RESTORE_GUIDE.md 和 local-transport/environment-info.md，以及 .env、.env.common、local_settings.py、.idea/runConfigurations/*.xml。
2. 确认已安装 MySQL 8（3306，root/123456）、Redis（6379，无密码）、uv（Python 3.11.15）、Node（22.23.4 或 24.x）。
3. 导入 local-transport/bkflow_db.sql 到 MySQL 的 bkflow 库（utf8mb4），校验 131 张表、11 个测试用户。
4. 按指南第 4 节创建 D:\program\env\bkflow_env_py311（Django 5.2.18，运行服务）和 D:\program\env\bkflow_env（Django 4.2.30，CLI），并用 local-transport/requirements-lock-py311-live.txt / requirements-lock-py311-cli.txt 安装依赖。
5. 在 frontend 目录执行 npm ci、npm run build，并把 frontend/static 内容复制到 static/bkflow。
6. 用 D:\program\env\bkflow_env_py311\Scripts\python.exe local_service_launcher.py interface|engine|worker|beat 分别启动 4 个服务；可选在 frontend 目录 npm run dev 启动 9007。
7. 验证 8000/8001 监听、Celery Worker ready、http://localhost:8000/local-login/ 返回 200，并用 admin 登录打开 http://localhost:8000/。
若路径不同，先修改 .idea/runConfigurations/*.xml 的 SDK_HOME、local_service_launcher.py、run_celery_worker.py、run_celery_beat.py 与 scripts/start-*.ps1 中的绝对路径。不要执行 git clean -fdx，也不要把本地配置改回忽略状态。
```

---

## 9. 路径不同时的修改清单

若虚拟环境或 MySQL 安装路径与本机不同，需检查并修改：

| 位置 | 需要修改的内容 |
|------|----------------|
| `.idea/runConfigurations/*.xml` | `SDK_HOME`（默认 `D:\program\env\bkflow_env_py311\Scripts\python.exe`） |
| `local_service_launcher.py` | `python_exe` 回退默认值 |
| `run_celery_worker.py`、`run_celery_beat.py` | `celery_exe` 绝对路径 |
| `run_celery_worker_with_env.py`、`run_celery_beat_with_env.py` | `celery_exe` 绝对路径 |
| `scripts/start-*.ps1`、`run_migrate.ps1`、`重启服务指南.ps1` | `D:\program\env\bkflow_env_py311` 路径 |
| `local_settings.py` | 如 MySQL 账号/密码/端口不同，修改 `DATABASES` |
| `local_seed_test_users.py` 文档注释 | 仅注释中的示例路径，不影响执行 |

---

## 10. 传输分支包含 / 排除内容

### 已包含（git 跟踪）

- 基线提交 `4036b52862898d7e34f78b00f563f7e03b99a932` 的全部源码。
- 原工作区所有未跟踪文件（127 项），例如：根目录各类问题分析/修复说明 md、测试脚本（`check_*.py`、`test_*.py`、`test-*.ps1`）、`analyze_pdf_content.py`、`convert_word_to_md.py`、`fix_pipeline_eri*.py`、`git_commit_commands.*`、`update_pycharm_configs.py`、`app_desc.patch`、`app_desc.yaml.original`、`requirements_no_kms.txt`、`bk_kms_sdk-1.0.0-py3-none-any.whl`、`bkflow/__init__.py`、`bkflow/contrib/kms_mock.py`、`bkflow/template/__init__.py`、`bkflow/utils/kms.py`、`bkflow/utils/kms_example.py`、`config/csrf_utils.py`、`docs/KMS_*.md`、`docs/specs/*.md`、`owner/`（需求文档与测试工具）、`scripts/` 下的启动/诊断脚本、`celery_app.py.kms_backup` 等。
- 原 `.gitignore` 忽略但已强制加入的本地配置/文档/脚本：`.env`、`.env.common`、`.env.interface`、`.env.engine`、`.env.celery_worker`、`.env.celery_beat`、`.idea/`、`.vscode/`、`.claude/`、`.codecc/`、`local_settings.py`、`local_urls.py`、`local_seed_test_users.py`、`local_service_launcher.py`、`frontend/.env.local`、`config/dev.py.local`、`bkflow/interface/templates/base_vue.html`。
- 本目录 `local-transport/`：
  - `LOCAL_RESTORE_GUIDE.md`（本文件）
  - `environment-info.md`（环境信息快照）
  - `bkflow_db.sql`（MySQL `bkflow` 库完整 dump，2.2 MB）
  - `requirements-lock-py311-live.txt`（运行环境 `bkflow_env_py311` 的 `pip freeze`，143 项，SHA256 `43d0e0b287ecf722ded621c8f8d01a109357fefcfe8cf946c25ecbcdacae5289`）
  - `requirements-lock-py311-cli.txt`（CLI 环境 `bkflow_env` 的 `pip freeze`，169 项，SHA256 `e93992727d1b1f552d518fca37b95a01d369a58857b1f77e0337305193b13f42`）
- `.env` 与本地配置中含本地开发密钥/口令，仅因该 fork 是 public 且使用者确认接受泄露风险才提交；不要合入上游或公共 PR。

### 未包含（按需重建）

| 项目 | 原因 | 重建命令 |
|------|------|----------|
| `frontend/node_modules/` | 485 MB，平台相关 | `cd frontend; npm ci` |
| `frontend/static/` | 118 MB 构建产物 | `cd frontend; npm run build` |
| `static/bkflow/` | 118 MB 运行时静态副本 | 复制 `frontend/static` 内容 |
| `staticfiles/` | 118 MB，DEBUG 启动不需要 | 可选 `manage.py collectstatic --noinput` |
| `D:\program\env\bkflow_env_py311`、`D:\program\env\bkflow_env` | 在仓库外且体积大 | 第 4 节 uv + pip 锁文件 |
| `programenvbkflow_env_py311/` | 指向不存在 Python3.12 的无效 venv 残留 | 不使用，不重建 |
| `.claude/mcp/bkflow-manager/node_modules/` | 7 MB，仅 MCP 工具用 | 可选 `cd .claude/mcp/bkflow-manager; npm install` |
| `__pycache__/`、`*.pyc`、`backend.log`、`backend_error.log`、`.pytest_cache/` | 临时产物 | 自动生成 |
| MySQL `test_bkflow` | 测试库 | pytest 自动创建 |

---

## 11. 常见问题排查

1. **`ERROR 1045 (28000): Access denied for user 'bkflow'@'localhost'`**
   本机 `.env` 中的 `MYSQL_USER=bkflow` 未创建或无权限，实际运行使用 `local_settings.py` 里的 `root/123456`。导入/检查数据库请用 `root/123456`；若改了 root 密码，同步修改 `local_settings.py`。

2. **访问 `http://localhost:8000/` 空白、样式丢失或静态 404**
   检查 `static/bkflow/index-prod.html` 是否存在且包含 `css/js` 文件；未执行第 5 节构建/复制步骤时必然如此。重新执行 `npm run build` 并复制到 `static/bkflow`。

3. **页面能打开但接口 401/403 或被重定向到登录**
   确认服务使用 `local_service_launcher.py` 或 `.idea/runConfigurations/1__Interface__8000_.xml` 启动（注入了 `BKPAAS_LOGIN_EXEMPT=True`、`BKAPP_USE_PLAIN_AUTHENTICATION=True`、`SKIP_APIGW_CHECK=True` 等变量），并且 `config/dev.py` 成功导入了 `local_settings.py`（日志应有 `[local_settings] 本地开发配置已加载`）。使用 `/local-login/` 切换测试用户。

4. **`npm ci` 报 engines/Node 版本不兼容**
   `frontend/package.json` 声明 `>=22.23.4 <23`；本机实际用 Node v24.14.1 成功。如遇兼容问题，安装 `.nvmrc` 指定的 Node 22.23.4。

5. **Celery Worker 启动慢或任务不执行**
   Worker 初始化 30~60 秒属正常；确认 Redis 6379 可用、启动参数包含 `-P gevent -c 100` 和全部队列（见 `run_celery_worker.py`），且 `CELERY_BROKER_URL=redis://localhost:6379/0`、`CELERY_RESULT_BACKEND=redis://localhost:6379/1`。

6. **Engine/Interface 启动报模型 import 或 app_label 错误**
   使用 `local_service_launcher.py` / `.idea` 配置启动（py311 + Django 5.2.18 + `local_settings.py` 补丁）。不要用 CLI 环境的 Django 4.2 直接跑运行服务，也不要随意更改 `DJANGO_SETTINGS_MODULE` 与 `BKFLOW_MODULE_TYPE`。

7. **`pip install` 找不到 `bk-kms-sdk==1.0.0`**
   使用仓库根目录的 `bk_kms_sdk-1.0.0-py3-none-any.whl` 先安装（见第 4 节）。

8. **端口被占用**
   先执行 `.\scripts\stop-all.ps1`，或手动结束占用 8000/8001/9007 的进程（MySQL/Redis 不要结束）。Python 服务进程可在任务管理器/`Get-Process python` 中排查。

9. **后续在传输分支上开发**
   传输分支上所有本地文件均被跟踪，`git status` 初始为干净；可以基于它新建个人分支继续开发，但**不要**把该分支合并进 `feature/full-tenant-space-refactor` 或上游 PR。若切回原功能分支，请勿执行 `git clean -fdx`（会删除 `.env`/`.idea`/`local_*.py` 等本地配置）；建议保留一份 `local-transport/bkflow_db.sql` 以便随时恢复数据。
