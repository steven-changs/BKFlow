---
name: git-project-profile
description: BKFlow 项目的 Git 结构、分支策略和提交规范
metadata:
  type: project
---

# BKFlow Git 项目画像

## 📊 基本信息

- **主分支**: master
- **当前开发分支**: feature/user-space-preference-new
- **Git 用户**: gys_stevenchangs_pmc
- **远程仓库**: origin

## 🌲 分支结构

### 主要分支
- **master** - 生产分支，受保护
- **develop** - (如果有) 开发集成分支

### 功能分支命名规范
- `feature/*` - 新功能开发
- `fix/*` - Bug 修复
- `ai/*` - AI 相关功能

**示例：**
- `feature/user-space-preference-new` - 用户空间偏好功能
- `fix/pre-release-existing-cache-table` - 修复缓存表问题
- `ai/package-app-code-compat` - AI 包应用代码兼容

## 📝 提交规范

### 提交消息格式
```
<type>: <description> [--story=<id>]

类型 (type):
- feat: 新功能
- fix: 修复
- docs: 文档
- style: 格式
- refactor: 重构
- test: 测试
- chore: 构建/工具
```

**示例（从历史提交）：**
```
feat: 实现用户空间收藏功能
feat: 实现用户空间偏好记忆功能
fix(release): 缓存表已存在时继续发布 --story=134223137
```

## 📁 项目结构关键路径

### 后端核心
```
bkflow/                          # 核心业务逻辑
├── space_user/                  # 用户空间相关
├── csrf_debug_middleware.py     # CSRF 调试中间件（本地）
└── custom_exception_handler.py  # 自定义异常处理（本地）

config/                          # 配置文件
├── dev.py                       # 开发配置（常冲突）
├── dev.py.bak                   # 配置备份（本地）
└── dev.py.bak2                  # 配置备份（本地）

local_settings.py                # 本地配置（不提交）
local_settings.py.bak            # 本地配置备份
```

### 前端
```
frontend/                        # Vue.js 前端
├── src/
├── package.json                 # 依赖配置（可能冲突）
└── package-lock.json
```

### 脚本和工具
```
scripts/                         # 启动脚本（本地，不提交）
├── start-*.ps1
├── test-*.ps1
└── stop-all.ps1

.claude/                         # Claude/Kiro 配置（本地）
├── memory/
├── skills/
└── mcp/
```

## ⚠️ 高频冲突文件

### 1. config/dev.py
**冲突原因：** 开发环境配置差异
**解决策略：** 
- 使用 `local_settings.py` 覆盖本地配置
- 冲突时保留远程版本，手动合并本地特定配置
- 参考 [[git-decision-tree#配置文件冲突]]

### 2. package.json / package-lock.json
**冲突原因：** 依赖版本更新
**解决策略：**
- 保留远程版本
- 重新运行 `npm install`
- 参考 [[git-decision-tree#依赖文件冲突]]

### 3. requirements.txt
**冲突原因：** Python 依赖更新
**解决策略：**
- 合并双方依赖
- 重新运行 `pip install -r requirements.txt`

## 🚫 不应提交的文件

### 配置和环境
- `local_settings.py` - 本地配置
- `*.bak`, `*.bak2` - 备份文件
- `.env` - 环境变量
- `*.pyc`, `__pycache__/` - Python 缓存
- `node_modules/` - Node 依赖

### 开发工具
- `.claude/` - Claude/Kiro 配置
- `scripts/` - 本地启动脚本
- `.vscode/` - VS Code 配置
- `.idea/` - PyCharm 配置

### 测试文件
- `test_*.py` (在根目录的临时测试)
- `开发进度.md` - 个人笔记

## 📋 工作流程

### 日常开发流程
```bash
# 1. 创建功能分支
git checkout -b feature/new-feature

# 2. 开发 + 提交
git add .
git commit -m "feat: 实现新功能"

# 3. 同步远程
git pull origin master --rebase
git push origin feature/new-feature

# 4. 创建 PR
# 使用 GitHub/GitLab UI 创建 Pull Request

# 5. 合并后删除分支
git checkout master
git pull
git branch -d feature/new-feature
```

### 紧急修复流程
```bash
# 1. 从 master 创建修复分支
git checkout master
git pull
git checkout -b fix/urgent-bug

# 2. 修复 + 提交
git add .
git commit -m "fix: 修复紧急 bug"

# 3. 推送
git push origin fix/urgent-bug

# 4. 创建 PR 并快速合并
```

## 🔍 常见问题诊断

### 问题 1: 文件丢失
**症状：** 之前存在的文件现在找不到了
**诊断流程：** 参考 [[git-decision-tree#文件丢失找回]]

### 问题 2: 代码冲突
**症状：** `git pull` 或 `git merge` 出现冲突
**诊断流程：** 参考 [[git-decision-tree#代码冲突]]

### 问题 3: 分支偏离
**症状：** 本地分支和远程分支历史不一致
**诊断流程：** 参考 [[git-decision-tree#分支偏离处理]]

### 问题 4: 误提交
**症状：** 提交了不该提交的文件或内容
**诊断流程：** 参考 [[git-decision-tree#提交管理]]

## 📊 项目统计

**最近提交（2026-10-09）：**
- `95cdcb1` - feat: 实现用户空间收藏功能
- `9f15386` - feat: 实现用户空间偏好记忆功能
- `81c33bb` - Merge PR #939
- `277e7bb` - fix(release): 缓存表已存在时继续发布

**当前未跟踪文件：**
- `.mcp.json`
- `bkflow/csrf_debug_middleware.py`
- `bkflow/custom_exception_handler.py`
- `config/dev.py.bak`, `config/dev.py.bak2`
- `local_settings.py.bak`
- `scripts/*.ps1` (启动脚本)
- `test_celery_*.py`
- `开发进度.md`

**修改但未提交：**
- `config/dev.py` (M)

## 🎯 Git 最佳实践

### 1. 提交前检查
```bash
git status              # 查看改动
git diff                # 查看详细改动
git diff --staged       # 查看暂存区改动
```

### 2. 保持分支整洁
```bash
# 定期同步 master
git checkout master
git pull

# 变基功能分支
git checkout feature/xxx
git rebase master
```

### 3. 提交粒度
- 一个提交只做一件事
- 提交信息清晰描述改动
- 避免大而全的提交

### 4. 备份习惯
```bash
# 重要操作前创建备份分支
git branch backup-$(date +%Y%m%d-%H%M)

# 或使用 stash
git stash save "备份：准备 merge master"
```

## 🔗 相关资源

- [[git-decision-tree]] - Git 问题诊断决策树
- [[git-conflict-resolution-log]] - 历史冲突解决记录
- [[bkflow-startup-guide]] - 项目启动指南

**Why:** Git 操作需要了解项目结构和规范，避免误操作和冲突。

**How to apply:** 
- 遇到 Git 问题时，先查看此文档了解项目规范
- 按照决策树进行问题诊断
- 记录新的冲突解决方案到日志
