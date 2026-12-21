# 蓝鲸平台用户体系概念详解

## 核心概念

### 1. `username` / `bk_username` （租户内用户ID）
- **定义**：用户在某个租户内的唯一标识符
- **作用范围**：单个租户内
- **格式**：通常是用户的登录名或UUID
- **示例**：
  - 单租户：`"admin"`, `"zhangsan"`, `"lisi"`
  - 多租户：`"user-abc123-tenant1"`, `"user-def456-tenant2"`

### 2. `login_name` （全局登录名）
- **定义**：用户在整个蓝鲸平台的全局唯一登录名
- **作用范围**：跨租户唯一
- **格式**：通常带有随机后缀
- **示例**：
  - `"admin"` → 单租户环境
  - `"bk_admin_xyz789"` → 多租户环境，随机化后的管理员

### 3. `display_name` （显示名称）
- **定义**：用户的友好显示名称（中文名、昵称等）
- **作用范围**：用于UI展示
- **示例**：`"张三"`, `"系统管理员"`, `"John Doe"`

---

## 单租户 vs 多租户对比

### 单租户环境（传统模式）

```
用户表：
┌─────────────┬──────────────┬──────────────┐
│ username    │ login_name   │ display_name │
├─────────────┼──────────────┼──────────────┤
│ admin       │ admin        │ 管理员       │
│ zhangsan    │ zhangsan     │ 张三         │
│ lisi        │ lisi         │ 李四         │
└─────────────┴──────────────┴──────────────┘

特点：
- username == login_name （相同）
- 一个用户只属于一个环境
```

### 多租户环境（新模式）

```
租户A (tenant_id: "tenant-a")
┌─────────────────────┬──────────────────┬──────────────┐
│ bk_username         │ login_name       │ display_name │
├─────────────────────┼──────────────────┼──────────────┤
│ user-001-tenant-a   │ bk_admin_xyz789  │ 管理员       │
│ user-002-tenant-a   │ zhangsan_abc123  │ 张三         │
└─────────────────────┴──────────────────┴──────────────┘

租户B (tenant_id: "tenant-b")
┌─────────────────────┬──────────────────┬──────────────┐
│ bk_username         │ login_name       │ display_name │
├─────────────────────┼──────────────────┼──────────────┤
│ user-003-tenant-b   │ bk_admin_xyz789  │ 管理员       │ ← 同一个login_name
│ user-004-tenant-b   │ zhangsan_abc123  │ 张三         │ ← 同一个login_name
└─────────────────────┴──────────────────┴──────────────┘

特点：
- 同一个 login_name 在不同租户下有不同的 bk_username
- bk_username 在租户内唯一
- login_name 全局唯一
```

---

## 为什么需要两套ID？

### 场景：同一个人在多个租户中

张三在公司A和公司B都有账号：
```
张三的全局登录名：zhangsan_abc123 (login_name)

在公司A租户：
  - bk_username: user-002-tenant-a
  - 可以访问公司A的资源

在公司B租户：
  - bk_username: user-004-tenant-b
  - 可以访问公司B的资源
```

**好处：**
- ✅ 一次登录（用 login_name）
- ✅ 自动切换租户上下文（获取对应的 bk_username）
- ✅ 数据隔离（不同租户的 bk_username 不同）

---

## "admin" 的演变

### 阶段1：单租户时代
```python
# 硬编码
username = "admin"
client = get_client_by_username("admin")
```

### 阶段2：支持配置（但不支持多租户）
```python
# 从环境变量读取
BK_ADMIN_USERNAME = os.getenv("BK_ADMIN_USERNAME", "admin")
username = BK_ADMIN_USERNAME  # 可能是 "bk_admin_xyz789"
client = get_client_by_username(username)
```

### 阶段3：支持多租户（当前）
```python
# 根据租户模式设置默认值
ENABLE_MULTI_TENANT_MODE = ...
BK_ADMIN_USERNAME = os.getenv(
    "BK_ADMIN_USERNAME",
    "bk_admin" if ENABLE_MULTI_TENANT_MODE else "admin"
)

# 使用时
username = get_admin_username()  # 返回 login_name
client = get_client_by_username(username)
# API调用时带上租户ID
client.api.xxx(..., headers={"X-Bk-Tenant-Id": tenant_id})
# ↑ API网关自动将 login_name 转换为该租户的 bk_username
```

---

## 反查（lookup）是什么？

### 什么是反查？

从 `login_name` 查询某个租户下对应的 `bk_username`：

```python
# 输入
login_name = "bk_admin_xyz789"
tenant_id = "tenant-a"

# 调用API
result = client.api.batch_lookup_virtual_user(
    {"lookups": login_name, "lookup_field": "login_name"},
    headers={"X-Bk-Tenant-Id": tenant_id}
)

# 输出
bk_username = result["data"][0]["bk_username"]  # "user-001-tenant-a"
```

### 为什么SOPS需要反查？

SOPS有业务同步逻辑，需要直接调用CMDB：
```python
# SOPS 场景：同步业务信息
def sync_business_from_cmdb(tenant_id):
    # CMDB API需要的是 bk_username，不是 login_name
    bk_username = get_bk_username_by_tenant(tenant_id)  # 需要反查
    
    # 直接调用CMDB（可能不走API网关）
    cmdb_client.get_business(bk_username=bk_username)
```

### 为什么BKFlow不需要反查？

BKFlow所有API都走网关：
```python
# BKFlow 场景：调用API
def call_itsm_api(tenant_id):
    # 使用 login_name 即可
    username = get_admin_username()  # "bk_admin_xyz789" (login_name)
    
    # 走API网关（网关自动转换）
    client = get_client_by_username(username)
    client.api.xxx(
        ...,
        headers={"X-Bk-Tenant-Id": tenant_id}  # 网关会处理转换
    )
```

---

## 实际例子

### 例子1：ITSM工作流迁移

```python
# bkflow/contrib/itsm_workflow/management/commands/migrate_itsm_workflow.py

# 1. 获取管理员的 login_name
username = get_admin_username()  # 返回 "bk_admin_xyz789"

# 2. 创建API客户端
client = get_client_by_username(username, ...)  # 使用 login_name

# 3. 调用ITSM API
client.api.system_create(
    {...},
    headers={"X-Bk-Tenant-Id": tenant_id}  # 指定租户
)

# 背后发生的事情：
# - API网关收到请求
# - 看到 username="bk_admin_xyz789" (login_name)
# - 看到 header X-Bk-Tenant-Id="tenant-a"
# - 自动查询：这个 login_name 在 tenant-a 下的 bk_username 是什么？
# - 得到 bk_username="user-001-tenant-a"
# - 用 bk_username 调用后端ITSM服务
```

### 例子2：消息通知

```python
# bkflow/task/utils.py

# 发送消息时需要显示用户名
executor = task_instance.executor  # "bk_admin_xyz789" (login_name)

if settings.ENABLE_MULTI_TENANT_MODE:
    # 查询显示名称
    client = get_client_by_username(executor, ...)
    display_info = client.api.display_info(
        {"bk_usernames": executor},  # 传入 login_name
        headers={"X-Bk-Tenant-Id": tenant_id}
    )
    display_name = display_info["data"][0]["display_name"]  # "系统管理员"

# 在通知中显示友好名称
send_message(..., content=f"操作员：{display_name}")
```

---

## 总结

| 术语 | 作用范围 | 用途 | 示例 |
|------|---------|------|------|
| `login_name` | 全局唯一 | 用户登录、API认证 | `"bk_admin_xyz789"` |
| `bk_username` / `username` | 租户内唯一 | 租户内的用户标识 | `"user-001-tenant-a"` |
| `display_name` | 租户内 | UI显示 | `"系统管理员"` |
| `admin` | 特殊值 | 单租户默认管理员 | `"admin"` |
| `bk_admin` | 特殊值 | 多租户默认管理员 | `"bk_admin"` |

**关键理解：**
- 单租户：`login_name == bk_username`（没有区别）
- 多租户：`login_name ≠ bk_username`（需要区分）
- BKFlow：使用 `login_name` + API网关自动转换（不需要手动反查）
- SOPS：某些场景需要直接的 `bk_username`（需要手动反查）

---

**我们的修复只是让 BK_ADMIN_USERNAME 的默认值根据租户模式不同而不同，确保符合蓝鲸平台规范！** ✅
