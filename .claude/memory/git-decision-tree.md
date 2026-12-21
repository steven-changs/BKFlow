---
name: git-decision-tree
description: Git 问题诊断和处理的标准决策树
metadata:
  type: reference
---

# Git 问题诊断决策树

## 🔍 问题分类

### A. 文件丢失/找回

#### A1. 诊断阶段
```bash
# 1. 确认文件状态
git status
git ls-files | grep <文件名>

# 2. 检查是否在暂存区
git ls-files --stage | grep <文件名>

# 3. 检查最近提交
git log --all --full-history -- <文件路径>
```

#### A2. 找回策略
```
文件还在工作区？
├─ 是 → 文件被修改但未提交
│   └─ git diff <文件> 查看修改
│       ├─ 需要恢复 → git checkout -- <文件>
│       └─ 需要保留 → git add + commit
│
└─ 否 → 文件已删除
    ├─ 在暂存区？
    │   ├─ 是 → git restore --staged <文件>
    │   └─ 否 → 继续
    │
    ├─ 在最近提交？
    │   └─ git log --all -- <文件>
    │       ├─ 找到 → git checkout <commit-hash> -- <文件>
    │       └─ 未找到 → 搜索所有分支
    │
    └─ 搜索所有分支
        └─ git log --all --full-history -- <文件>
            ├─ 找到 → git show <commit>:<文件> > <文件>
            └─ 未找到 → 文件从未提交过（不可恢复）
```

---

### B. 代码冲突

#### B1. 冲突类型判断
```bash
# 查看冲突文件
git status
git diff --name-only --diff-filter=U

# 查看冲突详情
git diff <文件>
```

#### B2. 冲突处理策略
```
冲突类型？
├─ 配置文件冲突 (config/*, local_settings.py)
│   └─ 策略: 保留远程版本 + 手动合并本地特定配置
│       git checkout --theirs <文件>
│       # 手动添加本地配置项
│       git add <文件>
│
├─ 业务代码冲突 (bkflow/*, frontend/*)
│   └─ 策略: 三方合并
│       git mergetool
│       # 或手动编辑解决
│       git add <文件>
│
├─ 依赖文件冲突 (package.json, requirements.txt)
│   └─ 策略: 保留远程 + 重新安装
│       git checkout --theirs <文件>
│       npm install / pip install -r requirements.txt
│       git add <文件>
│
└─ 大量文件冲突 (>10个)
    └─ 策略: 中止合并 + 重新规划
        git merge --abort
        # 分析原因，选择 rebase 或创建新分支
```

---

### C. 分支管理

#### C1. 分支状态检查
```bash
# 查看所有分支
git branch -a

# 查看分支关系
git log --graph --oneline --all --decorate

# 查看当前分支与远程差异
git rev-list --left-right --count HEAD...origin/<branch>
```

#### C2. 分支偏离处理
```
分支状态？
├─ 本地领先远程
│   └─ git push
│
├─ 远程领先本地
│   └─ git pull --rebase
│
├─ 双向偏离（分叉）
│   ├─ 本地改动未提交？
│   │   ├─ 是 → git stash → pull → git stash pop
│   │   └─ 否 → 继续
│   │
│   └─ 选择合并策略
│       ├─ 保持线性历史 → git pull --rebase
│       └─ 保留合并记录 → git pull --no-rebase
│
└─ 分支完全不同
    └─ 检查是否选错分支
        git branch -vv
```

---

### D. 提交管理

#### D1. 提交前检查清单
```bash
# 1. 查看改动文件
git status

# 2. 查看详细改动
git diff

# 3. 确认分支正确
git branch

# 4. 检查提交历史
git log --oneline -5
```

#### D2. 提交规范
```
提交类型：
- feat: 新功能
- fix: 修复
- docs: 文档
- style: 格式
- refactor: 重构
- test: 测试
- chore: 构建/工具

格式：<type>: <description>

示例：
feat: 实现用户空间收藏功能
fix: 修复 Celery Worker 启动问题
```

---

## 🚨 紧急情况处理

### E1. 误提交敏感信息
```bash
# 1. 本地仓库（未推送）
git reset --soft HEAD~1
# 修改文件
git add .
git commit -m "xxx"

# 2. 已推送
git filter-branch --force --index-filter \
  "git rm --cached --ignore-unmatch <文件>" \
  --prune-empty --tag-name-filter cat -- --all
git push --force
```

### E2. 提交到错误分支
```bash
# 1. 记录提交 hash
git log --oneline -1

# 2. 切换到正确分支
git checkout <correct-branch>

# 3. Cherry-pick 提交
git cherry-pick <commit-hash>

# 4. 回到错误分支并撤销
git checkout <wrong-branch>
git reset --hard HEAD~1
```

### E3. 远程历史污染
```bash
# 1. 备份当前状态
git branch backup-$(date +%Y%m%d)

# 2. 回滚到安全点
git reset --hard <safe-commit-hash>

# 3. 强制推送（谨慎！）
git push --force-with-lease
```

---

## 📋 常用命令速查

### 查看历史
```bash
# 查看所有提交
git log --all --graph --oneline --decorate

# 查看文件历史
git log --follow -- <文件>

# 查看某次提交的改动
git show <commit-hash>

# 查看某个文件在某次提交的内容
git show <commit-hash>:<文件路径>
```

### 撤销操作
```bash
# 撤销工作区修改
git checkout -- <文件>

# 撤销暂存区
git restore --staged <文件>

# 撤销最近一次提交（保留改动）
git reset --soft HEAD~1

# 撤销最近一次提交（丢弃改动）
git reset --hard HEAD~1

# 撤销远程提交
git revert <commit-hash>
```

### 查找文件
```bash
# 在所有分支中查找文件
git log --all --full-history -- "**/filename*"

# 在所有提交中搜索内容
git log -S "搜索内容" --source --all

# 查找删除文件的提交
git log --diff-filter=D --summary | grep <文件名>
```

---

## 🎯 决策原则

1. **优先保护数据** - 不确定时先备份（创建分支或 stash）
2. **避免强制推送** - 除非完全理解后果
3. **保持提交原子性** - 一个提交只做一件事
4. **频繁同步远程** - 减少分支偏离
5. **记录解决方案** - 遇到新问题记录到 [[git-conflict-resolution-log]]

---

## 📚 相关资源

- [[git-project-profile]] - 项目 Git 配置和规范
- [[git-conflict-resolution-log]] - 历史冲突解决记录
