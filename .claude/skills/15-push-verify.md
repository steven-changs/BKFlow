---
skill: 15-push-verify
description: 推送前验证本地提交
---

# 15. 推送前验证

## 技能目标
- 全面验证本地提交
- 确保与远程仓库同步
- 避免推送后出现问题

## 执行步骤

### 15.1 提交完整性检查

#### 查看提交历史
```powershell
# 查看最近的提交
git log --oneline -5

# 查看详细信息
git log -1 --stat

# 查看提交图
git log --oneline --graph -10
```

#### 检查提交内容
```powershell
# 查看最新提交的完整 diff
git show HEAD

# 查看提交的文件列表
git diff-tree --no-commit-id --name-status -r HEAD

# 统计变更
git show HEAD --numstat
```

### 15.2 与远程分支对比

#### 更新远程信息
```powershell
# 获取远程最新信息
git fetch origin

# 查看本地与远程的差异
git log origin/$(git branch --show-current)..HEAD --oneline
```

#### 检查是否需要合并远程变更
```powershell
# 查看远程是否有新提交
git log HEAD..origin/$(git branch --show-current) --oneline

# 如果有,需要先 pull
if ($LASTEXITCODE -eq 0 -and (git log HEAD..origin/$(git branch --show-current) --oneline)) {
    Write-Host "⚠️ 远程有新提交,需要先 pull"
    git pull --rebase origin $(git branch --show-current)
}
```

### 15.3 代码质量再检查

#### 运行完整测试
```powershell
# 运行所有测试
python manage.py test --parallel

# 或只运行相关模块的测试
python manage.py test bkflow.<module>

# 前端测试
cd frontend
npm run test
cd ..
```

#### 代码格式检查
```powershell
# Python
flake8 bkflow/<module>/ --max-line-length=120 --statistics

# JavaScript
cd frontend
npm run lint
cd ..
```

#### 静态检查(可选)
```powershell
# Python 类型检查
mypy bkflow/<module>/ --ignore-missing-imports

# 安全检查
bandit -r bkflow/<module>/
```

### 15.4 数据库迁移验证

#### 如果有 migration
```powershell
# 检查 migration 文件
git show HEAD --name-only | Select-String "migrations"

# 验证 migration
python manage.py migrate --plan

# 尝试应用(在测试环境)
python manage.py migrate

# 尝试回滚
python manage.py migrate <app> <previous_migration>
```

### 15.5 依赖检查

#### 是否有新增依赖
```powershell
# 检查 requirements.txt 变更
git show HEAD -- requirements.txt

# 如果有变更,确认是否在虚拟环境中安装
pip list | Select-String "<new-package>"
```

#### 前端依赖
```powershell
# 检查 package.json 变更
git show HEAD -- frontend/package.json

# 如果有变更,确认是否安装
cd frontend
npm list <new-package>
cd ..
```

### 15.6 配置变更检查

#### 敏感配置检查
```powershell
# 检查配置文件变更
git show HEAD -- config/dev.py
git show HEAD -- .env

# 确认不包含敏感信息
git show HEAD | Select-String -Pattern "password|secret|token|key" -Context 2
```

#### 配置文档同步
```powershell
# 如果有配置变更,确认文档是否更新
git show HEAD -- docs/
git show HEAD -- README.md
```

### 15.7 与团队成员确认(可选)

#### 影响评估
```markdown
# 变更影响评估

## 影响范围
- [ ] 只影响新功能,不影响现有功能
- [ ] 修改了公共模块,可能影响其他功能
- [ ] 修改了数据模型,需要 migration
- [ ] 修改了配置,需要更新部署配置

## 破坏性变更
- [ ] 无破坏性变更
- [ ] 有破坏性变更: <描述>

## 需要团队知晓
- [ ] 需要更新依赖
- [ ] 需要执行 migration
- [ ] 需要更新配置文件
- [ ] 需要更新文档
```

### 15.8 推送前检查清单

#### 最终检查
- [ ] 所有测试通过
- [ ] 代码格式符合规范
- [ ] Commit message 规范
- [ ] 无敏感信息泄漏
- [ ] 与远程分支同步
- [ ] Migration 已验证(如有)
- [ ] 依赖已记录(如有)
- [ ] 文档已更新(如需要)
- [ ] 工作区干净
- [ ] 已与团队沟通(如需要)

### 15.9 生成验证报告

```markdown
# 推送前验证报告

**验证时间**: 2024-XX-XX HH:MM
**分支**: <branch-name>
**提交数**: <count>

## 提交信息
```
git log --oneline origin/<branch>..HEAD
<输出>
```

## 测试结果
- [✅] 单元测试: 全部通过 (XX tests)
- [✅] 接口测试: 全部通过
- [✅] 代码格式: 无错误
- [✅] 静态检查: 无警告

## 数据库迁移
- [✅] 无 migration
- 或: [✅] Migration 已验证

## 依赖变更
- [✅] 无依赖变更
- 或: [✅] 新增依赖已记录

## 安全检查
- [✅] 无敏感信息泄漏
- [✅] 无安全漏洞

## 远程同步
- [✅] 本地领先远程 X 个提交
- [✅] 远程无新提交需要合并

## 验证结论
✅ 所有检查通过,可以安全推送
```

### 15.10 准备推送命令

```powershell
# 查看将要推送的分支
$currentBranch = git branch --show-current

Write-Host "准备推送到: origin/$currentBranch"

# 显示将要推送的提交
git log origin/$currentBranch..HEAD --oneline

Write-Host "`n执行命令:"
Write-Host "git push origin $currentBranch"
```

## 预期输出
- ✅ 提交内容已全面验证
- ✅ 所有检查通过
- ✅ 准备好推送

## 下一步
执行 `/16-push` 推送到远程仓库
