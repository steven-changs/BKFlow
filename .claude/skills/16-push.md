---
skill: 16-push
description: 推送代码到远程仓库
---

# 16. 推送到远程仓库

## 技能目标
- 安全地推送代码到远程仓库
- 处理推送过程中的冲突
- 验证推送结果

## 执行步骤

### 16.1 首次推送

#### 推送到远程分支
```powershell
# 获取当前分支名
$currentBranch = git branch --show-current

# 推送到远程
git push origin $currentBranch

# 如果是新分支,设置上游跟踪
git push -u origin $currentBranch
```

#### 推送并设置上游
```powershell
# 推送并自动设置上游分支
git push --set-upstream origin $(git branch --show-current)

# 简写
git push -u origin $(git branch --show-current)
```

### 16.2 推送失败处理

#### 错误1: "Updates were rejected"(远程有新提交)
```powershell
# 原因: 远程分支有你本地没有的提交
# 解决步骤:

# 1. 获取远程更新
git fetch origin

# 2. 查看冲突
git log HEAD..origin/$currentBranch --oneline

# 3. 变基(推荐)
git pull --rebase origin $currentBranch

# 或合并
git pull origin $currentBranch

# 4. 如果有冲突,解决冲突
git status
# 编辑冲突文件
git add <resolved-files>
git rebase --continue  # 如果使用 rebase
# 或
git commit  # 如果使用 merge

# 5. 重新推送
git push origin $currentBranch
```

#### 错误2: "Permission denied"(权限问题)
```powershell
# 检查 SSH 密钥
ssh -T git@github.com
# 或
ssh -T git@git.example.com

# 检查远程 URL
git remote -v

# 如果是 HTTPS,可能需要输入密码或 token
# 如果是 SSH,检查密钥是否正确配置
```

#### 错误3: "No such remote"(远程不存在)
```powershell
# 查看远程配置
git remote -v

# 添加远程仓库
git remote add origin <repository-url>

# 或修改远程 URL
git remote set-url origin <repository-url>
```

### 16.3 强制推送(谨慎使用)

#### 何时需要强制推送
- 修改了已推送的提交(如 `git commit --amend`)
- 执行了 rebase 操作
- 需要覆盖远程分支

#### 安全的强制推送
```powershell
# ⚠️ 仅在自己的功能分支使用
# ⚠️ 永远不要在主分支或共享分支上使用

# 方法1: 使用 --force-with-lease(更安全)
git push --force-with-lease origin $currentBranch

# 方法2: 普通强制推送(危险)
# git push --force origin $currentBranch
```

**注意事项**:
- ✅ 可以在自己的功能分支使用
- ❌ 不要在 master/main 分支使用
- ❌ 不要在其他人正在使用的分支使用
- ⚠️ 使用前确认没有人基于你的分支开发

### 16.4 验证推送结果

#### 检查远程分支
```powershell
# 查看远程分支
git branch -r

# 查看本地和远程的关系
git branch -vv

# 确认本地和远程同步
git fetch origin
git log HEAD..origin/$currentBranch --oneline  # 应该为空
```

#### 在 GitLab/GitHub 上验证
访问远程仓库,检查:
- [ ] 分支已出现在分支列表
- [ ] 提交已显示
- [ ] Commit message 正确
- [ ] 文件变更正确

### 16.5 推送后清理

#### 查看状态
```powershell
# 确认工作区干净
git status

# 确认已完全同步
git log --oneline --graph -5
```

#### 删除本地临时文件
```powershell
# 清理未跟踪的文件(谨慎)
git clean -n  # 预览将删除的文件
git clean -f  # 实际删除

# 清理未跟踪的目录
git clean -fd
```

### 16.6 推送多个分支(可选)

#### 推送所有分支
```powershell
# 推送所有本地分支到远程
git push --all origin

# 推送所有标签
git push --tags origin
```

### 16.7 生成推送报告

```markdown
# 推送报告

**推送时间**: 2024-XX-XX HH:MM
**推送分支**: <branch-name>
**远程仓库**: <repository-url>

## 推送命令
```powershell
git push -u origin <branch-name>
```

## 推送内容
- 提交数: X
- 新增文件: X
- 修改文件: X
- 删除文件: X

## 提交列表
```
git log origin/<branch>~X..origin/<branch> --oneline
<输出>
```

## 验证结果
- [✅] 推送成功
- [✅] 远程分支已更新
- [✅] 提交已同步
- [✅] 可以在远程仓库看到变更

## 远程地址
<repository-url>/tree/<branch-name>

## 下一步
- [ ] 发起 Pull Request
- [ ] 通知团队成员
- [ ] 更新任务状态
```

### 16.8 推送检查清单

推送完成后确认:
- [ ] `git push` 成功执行
- [ ] 无错误或警告信息
- [ ] `git status` 显示 "up to date with origin"
- [ ] 在远程仓库能看到新提交
- [ ] 分支已在远程仓库出现
- [ ] CI/CD 流水线开始运行(如有)

### 16.9 常见推送策略

#### 策略1: 频繁小推送
```powershell
# 优点: 便于协作,减少冲突
# 适用: 团队协作开发

# 每完成一个小功能就推送
git add <files>
git commit -m "feat: xxx"
git push origin $currentBranch
```

#### 策略2: 完整功能推送
```powershell
# 优点: 保持远程分支整洁
# 适用: 独立功能开发

# 完成整个功能后一次性推送
# 本地多个小提交可以先合并
git push origin $currentBranch
```

## 预期输出
- ✅ 代码已推送到远程
- ✅ 远程分支已更新
- ✅ 本地与远程同步
- ✅ 可以发起 PR

## 下一步
执行 `/17-create-pr` 创建 Pull Request
