# /git — Git 智能管理

基于项目 Git 画像和决策树，提供智能化的 Git 操作和问题诊断。

参数：`[operation] [target]`

---

## 使用方法

```bash
/git [operation] [target]
```

## 可用操作

### 状态诊断
```bash
/git status              # 完整项目状态分析
/git check               # 检查潜在问题（未提交文件、分支偏离等）
```

### 文件找回
```bash
/git find <文件名>       # 在所有分支和历史中查找文件
/git recover <文件路径>  # 从历史中恢复文件
```

### 冲突处理
```bash
/git conflicts           # 分析当前冲突并给出解决建议
/git resolve <策略>      # 应用冲突解决策略
                         # 策略: ours | theirs | manual
```

### 分支管理
```bash
/git sync                # 同步远程分支（智能 pull/rebase）
/git clean               # 清理已合并的本地分支
/git branch <name>       # 创建规范的功能分支
```

### 提交管理
```bash
/git commit              # 交互式规范提交
/git uncommit            # 撤销最近一次提交（保留改动）
/git amend               # 修改最近一次提交
```

### 历史查询
```bash
/git log [文件]          # 查看提交历史（可选指定文件）
/git blame <文件>        # 查看文件每行的最后修改
/git diff [commit]       # 查看改动对比
```

---

## 实现逻辑

每个操作会：
1. **读取项目 Git 画像** - 了解分支规范、提交规范
2. **执行诊断** - 分析当前状态
3. **应用决策树** - 根据情况选择最佳方案
4. **记录经验** - 新的冲突解决方案记录到日志

### 核心流程

```
用户输入 /git <operation>
    ↓
读取 [[git-project-profile]]
    ↓
执行状态诊断
    ↓
应用 [[git-decision-tree]]
    ↓
执行 Git 命令
    ↓
记录到 [[git-conflict-resolution-log]] (如需要)
    ↓
返回结果和建议
```

---

## 示例场景

### 场景 1: 文件丢失
```bash
/git find user_preferences.py
```

**执行流程：**
1. 在工作区查找
2. 在暂存区查找
3. 在所有分支历史中查找
4. 显示找到的位置和恢复方法

**输出示例：**
```
🔍 查找文件: user_preferences.py

✅ 找到 2 个匹配:

1. 当前工作区
   路径: bkflow/space_user/user_preferences.py
   状态: 已修改 (M)

2. 历史提交
   提交: 9f15386
   消息: feat: 实现用户空间偏好记忆功能
   路径: bkflow/space_user/models/user_preferences.py
   
恢复命令:
git checkout 9f15386 -- bkflow/space_user/models/user_preferences.py
```

---

### 场景 2: 代码冲突
```bash
/git conflicts
```

**执行流程：**
1. 检测冲突文件
2. 分析冲突类型（配置/代码/依赖）
3. 根据决策树给出建议
4. 提供解决命令

**输出示例：**
```
⚠️ 检测到 2 个冲突文件:

1. config/dev.py
   类型: 配置文件冲突
   
   建议策略: 保留远程版本 + 本地配置用 local_settings.py
   
   解决命令:
   git checkout --theirs config/dev.py
   git add config/dev.py
   
   参考: [[git-project-profile#配置文件冲突]]

2. package.json
   类型: 依赖文件冲突
   
   建议策略: 保留远程版本 + 重新安装
   
   解决命令:
   git checkout --theirs package.json
   npm install
   git add package.json package-lock.json
   
   参考: [[git-decision-tree#依赖文件冲突]]
```

---

### 场景 3: 分支同步
```bash
/git sync
```

**执行流程：**
1. 检查当前分支
2. 检查本地和远程差异
3. 选择同步策略（pull/rebase）
4. 执行同步

**输出示例：**
```
🔄 同步分支: feature/user-space-preference-new

📊 状态分析:
- 本地领先: 2 commits
- 远程领先: 0 commits
- 工作区: 干净

✅ 建议操作: 推送到远程

执行命令:
git push origin feature/user-space-preference-new

是否执行? (输入 yes 确认)
```

---

### 场景 4: 规范提交
```bash
/git commit
```

**执行流程：**
1. 检查待提交文件
2. 检测敏感文件（.env, config等）
3. 引导填写规范提交信息
4. 执行提交

**输出示例：**
```
📝 准备提交

待提交文件 (3):
✅ bkflow/space_user/models.py
✅ bkflow/space_user/views.py
⚠️ config/dev.py - 配置文件，确认要提交吗?

请选择提交类型:
1. feat - 新功能
2. fix - 修复
3. docs - 文档
4. refactor - 重构

请输入描述 (一句话说明改动):
> 

参考格式: feat: 实现用户空间偏好记忆功能
```

---

## 依赖资源

### Memory 文档
- `[[git-project-profile]]` - 项目 Git 规范
- `[[git-decision-tree]]` - 问题诊断决策树
- `[[git-conflict-resolution-log]]` - 历史解决方案

### Git 命令
- `git status`, `git log`, `git diff`
- `git checkout`, `git reset`, `git revert`
- `git branch`, `git merge`, `git rebase`

---

## 注意事项

1. **危险操作会确认** - `git reset --hard`, `git push --force` 等会要求确认
2. **自动备份** - 重要操作前自动创建备份分支
3. **记录经验** - 新的冲突解决会记录到日志
4. **遵循规范** - 所有操作遵循 [[git-project-profile]] 中的规范

---

## 高级功能

### 智能分析
- 检测未提交的敏感文件
- 识别大文件提交
- 检查提交信息规范性
- 分析分支健康度

### 自动化
- 自动选择最佳合并策略
- 自动清理已合并分支
- 自动格式化提交信息

### 学习能力
- 记录用户的冲突解决偏好
- 记录项目特定的解决模式
- 积累项目 Git 经验库

---

## 实现要点

### 状态读取
```python
# 读取项目规范
profile = read_memory("git-project-profile")
decision_tree = read_memory("git-decision-tree")

# 读取当前状态
status = git("status --porcelain")
branch = git("branch --show-current")
remote_diff = git("rev-list --left-right --count HEAD...origin/master")
```

### 决策逻辑
```python
# 根据决策树选择策略
if conflict_type == "config":
    strategy = decision_tree["config_conflict_strategy"]
elif conflict_type == "dependency":
    strategy = decision_tree["dependency_conflict_strategy"]
else:
    strategy = "manual"
```

### 经验记录
```python
# 记录新的解决方案
if is_new_conflict:
    append_to_memory("git-conflict-resolution-log", {
        "date": today,
        "type": conflict_type,
        "files": conflict_files,
        "solution": solution_used
    })
```

---

## 参考

- Git 官方文档: https://git-scm.com/doc
- Pro Git 中文版: https://git-scm.com/book/zh/v2
