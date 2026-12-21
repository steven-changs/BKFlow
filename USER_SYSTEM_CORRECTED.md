# 蓝鲸用户体系 - 正确理解

## 核心概念纠正

### 1. 用户的三个属性

一个用户有三个不同的"名字"：

```
用户对象（User）
├── login_name（登录名）        - 全局唯一，用于登录
├── bk_username（租户内ID）     - 租户内唯一，业务标识
└── display_name（显示名）      - 用于UI展示
```

### 2. `admin` 和 `bk_admin` 是什么？

**它们是具体的用户名（login_name的值）！**

```python
# admin 是一个具体的 login_name
login_name = "admin"
bk_username = "admin"  # 单租户环境下，二者相同
display_name = "管理员"

# bk_admin 也是一个具体的 login_name
login_name = "bk_admin"
bk_username = "bk_admin_001"  # 多租户环境下可能不同
display_name = "系统管理员"

# bk_admin_xyz789 是随机化后的 login_name
login_name = "bk_admin_xyz789"  # ← 随机化后的值
bk_username = "user-001-tenant-a"  # 租户A中的ID
display_name = "系统管理员"
```

**关键理解：**
- `admin` ≠ 字段名，而是一个具体的用户名值
- `bk_admin` ≠ 字段名，而是另一个具体的用户名值
- `login_name` 才是字段名

---

## 完整的数据结构

### 单租户环境（简单）

```
用户表：
┌────────────┬─────────────┬─────────────┬──────────────┐
│ user_id    │ login_name  │ bk_username │ display_name │
├────────────┼─────────────┼─────────────┼──────────────┤
│ 1          │ admin       │ admin       │ 管理员       │
│ 2          │ zhangsan    │ zhangsan    │ 张三         │
│ 3          │ lisi        │ lisi        │ 李四         │
└────────────┴─────────────┴─────────────┴──────────────┘

特点：
- user_id: 数据库主键（内部使用）
- login_name == bk_username（相同）
- 一个用户一条记录
```

### 多租户环境（复杂）

```
全局用户表（蓝鲸用户管理）：
┌────────────┬──────────────────┬──────────────┐
│ user_id    │ login_name       │ display_name │
├────────────┼──────────────────┼──────────────┤
│ 1001       │ bk_admin_xyz789  │ 系统管理员   │
│ 1002       │ zhangsan_abc123  │ 张三         │
└────────────┴──────────────────┴──────────────┘

租户A的用户表（tenant_id: "tenant-a"）：
┌────────────┬──────────────────┬──────────────────┬──────────────┐
│ tenant_id  │ login_name       │ bk_username      │ display_name │
├────────────┼──────────────────┼──────────────────┼──────────────┤
│ tenant-a   │ bk_admin_xyz789  │ user-001-tenant-a│ 系统管理员   │
│ tenant-a   │ zhangsan_abc123  │ user-002-tenant-a│ 张三         │
└────────────┴──────────────────┴──────────────────┴──────────────┘

租户B的用户表（tenant_id: "tenant-b"）：
┌────────────┬──────────────────┬──────────────────┬──────────────┐
│ tenant_id  │ login_name       │ bk_username      │ display_name │
├────────────┼──────────────────┼──────────────────┼──────────────┤
│ tenant-b   │ bk_admin_xyz789  │ user-003-tenant-b│ 系统管理员   │
│ tenant-b   │ zhangsan_abc123  │ user-004-tenant-b│ 张三         │
└────────────┴──────────────────┴──────────────────┴──────────────┘

关键理解：
- login_name: 全局唯一（跨租户）
- bk_username: 租户内唯一（tenant_id + bk_username 组合唯一）
- 同一个 login_name 在不同租户下有不同的 bk_username
- tenant_id + bk_username = 唯一标识一个用户在某个租户中的身份
```

---

## 回答你的问题

### Q1: login_name 跟 admin、bk_admin 是一个东西吗？

**答：不完全是！**

- `login_name` 是**字段名**（属性名）
- `admin`、`bk_admin` 是**字段值**（具体的用户名）

```python
# 类比理解
login_name = "admin"       # login_name是字段，"admin"是值
login_name = "bk_admin"    # login_name是字段，"bk_admin"是值
login_name = "zhangsan"    # login_name是字段，"zhangsan"是值

# 我们的修复做的事
BK_ADMIN_USERNAME = "admin"  # 单租户默认值
BK_ADMIN_USERNAME = "bk_admin"  # 多租户默认值
```

### Q2: username 是租户的吗？

**答：是的！**

```python
# 多租户环境下
username = bk_username  # 租户内的用户ID

# 完整标识一个用户在租户中的身份
user_in_tenant = (tenant_id, bk_username)
# 例如：("tenant-a", "user-001-tenant-a")
```

### Q3: tenant_id 和 user_id 是对应同一条数据吗？

**答：不是！它们是不同层面的标识！**

```python
# tenant_id: 租户标识
tenant_id = "tenant-a"  # 这是哪个租户

# user_id: 用户标识（数据库主键，内部使用）
user_id = 1001  # 数据库记录的ID

# bk_username: 用户在租户内的业务标识
bk_username = "user-001-tenant-a"

# 完整的用户身份
full_identity = {
    "tenant_id": "tenant-a",           # 哪个租户
    "bk_username": "user-001-tenant-a", # 租户内的用户ID
    "login_name": "bk_admin_xyz789",    # 全局登录名
    "display_name": "系统管理员"        # 显示名
}
```

---

## 实际数据流

### 场景：用户登录并调用API

```python
# 1. 用户登录
用户输入：login_name = "bk_admin_xyz789"
         password = "******"

# 2. 登录成功，获取用户信息
user = {
    "login_name": "bk_admin_xyz789",
    "display_name": "系统管理员"
}

# 3. 选择租户（假设登录后选择租户A）
tenant_id = "tenant-a"

# 4. 获取该用户在租户A中的标识
# 这时需要反查（或API网关自动处理）
bk_username = lookup(login_name="bk_admin_xyz789", tenant_id="tenant-a")
# 结果：bk_username = "user-001-tenant-a"

# 5. 在租户A中操作
# 所有操作都带上：
context = {
    "tenant_id": "tenant-a",
    "bk_username": "user-001-tenant-a",  # 用于权限判断、数据关联
    "login_name": "bk_admin_xyz789"      # 用于API认证
}
```

---

## 我们的修复在做什么？

### 修复前的问题

```python
# env.py (错误的实现)
BK_ADMIN_USERNAME = os.getenv("BK_ADMIN_USERNAME", "admin")

# 问题：
# 单租户环境：默认 "admin" ✅ 正确
# 多租户环境：默认 "admin" ❌ 错误（应该是 "bk_admin"）
```

### 修复后

```python
# env.py (正确的实现)
ENABLE_MULTI_TENANT_MODE = ...

BK_ADMIN_USERNAME = os.getenv(
    "BK_ADMIN_USERNAME",
    "bk_admin" if ENABLE_MULTI_TENANT_MODE else "admin"
)

# 结果：
# 单租户环境：默认 "admin" ✅
# 多租户环境：默认 "bk_admin" ✅
# 配置随机化：使用配置值 "bk_admin_xyz789" ✅
```

### 实际使用

```python
# 调用API时
username = get_admin_username()  # 返回 "bk_admin" 或 "admin" 或配置值

# username 是什么？
# - 它是 login_name 的值
# - 可以是 "admin"（单租户默认）
# - 可以是 "bk_admin"（多租户默认）
# - 可以是 "bk_admin_xyz789"（随机化配置）

# 调用API
client = get_client_by_username(username)  # 用 login_name 创建客户端
client.api.xxx(..., headers={"X-Bk-Tenant-Id": tenant_id})
# API网关会自动：login_name + tenant_id → bk_username
```

---

## 总结对比表

| 概念 | 类型 | 作用范围 | 示例 | 说明 |
|------|------|---------|------|------|
| `user_id` | 数据库主键 | 内部使用 | `1001` | 数据库记录ID |
| `tenant_id` | 租户标识 | 多租户环境 | `"tenant-a"` | 标识哪个租户 |
| `login_name` | **字段名** | 全局唯一 | - | 用户登录的字段 |
| `"admin"` | **字段值** | login_name的值 | `"admin"` | 单租户默认管理员 |
| `"bk_admin"` | **字段值** | login_name的值 | `"bk_admin"` | 多租户默认管理员 |
| `"bk_admin_xyz789"` | **字段值** | login_name的值 | `"bk_admin_xyz789"` | 随机化后的管理员 |
| `bk_username` | **字段名** | 租户内唯一 | - | 租户内用户ID字段 |
| `"user-001-tenant-a"` | **字段值** | bk_username的值 | `"user-001-tenant-a"` | 租户A中的用户ID |
| `display_name` | 显示名字段 | UI展示 | `"系统管理员"` | 友好显示名 |

**核心理解：**
- `login_name`、`bk_username` 是**字段名**
- `admin`、`bk_admin`、`bk_admin_xyz789` 是**字段值**
- `tenant_id + bk_username` 唯一标识一个用户在某个租户中的身份
- 我们的修复只是让 `BK_ADMIN_USERNAME` 这个配置变量的默认值更合理

---

**现在清楚了吗？可以提交代码了！** ✅
