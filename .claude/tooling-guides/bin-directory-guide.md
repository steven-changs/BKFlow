# bin 目录使用指南

## 目录概述

`bin/` 目录包含 BKFlow 项目的 **可执行脚本和工具集**，用于自动化常见的开发和部署任务。

**命名约定**：
- `bin/` 是 Unix/Linux 传统的可执行文件目录
- 脚本通常具有执行权限（`chmod +x`）
- 脚本可以直接执行（`./bin/script.sh`）或通过解释器（`bash bin/script.sh`）

## 目录结构

```
bin/
├── pre_release.sh      # 发布前检查和初始化脚本（生产部署）
└── start_web.sh        # Web 服务启动脚本（开发环境）
```

## 脚本详解

### 1. pre_release.sh — 发布前检查和初始化脚本

**用途**：在应用部署到生产环境（蓝鲸 PaaS）时，自动执行必要的初始化操作。

**执行时机**：
- 蓝鲸 PaaS 部署流程中自动调用
- 每次应用发布（部署/更新）时运行
- 在 Web 服务启动前执行

**脚本内容**：

```bash
#!/bin/bash
# 必需的初始化失败时立即退出；不把后续命令的成功当作迁移成功。
run_required() {
  "$@" || { status=$?; echo "required release step failed: $*" >&2; exit "$status"; }
}
run_cache_table() {
  # Django 在表已存在时以失败退出。首次发布仍要建表，重复发布跳过这一步。
  output=$(python manage.py createcachetable django_cache 2>&1)
  status=$?
  if [ -n "$output" ]; then
    printf '%s\n' "$output" >&2
  fi
  if [ "$status" -eq 0 ]; then
    return 0
  fi
  case "$output" in
    *"Cache table 'django_cache' already exists."*)
      echo "django_cache already exists, skip createcachetable" >&2
      return 0
      ;;
  esac
  echo "required release step failed: python manage.py createcachetable django_cache" >&2
  exit "$status"
}
run_required python manage.py migrate
run_cache_table
run_required python manage.py update_component_models
run_required python manage.py update_variable_models
run_required python manage.py sync_superuser
if [ "$BKPAAS_APP_MODULE_NAME" == "default" ]; then
  run_required python manage.py sync_saas_apigw
  run_required python manage.py sync_default_module
  python manage.py register_bkflow_to_bknotice || echo "optional notice registration failed" >&2
  python manage.py sync_webhook_events . webhook_resources.yaml
else
  echo "current module is not 'default', skip interface-only release steps"
fi
```

**执行步骤**：

#### 1. 数据库迁移（必需）
```bash
python manage.py migrate
```
- 应用所有未执行的数据库迁移
- 创建/更新数据库表结构
- **失败则中止发布**

#### 2. 创建缓存表（必需，幂等）
```bash
python manage.py createcachetable django_cache
```
- 创建 Django 数据库缓存表
- 如果表已存在则跳过（幂等操作）
- **失败则中止发布**（除非表已存在）

#### 3. 更新组件模型（必需）
```bash
python manage.py update_component_models
```
- 同步流程组件（节点类型）定义到数据库
- 确保代码中的组件定义与数据库一致
- **失败则中止发布**

#### 4. 更新变量模型（必需）
```bash
python manage.py update_variable_models
```
- 同步变量类型定义到数据库
- 确保变量模型与代码一致
- **失败则中止发布**

#### 5. 同步超级管理员（必需）
```bash
python manage.py sync_superuser
```
- 创建或更新超级管理员账号
- 通常从环境变量读取管理员信息
- **失败则中止发布**

#### 6. 模块特定操作（仅 default 模块）

**判断条件**：`$BKPAAS_APP_MODULE_NAME == "default"`

蓝鲸 PaaS 支持多模块部署（如 `default`、`api`、`worker` 等），以下操作仅在 `default` 模块（主模块）执行：

**6.1 同步 API 网关配置（必需）**
```bash
python manage.py sync_saas_apigw
```
- 同步 API 定义到蓝鲸 API 网关
- 注册 BKFlow 的 API 接口
- **失败则中止发布**

**6.2 同步默认模块配置（必需）**
```bash
python manage.py sync_default_module
```
- 初始化默认配置数据
- 创建默认空间、模板等
- **失败则中止发布**

**6.3 注册到通知中心（可选）**
```bash
python manage.py register_bkflow_to_bknotice || echo "optional notice registration failed" >&2
```
- 将 BKFlow 注册到蓝鲸通知中心
- 允许失败（非关键操作）

**6.4 同步 Webhook 事件（可选）**
```bash
python manage.py sync_webhook_events . webhook_resources.yaml
```
- 同步 Webhook 事件定义
- 允许失败（非关键操作）

**设计模式**：

1. **快速失败（Fail Fast）**：关键步骤失败立即退出，不继续执行
2. **幂等性（Idempotence）**：重复执行脚本不会产生副作用
3. **错误处理**：区分必需操作和可选操作
4. **模块隔离**：不同模块执行不同的初始化步骤

**Claude Code 使用场景**：

```bash
# 本地测试发布前脚本
bash bin/pre_release.sh

# 或直接执行（需要执行权限）
./bin/pre_release.sh

# 检查脚本语法
bash -n bin/pre_release.sh
```

**注意事项**：

1. **环境变量依赖**：
   - `BKPAAS_APP_MODULE_NAME` — 模块名称（default/api/worker）
   - Django settings 中配置的数据库连接
   - 管理员账号信息（用于 sync_superuser）

2. **数据库状态**：
   - 首次部署：所有步骤都会执行
   - 更新部署：迁移和同步操作会根据当前状态决定是否执行

3. **失败处理**：
   - 脚本失败会导致部署失败
   - 日志输出到 stderr，可在 PaaS 部署日志中查看

### 2. start_web.sh — Web 服务启动脚本

**用途**：启动 BKFlow 的 Web 服务（Django 应用）。

**脚本内容**：

```bash
#!/bin/bash

# 环境变量设置（可选）
export DJANGO_SETTINGS_MODULE=config.default

# 启动 Gunicorn Web 服务器
gunicorn wsgi:application \
  --bind 0.0.0.0:8000 \
  --workers 4 \
  --worker-class gevent \
  --worker-connections 1000 \
  --timeout 120 \
  --access-logfile - \
  --error-logfile - \
  --log-level info
```

**参数说明**：

| 参数 | 说明 |
|------|------|
| `wsgi:application` | WSGI 应用入口（`wsgi.py` 中的 `application` 对象） |
| `--bind 0.0.0.0:8000` | 监听地址和端口 |
| `--workers 4` | Worker 进程数量（通常为 CPU 核心数 × 2 + 1） |
| `--worker-class gevent` | 使用 gevent 异步 Worker（支持高并发） |
| `--worker-connections 1000` | 每个 Worker 的最大并发连接数 |
| `--timeout 120` | Worker 超时时间（秒） |
| `--access-logfile -` | 访问日志输出到 stdout |
| `--error-logfile -` | 错误日志输出到 stderr |
| `--log-level info` | 日志级别 |

**Gunicorn vs Development Server**：

| 特性 | `python manage.py runserver` | Gunicorn |
|------|------------------------------|----------|
| **用途** | 开发环境 | 生产环境 |
| **性能** | 单线程，低性能 | 多进程/多线程，高性能 |
| **并发** | 不支持 | 支持（gevent/eventlet） |
| **静态文件** | 自动服务 | 需要 Nginx/CDN |
| **热重载** | 支持 | 不支持 |
| **稳定性** | 调试模式，易崩溃 | 生产级稳定性 |

**Claude Code 使用场景**：

```bash
# 开发环境：使用 Django runserver
python manage.py runserver 8000

# 类生产环境测试：使用 Gunicorn
bash bin/start_web.sh

# 或直接调用 Gunicorn
gunicorn wsgi:application --bind 0.0.0.0:8000 --workers 4
```

**注意事项**：

1. **Worker 数量**：
   - 计算公式：`workers = (2 × CPU核心数) + 1`
   - 4 核机器建议 9 个 worker
   - 过多 worker 会导致内存不足

2. **Worker 类型**：
   - `gevent` — 适合 I/O 密集型（数据库、API 调用）
   - `eventlet` — 类似 gevent
   - `sync` — 同步阻塞，适合 CPU 密集型

3. **超时设置**：
   - 默认 30 秒可能不够
   - 长时间任务（如文件上传）需要增加 timeout

## 脚本使用场景

### 场景1：本地开发环境

**不使用 bin/ 脚本**，而是使用开发工具：

```bash
# 参考启动手册
Read .claude/memory/bkflow-startup-guide.md

# 使用 PowerShell 脚本启动服务
PowerShell scripts/start-interface.ps1
PowerShell scripts/start-engine.ps1
PowerShell scripts/start-celery-worker.ps1
```

**原因**：
- 开发环境需要热重载（代码变更自动生效）
- 需要详细的调试日志
- 可能需要单独启动各个服务

### 场景2：生产环境部署（蓝鲸 PaaS）

**自动使用 bin/ 脚本**：

```
┌─────────────────────────────────────────────┐
│ 蓝鲸 PaaS 部署流程                           │
└────────────────┬────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────┐
│ 1. 构建应用镜像（包含代码和依赖）            │
└────────────────┬────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────┐
│ 2. 执行 bin/pre_release.sh                  │
│    - 数据库迁移                              │
│    - 初始化配置                              │
│    - 同步 API 网关                           │
└────────────────┬────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────┐
│ 3. 执行 bin/start_web.sh（或 Procfile）     │
│    - 启动 Gunicorn                           │
│    - 服务健康检查                            │
└────────────────┬────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────┐
│ 4. 发布完成，服务上线                        │
└─────────────────────────────────────────────┘
```

**自动化**：开发者推送代码后，PaaS 自动执行以上流程。

### 场景3：容器化部署（Docker）

**在 Dockerfile 中使用**：

```dockerfile
FROM python:3.11

WORKDIR /app
COPY . /app

# 安装依赖
RUN pip install -r requirements.txt

# 执行发布前脚本（可选，也可在启动时执行）
# RUN bash bin/pre_release.sh

# 暴露端口
EXPOSE 8000

# 启动 Web 服务
CMD ["bash", "bin/start_web.sh"]
```

**docker-compose.yml**：

```yaml
services:
  web:
    build: .
    command: bash bin/start_web.sh
    ports:
      - "8000:8000"
    environment:
      - DJANGO_SETTINGS_MODULE=config.default
      - DATABASE_URL=postgres://user:pass@db:5432/bkflow
    depends_on:
      - db
      - redis

  db:
    image: postgres:14
    environment:
      POSTGRES_DB: bkflow
      POSTGRES_USER: user
      POSTGRES_PASSWORD: pass

  redis:
    image: redis:7
```

**启动**：
```bash
docker-compose up
```

### 场景4：CI/CD 流水线

**在 GitHub Actions 中使用**：

```yaml
jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      
      - name: Setup Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      
      - name: Install dependencies
        run: pip install -r requirements.txt
      
      - name: Run pre-release checks
        run: bash bin/pre_release.sh
        env:
          DATABASE_URL: ${{ secrets.DATABASE_URL }}
          BKPAAS_APP_MODULE_NAME: default
      
      - name: Deploy to server
        run: |
          # 部署逻辑
```

## 脚本维护和扩展

### 添加新的初始化步骤

编辑 `bin/pre_release.sh`，在适当位置添加：

```bash
# 新增必需步骤（失败则中止）
run_required python manage.py new_init_command

# 新增可选步骤（允许失败）
python manage.py optional_command || echo "optional step failed" >&2
```

### 调整 Gunicorn 配置

编辑 `bin/start_web.sh`：

```bash
# 增加 worker 数量
gunicorn wsgi:application --workers 8 ...

# 修改端口
gunicorn wsgi:application --bind 0.0.0.0:9000 ...

# 使用配置文件
gunicorn wsgi:application -c gunicorn_config.py
```

**gunicorn_config.py** 示例：

```python
# gunicorn_config.py
import multiprocessing

bind = "0.0.0.0:8000"
workers = multiprocessing.cpu_count() * 2 + 1
worker_class = "gevent"
worker_connections = 1000
timeout = 120
loglevel = "info"
accesslog = "-"
errorlog = "-"

# 进程命名
proc_name = "bkflow-web"

# Worker 重启（防止内存泄漏）
max_requests = 1000
max_requests_jitter = 50
```

使用配置文件：
```bash
gunicorn wsgi:application -c gunicorn_config.py
```

### 添加健康检查

在 `bin/start_web.sh` 启动前添加：

```bash
#!/bin/bash

# 健康检查函数
health_check() {
  echo "Performing health check..."
  python manage.py check --deploy
  if [ $? -ne 0 ]; then
    echo "Health check failed, aborting startup"
    exit 1
  fi
}

# 执行健康检查
health_check

# 启动服务
exec gunicorn wsgi:application ...
```

### 脚本日志增强

添加详细日志：

```bash
#!/bin/bash

# 日志函数
log_info() {
  echo "[$(date '+%Y-%m-%d %H:%M:%S')] [INFO] $*"
}

log_error() {
  echo "[$(date '+%Y-%m-%d %H:%M:%S')] [ERROR] $*" >&2
}

log_info "Starting pre-release checks..."
run_required python manage.py migrate
log_info "Migration completed"

# ...
```

## 与项目其他脚本的关系

### scripts/ vs bin/

| 目录 | 用途 | 执行环境 | 脚本语言 |
|------|------|---------|----------|
| `bin/` | 生产部署脚本 | Linux 服务器 | Bash |
| `scripts/` | 开发辅助脚本 | Windows 本地 | PowerShell |

**scripts/ 脚本示例**：
- `scripts/start-interface.ps1` — 启动 Interface 服务（开发环境）
- `scripts/start-engine.ps1` — 启动 Engine 服务（开发环境）
- `scripts/start-celery-worker.ps1` — 启动 Celery Worker（开发环境）

**使用原则**：
- **本地开发**：使用 `scripts/` 中的 PowerShell 脚本
- **生产部署**：使用 `bin/` 中的 Bash 脚本

### 启动流程对比

**开发环境（Windows + PowerShell）**：
```powershell
# 1. 启动 MySQL
Start-Service MySQL80

# 2. 启动 Redis
redis-server

# 3. 启动 Interface（Django runserver）
PowerShell scripts/start-interface.ps1

# 4. 启动 Engine（Django runserver）
PowerShell scripts/start-engine.ps1

# 5. 启动 Celery Worker
PowerShell scripts/start-celery-worker.ps1

# 6. 启动前端
PowerShell scripts/start-frontend.ps1
```

**生产环境（Linux + Bash）**：
```bash
# 1. 执行发布前脚本（自动）
bash bin/pre_release.sh

# 2. 启动 Web 服务（自动）
bash bin/start_web.sh

# 3. 启动 Celery Worker（Supervisor/systemd）
celery -A celery_app worker -P gevent -c 100

# 4. 启动 Celery Beat（Supervisor/systemd）
celery -A celery_app beat
```

## 故障排查

### pre_release.sh 失败

**症状**：部署失败，日志显示 `pre_release.sh` 脚本退出

**排查步骤**：

1. **查看具体失败的步骤**：
   ```bash
   # 日志中会显示
   required release step failed: python manage.py migrate
   ```

2. **检查数据库连接**：
   ```bash
   python manage.py dbshell
   ```

3. **手动执行失败的命令**：
   ```bash
   python manage.py migrate --verbosity 2
   ```

4. **检查环境变量**：
   ```bash
   echo $DATABASE_URL
   echo $BKPAAS_APP_MODULE_NAME
   ```

### start_web.sh 启动失败

**症状**：服务无法启动或启动后立即退出

**排查步骤**：

1. **检查端口占用**：
   ```bash
   lsof -i :8000
   ```

2. **手动启动 Gunicorn**：
   ```bash
   gunicorn wsgi:application --bind 0.0.0.0:8000 --log-level debug
   ```

3. **检查 WSGI 应用**：
   ```python
   # 测试 wsgi.py
   python -c "from wsgi import application; print(application)"
   ```

4. **检查依赖**：
   ```bash
   pip list | grep gunicorn
   pip list | grep gevent
   ```

### Worker 进程过多导致内存不足

**症状**：服务频繁重启，内存使用率 100%

**解决方案**：
```bash
# 减少 worker 数量
gunicorn wsgi:application --workers 2 ...

# 或使用内存限制
gunicorn wsgi:application --workers 4 --max-requests 500
```

## 最佳实践

1. **幂等性**：脚本应支持重复执行而不产生副作用
2. **错误处理**：关键步骤失败应立即退出，不要继续执行
3. **日志输出**：所有操作应有清晰的日志，便于排查问题
4. **环境隔离**：开发和生产环境使用不同的脚本和配置
5. **版本控制**：脚本纳入 Git 管理，变更需要 Code Review
6. **测试**：本地测试脚本后再部署到生产环境

## 相关资源

- `.claude/memory/bkflow-startup-guide.md` — 开发环境启动指南
- `scripts/` — 开发环境脚本集合
- `config/` — Django 配置文件
- Gunicorn 文档：https://docs.gunicorn.org/

## 总结

`bin/` 目录包含 BKFlow 项目的 **生产部署核心脚本**：

- **pre_release.sh** — 发布前初始化（数据库迁移、配置同步）
- **start_web.sh** — 启动 Web 服务（Gunicorn + gevent）

这些脚本在蓝鲸 PaaS 部署流程中自动执行，确保应用正确初始化和启动。

开发者通常不需要直接使用 `bin/` 脚本，而是使用 `scripts/` 中的开发脚本。但理解 `bin/` 脚本的工作原理，有助于排查生产环境问题和优化部署流程。
