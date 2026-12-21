---
name: git-conflict-resolution-log
description: BKFlow 项目历史 Git 冲突和解决方案记录
metadata:
  type: feedback
---

# Git 冲突解决日志

> 本文档记录 BKFlow 项目中遇到的 Git 冲突和解决方案，为未来遇到类似问题提供参考。

## 📋 日志格式

每条记录包含：
- **日期**
- **冲突类型**
- **涉及文件**
- **冲突原因**
- **解决方案**
- **经验教训**

---

## 2026-10-09: 配置文件管理规范

**冲突类型:** 配置文件管理

**涉及文件:**
- `config/dev.py`
- `local_settings.py`

**问题描述:**
- `config/dev.py` 被标记为已修改 (M)，但包含本地开发配置
- 本地配置不应提交，但 `config/dev.py` 在版本控制中

**解决方案:**
1. 使用 `local_settings.py` 覆盖本地特定配置
2. `config/dev.py` 保持默认配置（提交版本）
3. 创建 `.bak` 备份文件记录本地修改

**经验教训:**
- 配置文件应该有"默认版本"（提交）和"本地覆盖"（不提交）两层
- 本地修改通过 `local_settings.py` 覆盖，不直接修改 `config/dev.py`
- [[git-project-profile#不应提交的文件]]

---

## 待补充：实际冲突案例

### 案例模板

**日期:** YYYY-MM-DD

**冲突类型:** [配置冲突 / 代码冲突 / 依赖冲突 / 其他]

**涉及文件:**
- 文件路径 1
- 文件路径 2

**冲突原因:**
简要描述为什么发生冲突

**解决方案:**
```bash
# 实际执行的命令
git xxx
```

**解决思路:**
详细说明如何分析和解决

**经验教训:**
- 学到了什么
- 如何预防类似问题
- 相关链接: [[相关文档]]

---

## 🎯 常见冲突模式

### 模式 1: 配置文件反复冲突
**特征:** `config/dev.py` 每次 pull 都冲突

**根本原因:** 本地配置和远程配置不同

**永久解决方案:**
1. 将本地配置移到 `local_settings.py`
2. 将 `config/dev.py` 重置为远程版本
3. 使用 `git update-index --skip-worktree config/dev.py` 忽略本地修改

**参考:** [[git-project-profile#配置和环境]]

---

### 模式 2: 依赖文件冲突
**特征:** `package.json` 或 `requirements.txt` 冲突

**根本原因:** 不同分支安装了不同依赖

**解决方案:**
```bash
# 保留远程版本
git checkout --theirs package.json

# 重新安装依赖
npm install

# 提交解决
git add package.json package-lock.json
git commit -m "chore: 解决依赖冲突"
```

**参考:** [[git-decision-tree#依赖文件冲突]]

---

### 模式 3: 误提交文件
**特征:** 提交了 `scripts/*.ps1` 或 `.claude/*`

**解决方案:**
```bash
# 从暂存区移除
git reset HEAD scripts/

# 添加到 .gitignore
echo "scripts/*.ps1" >> .gitignore
git add .gitignore
git commit -m "chore: 添加 scripts 到 .gitignore"
```

**预防:** 检查 `.gitignore` 是否完整

---

## 🔍 诊断工具

### 快速诊断冲突
```bash
# 查看冲突文件
git status
git diff --name-only --diff-filter=U

# 查看冲突详情
git diff <文件>

# 查看三方对比
git show :1:<文件>  # 共同祖先
git show :2:<文件>  # 本地版本 (ours)
git show :3:<文件>  # 远程版本 (theirs)
```

### 查找文件历史
```bash
# 查看文件在哪些提交中被修改
git log --all -- <文件>

# 查看文件在哪个分支
git branch --contains <commit-hash>

# 查看文件被删除的提交
git log --diff-filter=D --summary | grep <文件>
```

---

## 📚 相关资源

- [[git-project-profile]] - 项目 Git 规范和结构
- [[git-decision-tree]] - Git 问题诊断决策树

**Why:** 记录冲突解决过程，积累项目特定的 Git 经验。

**How to apply:**
- 每次遇到新的冲突，解决后记录到此文档
- 遇到类似冲突时，先查看此文档是否有记录
- 定期回顾，总结通用解决模式
