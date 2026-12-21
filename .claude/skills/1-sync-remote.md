---
skill: 1-sync-remote
description: 拉取远程代码并处理冲突
---

# 1. 同步远程代码

## 技能目标
- 确认远程代码仓状态
- 拉取最新代码
- 处理可能的冲突

## 执行步骤

### 1.1 检查当前状态
```powershell
# 查看当前分支和状态
git status
git branch -vv

# 查看远程分支信息
git remote -v
git fetch --all
```

### 1.2 确认远程仓状态
```powershell
# 查看本地与远程的差异
git log HEAD..origin/$(git branch --show-current) --oneline

# 查看远程分支列表
git branch -r
```

### 1.3 拉取远程代码
```powershell
# 拉取当前分支最新代码
git pull origin $(git branch --show-current)
```

### 1.4 处理冲突(如果有)
如果出现冲突:
1. 查看冲突文件: `git status`
2. 手动解决冲突或使用工具
3. 标记为已解决: `git add <file>`
4. 完成合并: `git commit`

**冲突处理策略**:
- 优先保留远程更新(团队协作)
- 必要时与团队沟通
- 记录冲突原因和解决方式

### 1.5 验证拉取结果
```powershell
# 确认代码已同步
git log --oneline -5

# 确认工作区干净
git status
```

## 预期输出
- ✅ 本地代码与远程同步
- ✅ 无未解决的冲突
- ✅ 工作区状态干净

## 下一步
执行 `/2-switch-branch` 切换到开发分支
