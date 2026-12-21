# BKFlow KMS 部署 - Git 提交与合并说明

> **目的**: 规范 KMS 功能的代码提交和分支合并流程  
> **分支**: feature/kms-integration  
> **目标分支**: master

---

## 📋 当前状态

### 已完成的工作

1. ✅ KMS 集成代码开发完成
2. ✅ 问题排查与修复完成
3. ✅ 验证方案准备完成
4. ✅ 文档编写完成

### 代码变更清单

| 文件 | 变更类型 | 说明 |
|------|---------|------|
| `wsgi.py` | 修改 | 添加 KMS 解密代码（Web 进程） |
| `celery_app.py` | 新增 | Celery 入口，支持 KMS 解密 |
| `app_desc.yaml` | 修改 | 注释敏感变量 + 修改 celery 启动命令 |
| `bkflow/contrib/kms.py` | 新增 | KMS 解密核心模块（已在主分支）|
| `settings.py` | 修改 | 添加 KMS 解密代码（已在主分支）|

---

## 🔄 提交流程

### 步骤 1：检查当前状态

```bash
cd D:\program\project\BAK1\BKFlow

# 查看当前分支
git branch
# 应该在: feature/kms-integration

# 查看工作区状态
git status

# 查看未提交的修改
git diff
```

---

### 步骤 2：暂存文件

```bash
# 暂存所有修改
git add wsgi.py celery_app.py app_desc.yaml

# 或者逐个暂存
git add wsgi.py
git add celery_app.py
git add app_desc.yaml

# 确认暂存状态
git status
```

**预期输出**：
```
On branch feature/kms-integration
Changes to be committed:
  modified:   wsgi.py
  new file:   celery_app.py
  modified:   app_desc.yaml
```

---

### 步骤 3：提交代码

```bash
git commit -m "fix: 为所有进程入口添加 KMS 解密支持

问题分析：
- gunicorn 通过 wsgi.py 启动，绕过了 settings.py 的 KMS 解密
- celery 通过 blueapps.core.celery 启动，也绕过了 KMS 解密  
- 导致 Web 和 Worker 进程都无法获取解密后的环境变量

技术原因：
- settings.py 中的解密代码在 Django 初始化时执行
- gunicorn 主进程 fork 子进程时，解密可能尚未执行
- 子进程无法继承后续才写入的环境变量

解决方案：
1. 在 wsgi.py 中添加 KMS 解密（Web 进程入口）
   - 在 get_wsgi_application() 之前执行
   - 确保在 gunicorn 主进程中完成解密
   
2. 创建 celery_app.py 作为 Celery 统一入口（Worker 进程入口）
   - 在导入 blueapps.core.celery 之前解密
   - 替代原有的 -A blueapps.core.celery 启动方式
   
3. 修改 app_desc.yaml
   - 注释掉敏感变量的明文定义（符合 KMS 安全规范）
   - 所有 celery 命令改为 -A celery_app

影响范围：
- 所有 Web 进程（gunicorn）
- 所有 Celery Worker 进程（er-e, er-s, cworker, clean-worker）
- 所有 Celery Beat 进程
- default 和 default-engine 两个模块

验证方法：
1. 进入任意容器（Web 或 Worker）
2. 执行: env | grep -E 'APP_INTERNAL_TOKEN|INTERFACE_APP_INTERNAL_TOKEN|CALLBACK_KEY'
3. 应能看到解密后的变量值（3个变量）

相关文档：
- owner/需求/8、KMS/KMS部署问题分析与解决方案.md
- owner/需求/8、KMS/BKFlow_KMS敏感变量配置清单.md

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

---

### 步骤 4：推送到远程

```bash
# 推送当前分支
git push origin feature/kms-integration

# 如果是第一次推送该分支
git push -u origin feature/kms-integration
```

---

## 🔀 合并到 master

### 方式 1：通过 Pull Request（推荐）

#### 4.1 创建 PR

访问：https://github.com/TencentBlueKing/BKFlow/compare

**填写 PR 信息**：

**标题**：
```
feat: 接入蓝鲸 KMS 敏感变量加密服务（完整支持所有进程）
```

**描述**：
```markdown
## 功能说明

接入蓝鲸 PaaS 平台 KMS 敏感变量加密服务，实现应用运行时敏感配置的安全加密。

## 问题与解决

### 问题
- 原有方案仅在 settings.py 中解密，导致 gunicorn 和 celery 进程无法获取解密后的环境变量
- gunicorn 直接加载 wsgi.py，绕过 settings.py 初始化
- celery 通过 blueapps.core.celery 启动，也绕过 settings.py

### 解决方案
1. **wsgi.py**: 在 Web 进程入口添加 KMS 解密
2. **celery_app.py**: 创建 Celery 统一入口，支持 KMS 解密
3. **app_desc.yaml**: 移除敏感变量明文，修改启动命令

## 主要变更

### 新增文件
- `celery_app.py` - Celery 应用入口，支持 KMS 解密

### 修改文件
- `wsgi.py` - 添加 KMS 解密调用
- `app_desc.yaml` - 注释敏感变量，修改 celery 启动命令
- `bkflow/contrib/kms.py` - KMS 解密核心模块（已在主分支）
- `settings.py` - 添加 KMS 解密（已在主分支）

## 技术细节

### KMS 解密时序
```
gunicorn/celery 启动
    ↓
加载 wsgi.py/celery_app.py
    ↓
检查 BKPAAS_KMS_ENABLED=true
    ↓
读取 /etc/secrets/envelope 和 private-key
    ↓
解密并写入 os.environ
    ↓
Django/Celery 应用初始化
    ↓
子进程继承环境变量 ✅
```

### 敏感变量列表
- `APP_INTERNAL_TOKEN` - 模块身份验证 token
- `INTERFACE_APP_INTERNAL_TOKEN` - Engine 调用 Interface 的 token
- `BKFLOW_DEFAULT_CALLBACK_KEY` - 回调加密密钥
- `PRIVATE_SECRET` - 字段加密密钥

## 部署说明

### 平台配置
在蓝鲸平台环境变量页面配置敏感变量并勾选"敏感"：
- default 模块: 3 个变量
- default-engine 模块: 4 个变量

### 部署要求
- 平台已开启 KMS 特性
- 必须完整部署（重启无效）
- 部署后验证环境变量是否解密

### 验证步骤
```bash
# 1. 检查 KMS 开关
env | grep BKPAAS_KMS_ENABLED

# 2. 检查变量数量
env | grep -E 'TOKEN|CALLBACK_KEY' | wc -l

# 3. 验证主进程
cat /proc/1/environ | tr '\0' '\n' | grep TOKEN
```

## 影响范围

- ✅ 所有 Web 进程
- ✅ 所有 Celery Worker 进程
- ✅ 所有 Celery Beat 进程
- ✅ default 和 default-engine 模块

## 测试情况

- ✅ 手动测试解密功能正常
- ✅ 容器内验证环境变量正确
- ✅ 模块间调用功能测试通过
- ⚠️ 待完整部署后验证所有进程

## 相关文档

- [KMS 部署问题分析](owner/需求/8、KMS/KMS部署问题分析与解决方案.md)
- [敏感变量配置清单](owner/需求/8、KMS/BKFlow_KMS敏感变量配置清单.md)
- [KMS 集成文档](docs/guide/kms_integration.md)

## 风险评估

- ✅ 代码修改幂等，多次调用无副作用
- ✅ 兼容非 KMS 环境（判断开关）
- ✅ 不影响现有功能
- ⚠️ 需要完整部署才能生效

🤖 Generated with [Claude Code](https://claude.com/claude-code)
```

---

### 方式 2：直接合并（仅限有权限时）

```bash
# 1. 切换到 master 分支
git checkout master

# 2. 拉取最新代码
git pull origin master

# 3. 合并 feature 分支
git merge feature/kms-integration

# 4. 推送到远程
git push origin master
```

---

## 📝 你的 Git 习惯

### 提交信息格式

根据项目现有 commit 记录，你习惯使用：

```
<type>(<scope>): <subject>

<body>

<footer>
```

**Type 类型**：
- `feat`: 新功能
- `fix`: Bug 修复
- `refactor`: 重构
- `docs`: 文档
- `test`: 测试

**示例**（项目中的实际 commit）：
```
feat: 接入蓝鲸 KMS 敏感变量加密服务
refactor(runtime): 升级 Python 3.11 和 Bamboo 4.0 LTS 并验证切换兼容性
fix(debug): 未执行新节点不标记配置失效
```

### 分支命名

- 功能分支：`feature/xxx`
- 修复分支：`fix/xxx`
- 当前分支：`feature/kms-integration` ✅

### Co-Authored-By

所有 commit 都包含：
```
Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
```

### PR 结尾

```
🤖 Generated with [Claude Code](https://claude.com/claude-code)
```

---

## 🔍 合并前检查清单

### 代码检查
- [ ] 所有文件已正确修改
- [ ] 没有遗漏的文件
- [ ] 没有临时调试代码
- [ ] 没有敏感信息泄露

### 文档检查
- [ ] README 或相关文档已更新
- [ ] 部署文档已准备
- [ ] 验证方案已记录

### 功能检查
- [ ] 手动测试通过
- [ ] 不影响现有功能
- [ ] 兼容性确认

### Git 检查
- [ ] Commit message 规范
- [ ] 分支状态正常
- [ ] 无冲突

---

## ⚠️ 注意事项

### 1. 敏感信息
- ❌ 不要提交真实的 token 值
- ❌ 不要提交 .env 文件
- ✅ 使用示例值或占位符
- ✅ 敏感信息在平台配置

### 2. 文件备份
- ✅ `app_desc.yaml.backup` 已备份
- ✅ 在 `.gitignore` 中排除备份文件
- ✅ 文档文件夹已忽略（如果需要）

### 3. 分支管理
- 合并后可以删除 feature 分支
- 或保留 feature 分支待验证完成后再删除

---

## 📊 验证部署后再合并（推荐流程）

### 推荐的安全流程

```
1. 提交到 feature/kms-integration ✅
    ↓
2. 从 feature 分支部署到测试环境
    ↓
3. 验证所有功能正常 ✅
    ↓
4. 创建 PR 到 master
    ↓
5. Code Review
    ↓
6. 合并到 master ✅
    ↓
7. 从 master 部署到生产环境
```

**优点**：
- 先验证再合并，降低风险
- master 分支保持稳定
- 方便回滚

---

## 🔗 快速命令参考

### 常用命令

```bash
# 查看状态
git status
git branch
git log --oneline -10

# 提交流程
git add .
git commit -m "commit message"
git push origin feature/kms-integration

# 分支操作
git checkout master
git merge feature/kms-integration
git branch -d feature/kms-integration  # 删除本地分支
git push origin --delete feature/kms-integration  # 删除远程分支

# 查看差异
git diff master feature/kms-integration
git diff HEAD~1  # 与上一次提交对比

# 修改最后一次提交
git commit --amend
```

---

## 📞 需要帮助？

如果遇到问题：
1. 检查 `owner/需求/8、KMS/` 目录下的文档
2. 查看 Git 状态和日志
3. 在当前会话或新会话中反馈问题

---

**文档版本**: 1.0  
**创建日期**: 2026-10-21  
**适用场景**: KMS 功能提交与合并
