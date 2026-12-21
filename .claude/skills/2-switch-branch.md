---
skill: 2-switch-branch
description: 切换或创建开发分支
---

# 2. 切换开发分支

## 技能目标
- 根据需求切换到合适的分支
- 创建新的功能分支(如需要)
- 确保分支策略正确

## 执行步骤

### 2.1 确认当前分支
```powershell
git branch -vv
git status
```

### 2.2 分支选择策略

**场景A: 继续现有功能开发**
```powershell
# 切换到已有开发分支
git checkout <branch-name>
git pull origin <branch-name>
```

**场景B: 开始新功能开发**
```powershell
# 从 master 创建新分支
git checkout master
git pull origin master
git checkout -b feature/<feature-name>
```

**场景C: 修复bug**
```powershell
# 从 master 创建修复分支
git checkout master
git pull origin master
git checkout -b fix/<bug-description>
```

### 2.3 分支命名规范
- `feature/` - 新功能开发
- `fix/` - bug修复
- `refactor/` - 代码重构
- `docs/` - 文档更新

示例:
- `feature/kms-integration`
- `fix/csrf-403-error`
- `refactor/celery-worker-config`

### 2.4 验证分支状态
```powershell
# 确认当前分支
git branch --show-current

# 查看分支的上游关联
git branch -vv

# 检查工作区状态
git status
```

## 预期输出
- ✅ 已切换到正确的开发分支
- ✅ 分支命名符合规范
- ✅ 工作区状态干净

## 下一步
执行 `/3-project-status` 初步确认项目状态
