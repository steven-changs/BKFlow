---
skill: 17-create-pr
description: 创建 Pull Request 并完成流程
---

# 17. 创建 Pull Request

## 技能目标
- 生成规范的 PR 标题和描述
- 创建 Pull Request
- 完成代码审查流程

## 执行步骤

### 17.1 准备 PR 信息

#### PR 标题规范
```
<type>: <简短描述> #<issue-number>
```

**示例**:
- `feat: 接入蓝鲸 KMS 敏感变量加密服务 #962`
- `fix: 修复 CSRF 403 错误支持 PaaS 部署 #965`
- `refactor: 优化 Celery Worker 启动配置`

#### PR 描述模板
```markdown
## 📋 变更说明

### 功能概述
<一段话描述这次变更的目的和内容>

### 变更内容
- 新增/修改了 XXX 功能
- 修复了 XXX 问题
- 优化了 XXX 性能

---

## 🎯 关联任务
- 关联 Issue: #<issue-number>
- TAPD: <tapd-link>

---

## 📝 实现细节

### 后端变更
- `bkflow/<module>/models.py` - 新增 XXX 字段
- `bkflow/<module>/views.py` - 实现 XXX 接口
- `bkflow/<module>/serializers.py` - 添加 XXX 验证

### 前端变更
- `frontend/src/views/XXX.vue` - 实现 XXX 页面
- `frontend/src/api/XXX.js` - 添加 XXX 接口调用

### 数据库变更
- [x] 包含 migration
- [ ] 无数据库变更

### 配置变更
- [x] 修改了配置文件
- [ ] 无配置变更

---

## ✅ 测试情况

### 单元测试
- [x] 新增单元测试
- [x] 所有测试通过 (XX tests passed)
- [ ] 无需新增测试

### 接口测试
| 接口 | 方法 | 测试状态 |
|------|------|----------|
| /api/XXX/ | GET | ✅ 通过 |
| /api/XXX/ | POST | ✅ 通过 |

### 功能测试
- [x] 正常流程测试通过
- [x] 异常处理测试通过
- [x] 边界条件测试通过

### 兼容性测试
- [x] 不影响现有功能
- [x] 向下兼容

---

## 🔍 审查要点

请重点关注:
1. <要点1>
2. <要点2>
3. <要点3>

---

## 📸 截图(可选)

### 功能演示
![功能截图](url)

### 效果对比
| Before | After |
|--------|-------|
| ![before](url) | ![after](url) |

---

## ⚠️ 注意事项

### 部署时需要
- [ ] 执行数据库 migration
- [ ] 更新配置文件
- [ ] 安装新依赖
- [ ] 重启服务

### 破坏性变更
- [ ] 无破坏性变更
- [ ] 有破坏性变更: <描述>

---

## 📚 相关文档
- [开发文档](link)
- [测试报告](link)
- [API 文档](link)

---

🤖 Generated with [Claude Code](https://claude.com/claude-code)
```

### 17.2 创建 PR

#### 使用 GitHub CLI (gh)
```powershell
# 安装 gh (如果还没有)
# winget install GitHub.cli

# 认证
gh auth login

# 创建 PR
gh pr create `
  --title "feat: 接入蓝鲸 KMS 敏感变量加密服务 #962" `
  --body-file PR_DESCRIPTION.md `
  --base master `
  --head feature/kms-integration

# 或交互式创建
gh pr create --web
```

#### 使用 GitLab CLI (glab)
```powershell
# 安装 glab
# choco install glab

# 认证
glab auth login

# 创建 MR
glab mr create `
  --title "feat: 接入蓝鲸 KMS 敏感变量加密服务 #962" `
  --description-file PR_DESCRIPTION.md `
  --target-branch master `
  --source-branch feature/kms-integration
```

#### 通过 Web 界面创建
```powershell
# 打开远程仓库
$repo = git remote get-url origin
$repo = $repo -replace "\.git$", ""
$repo = $repo -replace "git@(.+):", "https://`$1/"

# 打开 PR 创建页面
Start-Process "$repo/compare/master...feature/kms-integration"
```

### 17.3 PR 创建检查清单

创建 PR 前确认:
- [ ] 分支已推送到远程
- [ ] PR 标题清晰简洁
- [ ] PR 描述详细完整
- [ ] 关联了相关 Issue
- [ ] 标记了类型标签(feat/fix/refactor)
- [ ] 指定了审查人
- [ ] 选择了正确的目标分支(通常是 master)
- [ ] 勾选了"允许维护者编辑"(如适用)

### 17.4 设置 PR 选项

#### 标签(Labels)
- `enhancement` - 新功能
- `bug` - Bug 修复
- `refactor` - 重构
- `documentation` - 文档更新
- `urgent` - 紧急(如果需要)

#### 审查人(Reviewers)
- 指定团队成员
- 或使用 CODEOWNERS 自动指定

#### 里程碑(Milestone)
- 关联到对应的版本或迭代

#### 项目(Project)
- 添加到项目看板(如有)

### 17.5 处理 CI/CD 检查

#### 等待 CI 完成
```powershell
# 查看 PR 状态
gh pr view <pr-number>

# 查看 CI 检查
gh pr checks <pr-number>

# 等待所有检查通过
gh pr checks <pr-number> --watch
```

#### CI 失败处理
如果 CI 失败:
1. 查看失败原因
2. 在本地修复
3. 提交并推送
4. PR 会自动更新

```powershell
# 修复代码
# 编辑文件...

# 提交修复
git add <files>
git commit -m "fix: 修复 CI 检查错误"
git push origin $currentBranch

# PR 自动更新,CI 重新运行
```

### 17.6 代码审查响应

#### 处理审查意见
```markdown
## 审查意见处理清单

### 意见1: <描述>
- [x] 已修复
- [ ] 需要讨论
- [ ] 不需要修改,原因: <说明>

### 意见2: <描述>
- [x] 已修复
- Commit: <commit-hash>

### 意见3: <描述>
- [x] 已讨论并达成一致
- 结论: <说明>
```

#### 响应审查意见
```powershell
# 修复审查意见
# 编辑文件...

# 提交修复
git add <files>
git commit -m "fix: 根据审查意见修复 XXX"
git push origin $currentBranch

# 在 PR 中回复
gh pr comment <pr-number> --body "已修复,请再次审查"
```

### 17.7 PR 合并

#### 合并策略

**1. Squash and Merge (推荐)**
- 将所有提交压缩成一个
- 保持主分支历史简洁
- 适合多个小提交的功能

**2. Rebase and Merge**
- 保留所有提交
- 线性历史
- 适合提交历史整洁的分支

**3. Create a Merge Commit**
- 保留分支结构
- 完整历史
- 适合长期功能分支

#### 执行合并
```powershell
# 使用 CLI 合并
gh pr merge <pr-number> --squash --delete-branch

# 或在 Web 界面点击 Merge 按钮
```

### 17.8 合并后清理

#### 删除远程分支
```powershell
# 如果合并时没有自动删除
git push origin --delete feature/kms-integration

# 或使用 CLI
gh pr close <pr-number>
```

#### 删除本地分支
```powershell
# 切换回主分支
git checkout master

# 更新主分支
git pull origin master

# 删除本地功能分支
git branch -d feature/kms-integration

# 如果有未合并的提交,强制删除
git branch -D feature/kms-integration
```

#### 清理本地引用
```powershell
# 清理已删除的远程分支引用
git remote prune origin

# 或
git fetch --prune
```

### 17.9 生成完成报告

```markdown
# 开发流程完成报告

## 项目信息
- **功能**: <功能名称>
- **分支**: feature/<branch-name>
- **PR**: #<pr-number>
- **状态**: ✅ 已合并

---

## 时间线
- 开发启动: 2024-XX-XX
- 代码提交: 2024-XX-XX
- PR 创建: 2024-XX-XX
- 代码审查: 2024-XX-XX
- PR 合并: 2024-XX-XX

---

## 变更统计
- 提交数: X
- 新增文件: X
- 修改文件: X
- 新增代码: +XXX 行
- 删除代码: -XXX 行

---

## 测试结果
- 单元测试: ✅ 通过 (XX tests)
- 接口测试: ✅ 通过
- 功能测试: ✅ 通过
- CI/CD: ✅ 通过

---

## 文档
- [开发文档](link)
- [测试报告](link)
- [PR 链接](link)

---

## 后续工作
- [ ] 监控生产环境
- [ ] 更新用户文档
- [ ] 关闭相关 Issue
- [ ] 通知相关人员

---

## 经验总结
### 做得好的
- <总结1>
- <总结2>

### 可以改进的
- <总结1>
- <总结2>

### 教训
- <教训1>
- <教训2>
```

### 17.10 更新项目记忆(可选)

如果有重要的经验或教训,记录到项目记忆:
```powershell
# 创建记忆文件
# 参考 /memory 相关文档
```

## 预期输出
- ✅ PR 已创建
- ✅ 代码审查完成
- ✅ PR 已合并
- ✅ 分支已清理
- ✅ 流程完整结束

## 流程结束
恭喜! 你已完成完整的本地开发流程。
