# PR #962 Commitlint 修复指南

## 📋 问题描述

### 错误信息
```
Error: You have commit messages with errors

⧗   input: feat: 接入蓝鲸 KMS 敏感变量加密服务

- 添加 bk-kms-sdk 依赖并解决依赖冲突
  - 升级 cryptography 42.0.4 → 50.0.2
  - 删除 bk-crypto-python-sdk==2.0.1（由 bk-kms-sdk 自动安装 4.1.1）
- 实现 KMS 敏感变量自动解密功能
  - 在 settings.py 中根据 BKPAAS_KMS_ENABLED 环境变量条件调用
  - 函数内部专注解密逻辑，判断逻辑由外层统一处理
- 提供完整的集成文档和使用示例
- 配置文件修改：更新 app_desc.yaml

✖   Your subject should contain issue id [content-rule]

✖   found 1 problems, 0 warnings
ⓘ   Get help: https://github.com/conventional-changelog/commitlint/#what-is-commitlint
```

### 问题原因
提交信息的**第一行（subject）末尾**缺少 issue ID，不符合项目的 commitlint 规则。

---

## 🔍 Commitlint 规则说明

### 规则配置文件
路径：`D:\program\project\BAK1\BKFlow\commitlint.config.js`

### 核心规则（第 32-43 行）
```javascript
rules: {
    'content-rule': [2, 'always'],
},
plugins: [
    {
        rules: {
            'content-rule': ({subject}) => {
                const pattern = /#\d+$|--story=\d+$|--bug=\d+$/;
                return [
                    pattern.test(subject.trim()),
                    `Your subject should contain issue id`,
                ];
            }
        }
    }
]
```

### 正则表达式解析
```javascript
const pattern = /#\d+$|--story=\d+$|--bug=\d+$/;
```

**含义**：提交信息的第一行末尾必须包含以下格式之一：
- `#数字` - Issue/PR 编号（如 `#962`）
- `--story=数字` - Story ID（如 `--story=139191873`）
- `--bug=数字` - Bug ID（如 `--bug=12345`）

**示例**：
```bash
# ✅ 正确格式
feat: 接入蓝鲸 KMS 敏感变量加密服务 #962
feat: 接入蓝鲸 KMS 敏感变量加密服务 --story=139191873
fix: 修复用户登录问题 --bug=12345

# ❌ 错误格式
feat: 接入蓝鲸 KMS 敏感变量加密服务
feat: 接入蓝鲸 KMS 敏感变量加密服务 (#962)  # 不在末尾
feat: #962 接入蓝鲸 KMS 敏感变量加密服务     # 不在末尾
```

---

## 🔧 修复步骤

### 步骤 1：确定 Issue ID

选择合适的 ID 格式：
1. **PR 编号**：如果有 PR，使用 `#PR编号`（如 `#962`）
2. **Story ID**：如果有需求/任务编号，使用 `--story=编号`
3. **Bug ID**：如果是修复 Bug，使用 `--bug=编号`
4. **临时占位**：如果暂时没有，可以先用 `--story=0` 或 `#0`，后续更新

### 步骤 2：修改提交信息

**原提交信息**：
```
feat: 接入蓝鲸 KMS 敏感变量加密服务

- 添加 bk-kms-sdk 依赖并解决依赖冲突
  ...
```

**修正后（使用 #962）**：
```
feat: 接入蓝鲸 KMS 敏感变量加密服务 #962

- 添加 bk-kms-sdk 依赖并解决依赖冲突
  ...
```

### 步骤 3：执行修改

```powershell
# 切换到项目目录
cd D:\program\project\BAK1\BKFlow

# 修改最后一次提交信息
git commit --amend -m "feat: 接入蓝鲸 KMS 敏感变量加密服务 #962

- 添加 bk-kms-sdk 依赖并解决依赖冲突
  - 升级 cryptography 42.0.4 → 50.0.2
  - 删除 bk-crypto-python-sdk==2.0.1（由 bk-kms-sdk 自动安装 4.1.1）
- 实现 KMS 敏感变量自动解密功能
  - 在 settings.py 中根据 BKPAAS_KMS_ENABLED 环境变量条件调用
  - 函数内部专注解密逻辑，判断逻辑由外层统一处理
- 提供完整的集成文档和使用示例
- 配置文件修改：更新 app_desc.yaml"
```

### 步骤 4：强制推送

```powershell
# 强制推送到远程分支
git push origin feature/kms-integration --force
```

**注意**：强制推送会覆盖远程分支的历史，确保：
- 这是你自己的分支
- 没有其他人在使用这个分支
- PR 的评论和讨论历史会保留

### 步骤 5：验证修改

```powershell
# 查看最新提交
git log --oneline -1

# 期望输出
# a67379b7 feat: 接入蓝鲸 KMS 敏感变量加密服务 #962
```

---

## ✅ 修复结果

### 本次修复
- **原提交 ID**：`01f5adee`
- **新提交 ID**：`a67379b7`
- **修改内容**：在第一行末尾添加 `#962`

### 推送记录
```bash
Enumerating objects: 26, done.
Counting objects: 100% (26/26), done.
Delta compression using up to 16 threads
Compressing objects: 100% (15/15), done.
Writing objects: 100% (15/15), 8.87 KiB | 757.00 KiB/s, done.
Total 15 (delta 10), reused 0 (delta 0), pack-reused 0 (from 0)
remote: Resolving deltas: 100% (10/10), completed with 10 local objects.
To github.com:steven-changs/BKFlow.git
 + 01f5adee...a67379b7 feature/kms-integration -> feature/kms-integration (forced update)
```

### 验证清单
- ✅ 提交信息第一行末尾包含 `#962`
- ✅ 远程分支已更新
- ✅ 等待 GitHub Actions commitlint 检查通过

---

## 📚 项目中的其他提交示例

### 使用 --story= 格式
```bash
73c45ea0 refactor(runtime): 升级 Python 3.11 和 Bamboo 4.0 LTS 并验证切换兼容性 --story=139191873
75879886 --story=137483417 【2.2.4验收遗留单据】新版流程调试，节点执行详情报错需优化提示 (#958)
```

### 使用 # 格式
```bash
a67379b7 feat: 接入蓝鲸 KMS 敏感变量加密服务 #962
```

---

## 🚨 常见问题

### Q1：为什么要在第一行末尾加 ID？
**A**：这是项目的规范要求，便于：
- 关联需求/任务/Bug 追踪系统
- 自动生成变更日志（changelog）
- 追溯代码变更的业务背景

### Q2：三种格式有什么区别？
**A**：功能上没有区别，都符合 commitlint 规则：
- `#数字` - 简洁，适合 GitHub Issue/PR 编号
- `--story=数字` - 明确，适合项目管理系统的 Story ID
- `--bug=数字` - 明确，适合 Bug 修复

建议与团队其他提交保持一致的风格。

### Q3：可以在提交信息中间加 ID 吗？
**A**：不可以。正则表达式 `/#\d+$/` 中的 `$` 表示必须在**行尾**。

```bash
# ❌ 错误
feat: #962 接入蓝鲸 KMS 敏感变量加密服务

# ✅ 正确
feat: 接入蓝鲸 KMS 敏感变量加密服务 #962
```

### Q4：如果暂时没有 Story ID 怎么办？
**A**：可以使用临时占位：
```bash
# 使用 PR 编号
feat: 接入蓝鲸 KMS 敏感变量加密服务 #962

# 或使用临时编号
feat: 接入蓝鲸 KMS 敏感变量加密服务 --story=0
```

后续可以通过 `git commit --amend` 更新。

### Q5：如果推送失败怎么办？
**A**：可能的原因和解决方案：

**SSH 连接问题**：
```powershell
# 测试 SSH 连接
ssh -T git@github.com

# 如果失败，检查：
# 1. SSH 密钥是否配置
# 2. 网络是否正常
# 3. 防火墙/代理设置
```

**权限问题**：
```powershell
# 检查远程仓库配置
git remote -v

# 确保你有推送权限
```

**分支保护**：
```bash
# 如果分支有保护规则，可能无法强制推送
# 需要联系仓库管理员或使用其他分支
```

### Q6：强制推送会丢失什么吗？
**A**：强制推送会：
- ✅ 保留：PR 的评论、讨论、Review 记录
- ✅ 保留：其他文件和代码内容
- ❌ 覆盖：远程分支的提交历史

**安全使用前提**：
- 这是你自己的 feature 分支
- 没有其他协作者在使用这个分支
- 已经备份了重要内容

---

## 🔗 相关资源

### 官方文档
- [Commitlint 官方文档](https://github.com/conventional-changelog/commitlint)
- [Conventional Commits 规范](https://www.conventionalcommits.org/)

### 项目配置
- `commitlint.config.js` - 提交信息检查配置
- `.github/workflows/` - GitHub Actions 工作流

### 相关文档
- `PR962_提交操作完整记录.md` - PR 提交完整流程
- 本文档 - Commitlint 修复指南

---

## 📝 快速参考

### 检查提交信息格式
```bash
# 查看最新提交
git log --oneline -1

# 查看完整提交信息
git log -1 --pretty=format:"%s"
```

### 修改提交信息
```bash
# 修改最后一次提交
git commit --amend -m "新的提交信息 #962"

# 修改并保留原信息（进入编辑器）
git commit --amend
```

### 推送更新
```bash
# 强制推送
git push origin <branch-name> --force

# 更安全的强制推送（如果远程有新提交会失败）
git push origin <branch-name> --force-with-lease
```

---

**文档创建时间**：2025-01-XX  
**适用版本**：BKFlow 2.2.x  
**状态**：已完成  
**维护者**：开发团队
