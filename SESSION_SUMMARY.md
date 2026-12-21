# Django 4.2 兼容性修复会话总结

## 会话时间
2026-10-23

## 项目
BKFlow - 蓝鲸流程引擎服务

## 问题背景
项目需要从 Django 3.2 升级到 Django 4.2，存在多个兼容性问题需要修复。

---

## 已完成的工作

### 1. 分支管理

#### 创建的分支
- **分支名**: `fix/django42-compatibility-clean`
- **基于**: `upstream/master` (commit: 18657a9f)
- **目的**: 创建干净的 Django 4.2 兼容性修复分支，不包含其他无关提交

#### 提交历史
```bash
git log --oneline fix/django42-compatibility-clean
97281027 fix: 修复 Django 4.2 CSRF 和 ALLOWED_HOSTS 配置问题 #967
535ccd85 fix: 修复 Django 4.2 兼容性问题 - 404 错误处理器导致前端路由返回 500 #967
```

---

### 2. 修复的问题

#### 问题 1: 404 错误处理器导致前端路由返回 500 (P1)
**文件**: `bkflow/utils/django_error_hanlder.py`

**问题描述**:
- Django 4.2 要求中间件必须传入 `get_response` 参数
- `LoginRequiredMiddleware()` 初始化时缺少必需参数
- 导致前端单页应用路由访问时返回 500 错误

**修复方案**:
```python
# 修复前
middleware = LoginRequiredMiddleware()

# 修复后
def dummy_get_response(request):
    """Django 4.2 兼容：中间件需要 get_response 参数"""
    return None

middleware = LoginRequiredMiddleware(dummy_get_response)
```

**Cherry-pick 来源**: commit `b630a922` (来自其他分支)

---

#### 问题 2: 缺少 Django 4.2 必需的 CSRF_TRUSTED_ORIGINS 配置 (P1)
**文件**: `config/default.py`, `config/prod.py`, `config/stag.py`

**问题描述**:
- Django 4.2 新增 `CSRF_TRUSTED_ORIGINS` 必需配置
- 缺少此配置导致 PaaS 部署后跨源 POST 请求被 403 拒绝

**修复方案**:
在 `config/default.py` 中添加配置函数:
```python
def setup_django42_csrf_origins():
    """
    配置 Django 4.2 必需的 CSRF_TRUSTED_ORIGINS
    
    优先级：
    1. BKAPP_CSRF_TRUSTED_ORIGINS 环境变量（逗号分隔）
    2. BKPAAS_URL 环境变量（自动提取 scheme://netloc）
    3. 空列表
    """
    _csrf_origins_str = os.getenv("BKAPP_CSRF_TRUSTED_ORIGINS", "")
    if _csrf_origins_str:
        return [origin.strip() for origin in _csrf_origins_str.split(",") if origin.strip()]

    _bkpaas_url = os.getenv("BKPAAS_URL", "")
    if _bkpaas_url:
        parsed = urlparse(_bkpaas_url)
        if parsed.scheme and parsed.netloc:
            _origin = f"{parsed.scheme}://{parsed.netloc}"
            csrf_origins = [_origin]
            # 同时添加另一协议的源（http/https 互转）
            if parsed.scheme == "https":
                csrf_origins.append(f"http://{parsed.netloc}")
            elif parsed.scheme == "http":
                csrf_origins.append(f"https://{parsed.netloc}")
            return csrf_origins

    return []
```

在 `config/prod.py` 和 `config/stag.py` 中调用:
```python
CSRF_TRUSTED_ORIGINS = default.setup_django42_csrf_origins()
```

**关键点**:
- 使用 `urlparse` 提取 `scheme://netloc`，去除路径和尾斜杠
- 避免 Django CSRF 校验因格式问题导致 403 错误

---

#### 问题 3: ALLOWED_HOSTS 配置不当 (P2)
**文件**: `config/default.py`, `config/prod.py`, `config/stag.py`

**问题描述**:
- 如果直接覆盖 `ALLOWED_HOSTS`，会丢失 blueapps 默认配置
- 导致跨模块调用（interface/engine）被 400 拒绝

**修复方案**:
在 `config/default.py` 中添加配置函数:
```python
def setup_django42_allowed_hosts():
    """
    配置 Django 4.2 的 ALLOWED_HOSTS（可选）
    
    注意：与现有 ALLOWED_HOSTS 合并而非覆盖，以保持跨模块调用兼容性
    
    Returns:
        list or None: 额外的 ALLOWED_HOSTS 列表，None 表示无额外配置
    """
    _allowed_hosts_str = os.getenv("BKAPP_ALLOWED_HOSTS", "")
    if _allowed_hosts_str:
        return [host.strip() for host in _allowed_hosts_str.split(",") if host.strip()]
    return None
```

在 `config/prod.py` 和 `config/stag.py` 中调用:
```python
_additional_hosts = default.setup_django42_allowed_hosts()
if _additional_hosts:
    # 合并而非覆盖，保持跨模块调用兼容性
    ALLOWED_HOSTS = sorted(set(ALLOWED_HOSTS) | set(_additional_hosts))
```

**关键点**:
- 与现有配置合并而非覆盖
- 保留 blueapps 默认的模块间调用主机配置
- 仅在设置 `BKAPP_ALLOWED_HOSTS` 环境变量时才生效

---

### 3. 代码架构优化

#### 重构前的问题
- `config/prod.py` 和 `config/stag.py` 有 30+ 行完全重复的代码
- 违反 DRY 原则
- 维护困难，修改需要同步两个文件

#### 重构后的架构
```
settings.py (入口)
    ↓
根据环境变量选择: config/dev.py | config/stag.py | config/prod.py
    ↓
每个环境配置文件导入:
    - from blueapps.patch.settings_xxx import *
    - from config import default
    - 调用 default.setup_django42_csrf_origins()
    - 调用 default.setup_django42_allowed_hosts()
```

**优点**:
- 共享逻辑集中在 `config/default.py`
- 符合项目既有架构模式
- 易于维护和测试

---

## 环境变量说明

### BKAPP_CSRF_TRUSTED_ORIGINS
- **类型**: 字符串（逗号分隔）
- **示例**: `https://apps.paas3-dev.bktencent.com,http://apps.paas3-dev.bktencent.com`
- **用途**: 显式指定 CSRF 可信来源
- **优先级**: 最高

### BKPAAS_URL
- **类型**: 字符串（URL）
- **示例**: `https://paas.example.com`
- **用途**: PaaS 平台地址，自动提取为 CSRF 可信来源
- **优先级**: 次于 `BKAPP_CSRF_TRUSTED_ORIGINS`

### BKAPP_ALLOWED_HOSTS
- **类型**: 字符串（逗号分隔）
- **示例**: `bkflow.example.com,.bktencent.com,127.0.0.1`
- **用途**: 额外的允许主机名（与现有配置合并）
- **优先级**: 可选配置

---

## 待处理事项

### 1. 推送代码到远程
```bash
# 等待网络恢复后执行
git push --force-with-lease origin fix/django42-compatibility-clean
```

**注意**: 因为使用了 `git commit --amend`，需要强制推送

### 2. 创建 Pull Request
- **目标分支**: `upstream/master` 或 `TencentBlueKing/BKFlow:master`
- **标题**: `fix: Django 4.2 兼容性修复 #967`
- **描述**: 参考下方 PR 描述模板

---

## Pull Request 描述模板

```markdown
## 问题描述
Django 4.2 升级后存在以下兼容性问题：
1. 404 错误处理器初始化失败，导致前端单页应用路由返回 500
2. 缺少 CSRF_TRUSTED_ORIGINS 配置，导致跨源 POST 请求被 403 拒绝
3. ALLOWED_HOSTS 配置不当，可能影响跨模块调用

## 解决方案

### 1. 修复 404 错误处理器 (P1)
- 为 `LoginRequiredMiddleware` 添加必需的 `get_response` 参数
- 修复文件: `bkflow/utils/django_error_hanlder.py`

### 2. 添加 CSRF_TRUSTED_ORIGINS 配置 (P1)
- 在 `config/default.py` 添加 `setup_django42_csrf_origins()` 函数
- 支持从 `BKAPP_CSRF_TRUSTED_ORIGINS` 或 `BKPAAS_URL` 环境变量读取
- 自动提取 `scheme://netloc`，去除路径和尾斜杠

### 3. 优化 ALLOWED_HOSTS 配置 (P2)
- 在 `config/default.py` 添加 `setup_django42_allowed_hosts()` 函数
- 与现有配置合并而非覆盖，保持跨模块调用兼容性
- 支持从 `BKAPP_ALLOWED_HOSTS` 环境变量读取额外主机

### 4. 代码架构优化
- 将重复代码从 `config/prod.py` 和 `config/stag.py` 提取到 `config/default.py`
- 消除 30+ 行重复代码，符合 DRY 原则

## 环境变量

### 新增可选环境变量
- `BKAPP_CSRF_TRUSTED_ORIGINS`: CSRF 可信来源（逗号分隔）
- `BKAPP_ALLOWED_HOSTS`: 额外的允许主机名（逗号分隔）

### 现有环境变量
- `BKPAAS_URL`: PaaS 平台地址（自动用于 CSRF_TRUSTED_ORIGINS）

## 测试建议
1. 验证前端单页应用路由访问正常（不再返回 500）
2. 验证跨源 POST 请求不被 CSRF 拦截（不再返回 403）
3. 验证跨模块调用正常（interface/engine 互调）
4. 验证开源部署（RUN_VER=open）和 PaaS 部署均正常

## 影响范围
- ✅ 不改变现有业务逻辑
- ✅ 向后兼容，不设置新环境变量时使用默认行为
- ✅ 修复 Django 4.2 升级后的必要兼容性问题

## 关联 Issue
Closes #967
```

---

## 技术细节

### Django 4.2 主要变更
1. **中间件初始化**: 必须接收 `get_response` 参数
2. **CSRF_TRUSTED_ORIGINS**: 新增必需配置，格式必须为 `scheme://netloc`
3. **ALLOWED_HOSTS**: 验证更严格

### 代码审查中发现并修复的问题
1. ~~stag.py 的 `str.replace` 参数类型错误 (`"1"` → `1`)~~  ✅ 已修复
2. ~~ALLOWED_HOSTS 回退到 `["*"]` 关闭安全校验~~  ✅ 已修复
3. ~~CSRF_TRUSTED_ORIGINS 直接使用原始 URL（含路径）~~  ✅ 已修复
4. ~~ALLOWED_HOSTS 覆盖导致跨模块调用失败~~  ✅ 已修复

---

## 文件修改清单

### 修改的文件
1. `bkflow/utils/django_error_hanlder.py` - 404 错误处理器修复
2. `config/default.py` - 新增 Django 4.2 兼容性配置函数
3. `config/prod.py` - 应用 Django 4.2 配置
4. `config/stag.py` - 应用 Django 4.2 配置

### 未修改的文件
- `config/dev.py` - 开发环境通常不需要严格的 CSRF/ALLOWED_HOSTS 配置

---

## 下一步行动

### 立即需要做的
1. ✅ 代码已提交到本地分支 `fix/django42-compatibility-clean`
2. ⏳ 等待网络恢复，推送到远程仓库
3. ⏳ 在 GitHub 上创建 Pull Request

### 后续验证
1. 代码审查通过后合并到主分支
2. 在测试环境部署验证
3. 验证前端路由、CSRF、跨模块调用均正常
4. 发布到生产环境

---

## 注意事项

### 部署注意事项
1. 如果 PaaS 部署时设置了 `BKPAAS_URL`，会自动配置 CSRF_TRUSTED_ORIGINS
2. 如果需要额外的主机或 CSRF 源，可通过环境变量配置
3. 不设置任何新环境变量时，使用默认行为（向后兼容）

### 兼容性
- ✅ 与 Django 3.2 向后兼容
- ✅ 支持 Django 4.2
- ✅ 不破坏现有部署配置

---

## 参考资料

### Django 4.2 官方文档
- [Django 4.2 Release Notes](https://docs.djangoproject.com/en/4.2/releases/4.2/)
- [CSRF_TRUSTED_ORIGINS](https://docs.djangoproject.com/en/4.2/ref/settings/#csrf-trusted-origins)
- [ALLOWED_HOSTS](https://docs.djangoproject.com/en/4.2/ref/settings/#allowed-hosts)

### 相关 Issue
- #967 - Django 4.2 兼容性问题

---

## 会话结束状态

- **分支状态**: 本地已提交，待推送到远程
- **代码状态**: 已完成所有修复，通过 AI 代码审查
- **测试状态**: 未运行测试（需要在部署环境验证）
- **文档状态**: 本文档已创建

---

**文档创建时间**: 2026-10-23
**最后更新时间**: 2026-10-23
