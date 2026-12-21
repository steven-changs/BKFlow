# BKFlow KMS 部署配置说明

> **创建时间**: 2026-10-21  
> **状态**: 准备就绪，待部署验证

---

## 📋 部署准备完成清单

### 1. 文件备份 ✅

| 文件 | 备份位置 | 说明 |
|------|---------|------|
| `app_desc.yaml` | `owner/需求/8、KMS/app_desc.yaml.backup` | 原始配置文件备份 |

### 2. 代码修改 ✅

**修改文件**: `app_desc.yaml`

**修改内容**: 移除 5 个敏感变量，改为注释（附带说明）

移除的变量：
- ❌ `APP_INTERNAL_TOKEN`
- ❌ `DEFAULT_ENGINE_APP_INTERNAL_TOKEN`
- ❌ `INTERFACE_APP_INTERNAL_TOKEN`
- ❌ `BKFLOW_DEFAULT_CALLBACK_KEY`
- ❌ YAML 锚点引用

**注释说明**:
```yaml
# KMS 敏感变量已移至平台环境变量配置页面（勾选"敏感"）
```

---

## 🔐 平台环境变量配置

### 在蓝鲸开发者中心配置以下 5 个变量并勾选"敏感"：

```bash
# 1. Interface 模块的 token
APP_INTERNAL_TOKEN=df1da1fc5b134858b0743838d7db256b

# 2. Engine 模块的 token
DEFAULT_ENGINE_APP_INTERNAL_TOKEN=a35230d7a282485dba66a867e07d8125

# 3. Engine 调用 Interface 的 token（与 APP_INTERNAL_TOKEN 相同）
INTERFACE_APP_INTERNAL_TOKEN=df1da1fc5b134858b0743838d7db256b

# 4. 回调加密密钥
BKFLOW_DEFAULT_CALLBACK_KEY=jbSH1_3PFsM8WRZZpUXJPhlJuvuA44A7Ov0nPhFk5ZY=

# 5. 加密字段配置（新生成）
PRIVATE_SECRET=lS19zrxh6ozdVwU9C8V9KDcDrGmrwcnUDlqoZ53BHfrxL3et5ooGDE-Dx17c9BlM5gI
```

### ⚠️ 配置注意事项

1. **每个变量都必须勾选"敏感"** ← 关键步骤
2. **前 4 个使用原有值**（来自 app_desc.yaml.backup）
3. **PRIVATE_SECRET 使用新生成的值**
4. **配置后必须完整部署才生效**（重启无效）

---

## 📝 部署步骤

### 步骤 1: 提交代码变更

```bash
git status
git add app_desc.yaml
git commit -m "refactor: 移除 app_desc.yaml 中的敏感变量，改用 KMS 平台配置

- 移除 APP_INTERNAL_TOKEN 等 5 个敏感变量
- 改为注释并说明已迁移至 KMS
- 符合 KMS 安全最佳实践

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

### 步骤 2: 在平台配置敏感变量

1. 登录蓝鲸开发者中心
2. 进入 BKFlow 应用
3. 环境变量配置页面
4. 逐个添加上面 5 个变量
5. ⭐ **每个都勾选"敏感"**
6. 保存配置

### 步骤 3: 完整部署应用

**重要**: 
- ✅ 必须完整部署
- ❌ 重启进程无效
- ❌ 静默发布无效

### 步骤 4: 验证部署

进入容器执行验证命令：

```bash
# 1. 检查 KMS 是否开启
env | grep BKPAAS_KMS_ENABLED
# 预期: BKPAAS_KMS_ENABLED=true

# 2. 检查敏感文件
ls -la /etc/secrets/
# 预期: envelope 和 private-key 两个文件

# 3. 检查变量数量
env | grep -E 'APP_INTERNAL_TOKEN|CALLBACK_KEY|PRIVATE_SECRET' | wc -l
# 预期: 5

# 4. 查看解密日志
# 应该看到: "Successfully decrypted and loaded 5 environment variables"

# 5. 测试模块调用
# Interface 模块能正常访问
# Engine 能正常调用 Interface
```

---

## 🎯 验证检查点

### 功能验证

- [ ] Interface 服务正常启动
- [ ] Engine 服务正常启动
- [ ] Celery Worker 正常启动
- [ ] Engine 能正常调用 Interface API
- [ ] 流程任务能正常执行
- [ ] 插件回调功能正常

### KMS 验证

- [ ] `BKPAAS_KMS_ENABLED=true`
- [ ] `/etc/secrets/envelope` 文件存在
- [ ] `/etc/secrets/private-key` 文件存在
- [ ] 所有 5 个敏感变量已解密到环境中
- [ ] 启动日志显示 KMS 解密成功

---

## 🔄 回滚方案

如果部署后出现问题：

### 方案 A: 快速回滚（推荐）

1. 恢复 app_desc.yaml
   ```bash
   cp owner/需求/8、KMS/app_desc.yaml.backup app_desc.yaml
   git add app_desc.yaml
   git commit -m "revert: 回滚 KMS 变更"
   ```

2. 关闭平台 KMS 特性（联系平台管理员）

3. 重新部署

### 方案 B: 修复配置

1. 检查平台变量配置是否正确
2. 确认所有变量都勾选了"敏感"
3. 重新完整部署

---

## 📊 变更影响范围

### 代码变更

- ✅ `app_desc.yaml` - 注释掉敏感变量
- ✅ 无其他代码变更

### 配置变更

- ✅ 平台环境变量 - 新增 5 个敏感变量
- ✅ KMS 特性 - 需要平台开启

### 运行时变化

- ✅ 启动时自动解密 KMS 信封
- ✅ 敏感变量从文件读取而非环境变量直接注入
- ✅ 部署记录和进程定义中不再出现明文凭证

---

## 🔍 常见问题

### Q1: 启动失败，提示找不到 APP_INTERNAL_TOKEN

**原因**: 平台配置未生效或未完整部署

**解决**: 
1. 确认平台已配置所有 5 个变量
2. 确认已勾选"敏感"
3. 进行完整部署（不是重启）

### Q2: 模块间调用失败，401 认证错误

**原因**: Token 值不匹配

**解决**:
1. 确认 `INTERFACE_APP_INTERNAL_TOKEN` = `APP_INTERNAL_TOKEN`
2. 确认值与原 app_desc.yaml 中一致

### Q3: 部署后敏感变量还是明文

**原因**: KMS 特性未开启

**解决**: 联系平台管理员开启应用的 KMS 特性

---

## 📚 相关文档

- [BKFlow_KMS敏感变量配置清单.md](./BKFlow_KMS敏感变量配置清单.md) - 完整分析文档
- [app_desc.yaml.backup](./app_desc.yaml.backup) - 原始配置备份
- [docs/guide/kms_integration.md](../../docs/guide/kms_integration.md) - KMS 集成文档

---

## ✅ 部署前最终确认

- [ ] 已备份 app_desc.yaml
- [ ] 已修改 app_desc.yaml 并提交代码
- [ ] 已在平台配置 5 个敏感变量
- [ ] 每个变量都已勾选"敏感"
- [ ] 已确认平台开启 KMS 特性
- [ ] 已准备回滚方案
- [ ] 已了解验证步骤

**确认无误后，可以开始部署。**

---

**文档版本**: 1.0  
**创建日期**: 2026-10-21  
**最后更新**: 2026-10-21
