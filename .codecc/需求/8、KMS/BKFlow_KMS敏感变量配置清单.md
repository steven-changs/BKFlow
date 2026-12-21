# BKFlow KMS 敏感变量配置清单

> **文档状态**: 待验证  
> **创建时间**: 2026-10-21  
> **目的**: 记录 BKFlow 项目部署时需要配置的 KMS 敏感变量

---

## 📌 重要说明

本文档基于代码分析和用户质疑验证后的结论，**尚未在实际环境中验证**。

部署前请务必：
1. ✅ 验证所有变量名是否正确
2. ✅ 确认 app_desc.yaml 的处理方案
3. ✅ 在测试环境先行验证
4. ✅ 准备回滚方案

---

## 一、用户质疑验证结果

### 质疑 1：SECRET_KEY 是否需要单独配置？

**结论**: ❌ **不需要**

**验证依据**: `config/__init__.py:47`
```python
SECRET_KEY = os.getenv("BKPAAS_APP_SECRET", "")
BK_APP_SECRET = SECRET_KEY
APP_TOKEN = SECRET_KEY
```

- `SECRET_KEY` 直接读取 `BKPAAS_APP_SECRET`
- `BKPAAS_APP_SECRET` 是平台内置变量，自动托管
- 无需单独配置 `SECRET_KEY` 环境变量

### 质疑 2：是否有多个模块间调用 Token？

**结论**: ✅ **正确，共有 4 个关键凭证**

**验证依据**: `app_desc.yaml` 和 `env.py` 分析

| Token 变量名 | 用途 | 代码位置 |
|-------------|------|---------|
| `APP_INTERNAL_TOKEN` | 本模块被调用的验证 token | env.py:86 |
| `DEFAULT_ENGINE_APP_INTERNAL_TOKEN` | Engine 模块的调用 token | app_desc.yaml:47-49 |
| `INTERFACE_APP_INTERNAL_TOKEN` | Engine 调用 Interface 的 token | env.py:88 |
| `BKFLOW_DEFAULT_CALLBACK_KEY` | 回调加密密钥 | env.py:134 |

---

## 二、敏感变量分类清单

### 2.1 平台自动托管（无需手动配置）

| 变量名 | 说明 | 备注 |
|--------|------|------|
| `BKPAAS_APP_SECRET` | 应用密钥，Django SECRET_KEY 的来源 | 平台内置，自动加密 |
| `MYSQL_PASSWORD` | MySQL 数据库密码 | 增强服务提供，自动加密 |
| `REDIS_PASSWORD` | Redis 密码 | 增强服务提供，自动加密 |
| `REDIS_SENTINEL_PASSWORD` | Redis 哨兵密码 | 增强服务提供，自动加密 |

**操作**: ✅ 无需任何操作

---

### 2.2 必需手动配置并标记"敏感"⭐

#### A. 模块间调用 Token（3个）

```bash
# Interface 模块的 token（default 模块使用）
APP_INTERNAL_TOKEN=<待生成或使用现有值>

# Engine 模块的 token（default-engine 模块使用）
DEFAULT_ENGINE_APP_INTERNAL_TOKEN=<待生成或使用现有值>

# Engine 调用 Interface 使用的 token
# 注意：此值应该等于 Interface 模块的 APP_INTERNAL_TOKEN
INTERFACE_APP_INTERNAL_TOKEN=<与 APP_INTERNAL_TOKEN 相同>
```

**当前 app_desc.yaml 中的值**:
```yaml
# app_desc.yaml 第43-49行
APP_INTERNAL_TOKEN: df1da1fc5b134858b0743838d7db256b
DEFAULT_ENGINE_APP_INTERNAL_TOKEN: a35230d7a282485dba66a867e07d8125
INTERFACE_APP_INTERNAL_TOKEN: df1da1fc5b134858b0743838d7db256b
```

#### B. 回调加密密钥

```bash
BKFLOW_DEFAULT_CALLBACK_KEY=<待生成或使用现有值>
```

**当前 app_desc.yaml 中的值**:
```yaml
# app_desc.yaml 第58-61行
BKFLOW_DEFAULT_CALLBACK_KEY: jbSH1_3PFsM8WRZZpUXJPhlJuvuA44A7Ov0nPhFk5ZY=
```

#### C. 加密字段配置

```bash
PRIVATE_SECRET=<待生成>
```

**说明**: 
- 用途：`config/default.py:470` - 加密字段配置
- 如果不配置，会回退到 `SECRET_KEY`（即 `BKPAAS_APP_SECRET`）
- 建议单独配置以增强安全性

---

### 2.3 高级场景的可选敏感变量（一般不需要）

**说明**: 以下变量用于特殊部署场景，**默认情况下使用增强服务，无需配置这些变量**。

#### A. 资源隔离场景的独立数据库

```bash
# 用于资源隔离级别部署时，为不同模块分配独立数据库
BKFLOW_DATABASE_PASSWORD=<数据库密码>
BKFLOW_DATABASE_HOST=<数据库主机>
BKFLOW_DATABASE_PORT=<数据库端口>
BKFLOW_DATABASE_NAME=<数据库名>
BKFLOW_DATABASE_USER=<数据库用户>
```

**使用场景**: 
- 仅在配置了 `BKFLOW_RESOURCE_ISOLATION_LEVEL` 环境变量时需要
- 用于为不同的空间/租户分配独立数据库
- **常规部署使用增强服务提供的数据库，不需要配置**

#### B. 独立统计数据库

```bash
# 用于将统计数据存储到单独的数据库（性能优化）
STATISTICS_DB_PASSWORD=<统计数据库密码>
STATISTICS_DB_HOST=<数据库主机>
STATISTICS_DB_PORT=<数据库端口>
STATISTICS_DB_NAME=<数据库名>
STATISTICS_DB_USER=<数据库用户>
```

**使用场景**:
- 参考：`bkflow/statistics/apps.py:46`
- 仅当配置了 `STATISTICS_DB_HOST` 和 `STATISTICS_DB_NAME` 时才会启用
- 用于将统计分析数据与业务数据分离存储
- **常规部署统计数据与业务数据在同一库，不需要配置**

#### C. PaaS V3 API 网关 Token

```bash
# 用于调用 PaaS V3 平台 API 网关
PAASV3_APIGW_API_TOKEN=<token>
```

**使用场景**:
- 仅在需要调用 PaaS V3 特定 API 时需要
- 由平台管理员提供
- **常规部署不需要配置**

**操作**: ✅ **默认情况下不需要配置以上任何变量**

---

## 三、app_desc.yaml 的问题与处理方案

### 3.1 当前问题

**KMS 规范明确指出**:
> ❌ 不要将敏感变量写在 `app_desc.yaml` 的 `env_variables` 中  
> ✅ 在平台页面配置并勾选"敏感"

**当前状况**: app_desc.yaml 中包含了 4 个敏感 Token 的明文值：

```yaml
# app_desc.yaml 第43-61行
env_variables:
  - key: APP_INTERNAL_TOKEN
    value: df1da1fc5b134858b0743838d7db256b  # ❌ 明文
  - key: DEFAULT_ENGINE_APP_INTERNAL_TOKEN
    value: a35230d7a282485dba66a867e07d8125  # ❌ 明文
  - key: INTERFACE_APP_INTERNAL_TOKEN
    value: df1da1fc5b134858b0743838d7db256b  # ❌ 明文
  - key: BKFLOW_DEFAULT_CALLBACK_KEY
    value: jbSH1_3PFsM8WRZZpUXJPhlJuvuA44A7Ov0nPhFk5ZY=  # ❌ 明文
```

### 3.2 处理方案（二选一）

#### 方案 A：从 app_desc.yaml 移除（推荐）✅

**优点**:
- 符合 KMS 最佳实践
- 敏感信息完全不出现在代码仓库

**操作**:
1. 从 `app_desc.yaml` 删除上述 4 个变量配置
2. 在平台环境变量页面配置这些变量并勾选"敏感"
3. 提交代码变更

**风险**:
- 未开启 KMS 的环境会缺少这些变量
- 需要确保所有环境都已开启 KMS

#### 方案 B：保持 app_desc.yaml，在平台覆盖

**优点**:
- 兼容未开启 KMS 的环境
- app_desc.yaml 中的值作为默认值

**操作**:
1. 保持 `app_desc.yaml` 不变
2. 在平台环境变量页面**重新配置相同变量名**并勾选"敏感"
3. 平台配置会覆盖 app_desc.yaml 中的值

**风险**:
- 敏感信息仍在代码仓库中
- 不符合 KMS 安全最佳实践

### 3.3 推荐方案

**推荐使用方案 A**，原因：
1. BKFlow 是 S-Mart 应用，部署在蓝鲸平台
2. 平台已经支持 KMS，不需要兼容非 KMS 环境
3. 符合安全最佳实践

---

## 四、密钥生成方法

### 4.1 生成随机 Token

```python
# 生成 32 字符的十六进制 token（适用于 APP_INTERNAL_TOKEN）
import secrets
print(secrets.token_hex(16))

# 生成 URL 安全的 Base64 token（适用于 PRIVATE_SECRET）
import secrets
print(secrets.token_urlsafe(50))
```

### 4.2 生成 Fernet 密钥（适用于 CALLBACK_KEY）

```python
from cryptography.fernet import Fernet
print(Fernet.generate_key().decode())
```

### 4.3 是否需要重新生成？

**建议**:
- ✅ `PRIVATE_SECRET`: 必须生成新值（当前未配置）
- ⚠️ 其他 Token: 如果当前环境已在使用，**不要修改**
- ✅ 新部署环境: 生成全新的随机值

**注意**: 修改 Token 会导致模块间调用失败，需要同步更新所有模块的配置。

---

## 五、部署配置步骤（待验证）

### 5.1 前置检查

- [ ] 确认平台已开启 `PAAS_SAAS_KMS_ENABLED`
- [ ] 确认应用已开启特性「加密运行环境敏感变量」
- [ ] 确认 `bk-kms-sdk[gm]==1.0.0` 已在 requirements.txt 中
- [ ] 确认 `settings.py` 已添加 KMS 解密代码

### 5.2 配置步骤

#### 步骤 1: 决定 app_desc.yaml 处理方案

根据"三、3.2"选择方案 A 或方案 B。

#### 步骤 2: 在平台配置敏感变量

进入应用的"环境变量配置"页面，配置以下变量并**勾选"敏感"**：

**必需配置**:
```bash
APP_INTERNAL_TOKEN=df1da1fc5b134858b0743838d7db256b
DEFAULT_ENGINE_APP_INTERNAL_TOKEN=a35230d7a282485dba66a867e07d8125
INTERFACE_APP_INTERNAL_TOKEN=df1da1fc5b134858b0743838d7db256b
BKFLOW_DEFAULT_CALLBACK_KEY=jbSH1_3PFsM8WRZZpUXJPhlJuvuA44A7Ov0nPhFk5ZY=
PRIVATE_SECRET=<使用生成方法生成>
```

**注意事项**:
1. 如果是生产环境且 Token 已在使用，使用现有值
2. 如果是新环境，建议生成新的随机值
3. 确保 `INTERFACE_APP_INTERNAL_TOKEN` 与 `APP_INTERNAL_TOKEN` 值相同

#### 步骤 3: 完整部署

- ⚠️ 必须**完整部署**，重启进程无效
- ⚠️ 改了敏感变量后必须重新部署才生效
- ⚠️ 静默发布不会生成新信封

### 5.3 验证步骤

部署完成后，进入容器执行：

```bash
# 1. 检查 KMS 是否开启
env | grep BKPAAS_KMS_ENABLED
# 预期输出: BKPAAS_KMS_ENABLED=true

# 2. 检查敏感文件是否存在
ls -la /etc/secrets/
# 预期输出: envelope 和 private-key 两个文件

# 3. 检查变量是否解密（不应该看到明文值，但应该存在）
env | grep -E 'APP_INTERNAL_TOKEN|CALLBACK_KEY|PRIVATE_SECRET' | head -5

# 4. 测试 Django 启动（检查是否能正常读取配置）
python manage.py check --deploy

# 5. 检查日志中是否有 KMS 解密成功的记录
# 预期看到: "Successfully decrypted and loaded N environment variables"
```

---

## 六、完整敏感变量汇总表

| 变量名 | 当前状态 | 是否需加密 | 建议操作 |
|--------|---------|-----------|---------|
| `BKPAAS_APP_SECRET` | ✅ 自动托管 | ✅ 是 | 无需操作 |
| `APP_INTERNAL_TOKEN` | ⚠️ app_desc.yaml 明文 | ✅ 是 | 移除或在平台覆盖 |
| `DEFAULT_ENGINE_APP_INTERNAL_TOKEN` | ⚠️ app_desc.yaml 明文 | ✅ 是 | 移除或在平台覆盖 |
| `INTERFACE_APP_INTERNAL_TOKEN` | ⚠️ app_desc.yaml 明文 | ✅ 是 | 移除或在平台覆盖 |
| `BKFLOW_DEFAULT_CALLBACK_KEY` | ⚠️ app_desc.yaml 明文 | ✅ 是 | 移除或在平台覆盖 |
| `PRIVATE_SECRET` | ❌ 未配置 | ✅ 是 | 在平台新增 |
| `MYSQL_PASSWORD` | ✅ 增强服务 | ✅ 是 | 无需操作 |
| `REDIS_PASSWORD` | ✅ 增强服务 | ✅ 是 | 无需操作 |
| `REDIS_SENTINEL_PASSWORD` | ✅ 增强服务 | ✅ 是 | 无需操作 |
| `BKFLOW_DATABASE_PASSWORD` | ⚠️ 高级场景 | ✅ 是 | 资源隔离场景才需要 |
| `STATISTICS_DB_PASSWORD` | ⚠️ 高级场景 | ✅ 是 | 独立统计库才需要 |
| `PAASV3_APIGW_API_TOKEN` | ⚠️ 高级场景 | ✅ 是 | 调用特定 API 才需要 |

**图例**:
- ✅ 自动托管：平台自动处理，无需操作
- ⚠️ app_desc.yaml 明文：当前在 app_desc.yaml 中以明文形式存在
- ❌ 未配置：当前未配置，需要新增
- ⚠️ 高级场景：仅在特殊部署场景下需要，常规部署不需要

**重要说明**:
- **默认使用平台增强服务提供的 MySQL 和 Redis**，密码由增强服务自动管理并加密
- **不需要手动配置 `MYSQL_PASSWORD` 或 `REDIS_PASSWORD`**
- 高级场景的独立数据库配置仅用于资源隔离或性能优化，常规部署不涉及

---

## 七、风险与注意事项

### 7.1 部署风险

1. **Token 不匹配导致模块间调用失败**
   - 确保 `INTERFACE_APP_INTERNAL_TOKEN` = `APP_INTERNAL_TOKEN`
   - Engine 模块必须能用 `INTERFACE_APP_INTERNAL_TOKEN` 调用 Interface

2. **改了变量未重新部署**
   - 症状：变量还是旧值
   - 解决：必须完整部署，重启无效

3. **app_desc.yaml 删除变量后未在平台配置**
   - 症状：启动失败，找不到必需的环境变量
   - 解决：确保在平台配置了所有必需变量

### 7.2 回滚方案

如果 KMS 部署后出现问题：

1. **关闭 KMS 特性**（平台操作）
2. **恢复 app_desc.yaml 中的明文配置**（如果采用了方案 A）
3. **重新部署**
4. **排查问题后再次尝试**

### 7.3 验证建议

1. ✅ 先在**测试环境**验证
2. ✅ 准备**回滚脚本**
3. ✅ 在**业务低峰期**部署生产环境
4. ✅ 部署后立即验证**模块间调用**是否正常
5. ✅ 监控**应用日志**，查看是否有权限或认证错误

---

## 八、待验证问题清单

- [ ] `PRIVATE_SECRET` 如果不配置，是否会影响现有功能？
- [ ] app_desc.yaml 中的 Token 是否仍在生产环境使用？
- [ ] 是否有其他配置文件引用了这些 Token？
- [ ] Engine 模块调用 Interface 的认证机制是否正确理解？
- [ ] 前端访问 Interface 是否需要特殊 Token？（分析显示前端通过用户认证，不需要内部 Token）
- [ ] 是否有其他未发现的敏感配置？

---

## 九、参考文档

- 平台 KMS 规范文档（用户提供）
- BKFlow KMS 集成文档：`docs/guide/kms_integration.md`
- BKFlow 项目代码分析：
  - `config/__init__.py` - SECRET_KEY 定义
  - `config/default.py` - 配置项定义
  - `env.py` - 环境变量读取
  - `app_desc.yaml` - S-Mart 应用描述

---

**文档版本**: 1.0  
**创建日期**: 2026-10-21  
**状态**: 待验证  
**后续行动**: 需要在测试环境验证所有配置项，确认无误后再更新为正式版本
