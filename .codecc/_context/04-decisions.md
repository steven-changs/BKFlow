# BKFlow 技术决策日志

> 记录重要的技术选型、架构决策和实施原因

---

## ADR-001: Celery Broker 使用 Redis 而非 RabbitMQ

**日期**: 2024-09  
**状态**: ✅ 已采纳  
**决策者**: 开发团队

### 背景
项目初期配置使用 RabbitMQ 作为 Celery Broker，但在实际运行中发现连接和稳定性问题。

### 决策
使用 Redis 替代 RabbitMQ 作为 Celery Broker 和 Result Backend。

**配置**:
```python
# config/dev.py
BROKER_URL = "redis://localhost:6379/0"
CELERY_RESULT_BACKEND = "redis://localhost:6379/1"
```

### 理由
1. **简化部署**: Redis 已用于缓存，无需额外部署 RabbitMQ
2. **维护成本**: Redis 运维成本更低，团队更熟悉
3. **性能**: 对于当前规模，Redis 性能足够
4. **稳定性**: 本地测试和生产环境都更稳定
5. **蓝鲸生态**: 蓝鲸 PaaS 默认提供 Redis，RabbitMQ 需额外申请

### 影响
- ✅ 启动脚本和配置文件统一使用 Redis
- ✅ 文档和教程都基于 Redis
- ⚠️ 不再支持 RabbitMQ 配置（除非有特殊需求）

### 相关文档
- [Celery Worker 修复记录](../.claude/memory/bkflow-celery-worker-fix.md)
- [技术文档](../.claude/memory/bkflow-technical-guide.md)

---

## ADR-002: 本地开发禁用登录验证（FakeUser）

**日期**: 2024-10  
**状态**: ✅ 已采纳  
**决策者**: 开发团队

### 背景
本地开发环境频繁调用外部登录 API (`bk-login`)，导致：
- 请求延迟增加
- 数据库连接泄漏
- 开发体验差

### 决策
在本地开发使用 `local_settings.py` + `DisableLoginMiddleware`，自动使用 FakeUser。

**实现**:
```python
# local_settings.py
class FakeUser:
    username = "admin"
    is_authenticated = True
    is_superuser = True

class DisableLoginMiddleware(MiddlewareMixin):
    def process_request(self, request):
        request.user = FakeUser()
```

### 理由
1. **避免数据库泄漏**: 不查询数据库，使用内存对象
2. **无需外部依赖**: 不依赖 bk-login 服务
3. **开发效率**: 无需登录即可测试
4. **问题隔离**: 本地配置独立，不影响生产环境

### 约束
- ⚠️ `local_settings.py` 不提交到 Git
- ⚠️ 仅用于本地开发，不部署到生产环境
- ⚠️ 生产环境必须使用正常的登录验证

### 影响
- ✅ 解决 MySQL "Too many connections" 问题
- ✅ 减少 302 重定向请求
- ✅ 提升本地开发体验

### 相关文档
- [本地开发环境优化](../owner/问题处理/本地开发环境频繁API调用和数据库连接问题.md)

---

## ADR-003: 中间件顺序调整（DisableLoginMiddleware 位置）

**日期**: 2024-10  
**状态**: ✅ 已采纳  
**决策者**: 开发团队

### 背景
Django 中间件执行顺序影响 `request.user` 的设置时机。

### 决策
将 `DisableLoginMiddleware` 放在中间件列表的最前面，确保最早设置 `request.user`。

**配置**:
```python
# config/dev.py (通过 local_settings.py 修改)
MIDDLEWARE = [
    'path.to.DisableLoginMiddleware',  # ← 必须在最前面
    'django.middleware.security.SecurityMiddleware',
    # ... 其他中间件
]
```

### 理由
1. **执行顺序**: Django 中间件按列表顺序执行
2. **依赖关系**: 后续中间件可能依赖 `request.user`
3. **避免覆盖**: 防止其他中间件覆盖 FakeUser

### 影响
- ✅ 确保所有请求都使用 FakeUser
- ✅ 其他中间件可以正常访问 `request.user`

---

## ADR-004: bamboo-pipeline 升级到 4.0.6

**日期**: 2024-11  
**状态**: ✅ 已采纳  
**决策者**: 开发团队

### 背景
随着 Python 3.11 和 Django 4.2 升级，需要升级 bamboo-pipeline 到 4.0 LTS 版本。

### 决策
从 bamboo-pipeline 3.29.11rc1 升级到 4.0.6。

**依赖变化**:
```
bamboo-pipeline==3.29.11rc1  →  bamboo-pipeline==4.0.6
```

### 理由
1. **兼容性**: 4.0.6 完全支持 Python 3.11 和 Django 4.2
2. **LTS 版本**: 4.0 是长期支持版本
3. **性能优化**: 新版本有性能改进
4. **官方推荐**: 蓝鲸官方推荐的版本

### 影响
- ✅ API 兼容，无需大规模代码改动
- ⚠️ 需要完整测试流程执行功能
- ⚠️ 部分内部 API 可能有变化

### 相关需求
- [REQ-001: Python 3.11 升级项目](./03-requirements.md#req-001)

---

## ADR-005: Celery Worker 使用 gevent 池而非 eventlet

**日期**: 2024-09  
**状态**: ✅ 已采纳  
**决策者**: 开发团队

### 背景
启动脚本最初使用 `-P eventlet`，但在 Windows 上无法正常处理任务。

### 决策
使用 `gevent` 池，并发数设为 100。

**启动命令**:
```powershell
celery -A config worker \
  -P gevent \
  -c 100 \
  -l info \
  -Q celery,default,pipeline,...
```

### 理由
1. **Windows 兼容性**: eventlet 在 Windows 上有问题
2. **高并发**: 100 并发支持决策插件等复杂场景
3. **文档验证**: 技术文档中明确推荐 gevent
4. **稳定性**: 实测 gevent 更稳定

### 对比

| 特性 | eventlet | gevent | solo | threads |
|------|----------|--------|------|---------|
| Windows 支持 | ❌ 差 | ✅ 好 | ✅ 好 | ✅ 好 |
| 并发性能 | ⚠️ 中 | ✅ 高 | ❌ 单线程 | ⚠️ 中 |
| 稳定性 | ❌ 差 | ✅ 好 | ✅ 好 | ⚠️ 中 |
| 推荐度 | ❌ | ✅ | ❌ | ⚠️ |

### 影响
- ✅ 所有启动脚本统一使用 gevent
- ✅ 文档和教程都基于 gevent
- ⚠️ 不再支持 eventlet 配置

### 相关文档
- [Celery Worker 修复记录](../.claude/memory/bkflow-celery-worker-fix.md)

---

## ADR-006: 环境变量通过 .env 文件管理

**日期**: 2024-10  
**状态**: ✅ 已采纳  
**决策者**: 开发团队

### 背景
启动脚本中硬编码环境变量，不利于管理和维护。

### 决策
使用 `.env` 文件存储环境变量，启动脚本自动加载。

**文件结构**:
```
.env.common          # 通用配置
.env.interface       # Interface 服务配置
.env.engine          # Engine 服务配置
.env.celery_worker   # Celery Worker 配置
.env.celery_beat     # Celery Beat 配置
```

**加载方式**:
```powershell
# 启动脚本中
Get-Content .env.common | ForEach-Object {
    if ($_ -match '^([^=]+)=(.+)$') {
        [Environment]::SetEnvironmentVariable($matches[1], $matches[2])
    }
}
```

### 理由
1. **集中管理**: 所有环境变量在一处配置
2. **易于维护**: 修改配置不需要改脚本
3. **安全性**: .env 文件可加入 .gitignore
4. **标准实践**: 符合 12-factor app 原则

### 影响
- ✅ 启动脚本更简洁
- ✅ 配置更改无需修改脚本
- ⚠️ .env 文件不提交到 Git（敏感信息）

### 相关文档
- `.claude/issue/environment/环境变量解析完整方案.md`

---

## ADR-007: 本地开发禁用 CSRF 保护

**日期**: 2024-10  
**状态**: ✅ 已采纳  
**决策者**: 开发团队

### 背景
本地开发环境前后端分离，CSRF 保护导致跨域请求失败。

### 决策
在 `local_settings.py` 中禁用 CSRF 保护。

**配置**:
```python
# local_settings.py
MIDDLEWARE = [m for m in MIDDLEWARE if 'CsrfViewMiddleware' not in m]
```

### 理由
1. **开发效率**: 避免 CSRF token 管理
2. **前后端分离**: 本地开发前后端端口不同
3. **安全性**: 仅本地环境，无安全风险
4. **生产隔离**: 生产环境仍保留 CSRF 保护

### 约束
- ⚠️ 仅限本地开发环境
- ⚠️ 生产环境必须启用 CSRF 保护
- ⚠️ 不提交到 Git

### 相关文档
- `.claude/issue/login-auth/INTERFACE_LOGIN_FIX_SUMMARY.md`

---

## ADR-008: 使用 PowerShell 脚本而非 Bash

**日期**: 2024-09  
**状态**: ✅ 已采纳  
**决策者**: 开发团队

### 背景
项目在 Windows 环境开发，需要选择脚本语言。

### 决策
使用 PowerShell (.ps1) 作为启动脚本语言。

### 理由
1. **原生支持**: Windows 11 内置 PowerShell
2. **功能丰富**: 比 CMD 更强大
3. **跨平台**: PowerShell Core 支持 Linux/macOS
4. **易维护**: 语法清晰，易于调试

### 影响
- ✅ 所有启动脚本使用 .ps1 格式
- ✅ 无需安装 Git Bash 或 WSL
- ⚠️ 需要设置执行策略：`Set-ExecutionPolicy RemoteSigned`

---

## ADR-009: 项目文档使用 Markdown

**日期**: 2024-09  
**状态**: ✅ 已采纳  
**决策者**: 开发团队

### 背景
需要选择项目文档格式。

### 决策
所有项目文档使用 Markdown 格式。

### 理由
1. **可读性**: 纯文本，易于阅读和编辑
2. **版本控制**: 适合 Git 管理
3. **生态支持**: 大量工具支持
4. **AI 友好**: Claude/Kiro 可直接理解

### 规范
- 中文文档使用中文文件名
- 英文关键概念保留英文
- 使用 frontmatter 记录元信息（记忆文件）

---

## 📋 决策模板

```markdown
## ADR-XXX: 决策标题

**日期**: YYYY-MM  
**状态**: 🔄 提议中 / ✅ 已采纳 / ❌ 已废弃  
**决策者**: 姓名/团队

### 背景
描述问题或需求

### 决策
简述决策内容

### 理由
1. 原因1
2. 原因2

### 影响
- ✅ 正面影响
- ⚠️ 需要注意的点
- ❌ 负面影响（如有）

### 替代方案
考虑过但未采纳的方案

### 相关文档
- 链接1
- 链接2
```

---

## 🔗 相关文档

- [需求追踪](./03-requirements.md) - 了解需求背景
- [变更记录](./05-changelog.md) - 查看实施历史
- [系统架构](./01-architecture.md) - 了解技术架构

---

**导航**: [←需求追踪](./03-requirements.md) | [变更记录→](./05-changelog.md)
