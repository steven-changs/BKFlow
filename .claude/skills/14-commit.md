---
skill: 14-commit
description: 执行提交并处理提交错误
---

# 14. 执行提交

## 技能目标
- 执行 git commit
- 处理提交过程中的错误
- 必要时修改或合并提交

## 执行步骤

### 14.1 首次提交

#### 执行提交
```powershell
# 方法1: 使用准备好的 commit message
git commit -F .git/COMMIT_EDITMSG

# 方法2: 直接指定 message
git commit -m "feat(xxx): <subject>" -m "<body>" -m "#<issue>"

# 方法3: 打开编辑器
git commit
```

#### 添加 Co-Authored-By
根据项目规范,添加归属信息:
```powershell
$commitMsg = @"
feat(xxx): <subject>

<body>

#<issue-number>

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
"@
git commit -m $commitMsg
```

#### 验证提交
```powershell
# 查看最新提交
git log -1

# 查看提交详情
git show HEAD

# 查看提交的文件
git show --name-status HEAD
```

### 14.2 提交后发现问题

#### 场景1: 遗漏文件
```powershell
# 添加遗漏的文件
git add <forgotten-file>

# 修补上一次提交(不改变 commit message)
git commit --amend --no-edit

# 如果要改 message
git commit --amend
```

#### 场景2: 发现代码错误
```powershell
# 修复代码
# 编辑文件...

# 添加修复
git add <fixed-file>

# 合并到上一次提交
git commit --amend --no-edit
```

#### 场景3: Commit Message 错误
```powershell
# 只修改 commit message
git commit --amend

# 或直接指定新的 message
git commit --amend -m "corrected message"
```

### 14.3 多次提交需要合并

如果在开发过程中有多个小提交,需要合并成一个:

#### 使用 soft reset
```powershell
# 查看最近的提交
git log --oneline -5

# 重置到某个提交,保留所有变更
git reset --soft HEAD~3  # 回退3个提交

# 重新提交
git commit -m "feat(xxx): 完整的功能描述"
```

#### 使用 interactive rebase(高级)
```powershell
# 交互式 rebase 最近 3 个提交
git rebase -i HEAD~3

# 在编辑器中:
# pick <commit1>
# squash <commit2>  # 改为 squash 或 s
# squash <commit3>

# 保存后,会提示编辑合并后的 commit message
```

### 14.4 处理 Git Hooks 错误

#### Pre-commit Hook 失败
```powershell
# 查看错误信息
# 通常是代码格式或测试失败

# 修复问题
flake8 <file>
python manage.py test

# 重新提交
git commit
```

#### Commit Message Hook 失败
```powershell
# 如果 commit message 格式不符合规范
# 查看项目的 commit message 规范
cat .git/hooks/commit-msg

# 修改 commit message
git commit --amend
```

#### 跳过 hooks(仅在必要时)
```powershell
# ⚠️ 谨慎使用,可能违反项目规范
git commit --no-verify
```

### 14.5 提交检查清单

提交后验证:
- [ ] `git log -1` - commit message 正确
- [ ] `git show HEAD` - 变更内容正确
- [ ] `git status` - 工作区干净
- [ ] 提交包含所有必要文件
- [ ] 不包含不应提交的文件
- [ ] Commit message 符合规范

### 14.6 常见错误处理

#### 错误1: "Changes not staged for commit"
```powershell
# 原因: 文件修改后忘记 add
# 解决:
git add <file>
git commit --amend --no-edit
```

#### 错误2: "Your branch is ahead of 'origin/xxx'"
```powershell
# 正常情况,表示本地有新提交
# 下一步应该 push
git status
```

#### 错误3: "nothing to commit, working tree clean"
```powershell
# 原因: 没有暂存任何文件
# 解决:
git add <files>
git commit
```

#### 错误4: Commit message 为空
```powershell
# 原因: 使用 git commit 后没有输入 message
# 解决:
git commit -m "your message here"
```

### 14.7 生成提交报告

```markdown
# 提交报告

**提交时间**: 2024-XX-XX HH:MM
**提交分支**: <branch-name>
**Commit SHA**: <commit-hash>

## Commit Message
```
<commit message>
```

## 变更统计
```
git show HEAD --stat
<输出>
```

## 变更文件 (共 X 个)
- `file1.py` (+XX -XX)
- `file2.py` (+XX -XX)
- ...

## 验证结果
- [✅] Commit message 符合规范
- [✅] 所有变更已包含
- [✅] 工作区干净
- [✅] 可以推送到远程

## 下一步
- [ ] 推送到远程仓库
- [ ] 发起 Pull Request
```

## 预期输出
- ✅ 代码已成功提交
- ✅ Commit message 规范
- ✅ 所有变更已包含
- ✅ 工作区状态干净

## 下一步
执行 `/15-push-verify` 推送前验证
