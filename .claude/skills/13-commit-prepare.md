---
skill: 13-commit-prepare
description: 准备提交代码并生成 commit message
---

# 13. 准备提交代码

## 技能目标
- 审查要提交的文件
- 生成规范的 commit message
- 与用户确认提交内容

## 执行步骤

### 13.1 检查提交内容

#### 查看所有变更
```powershell
# 查看状态
git status

# 查看详细差异
git diff

# 查看已暂存的差异
git diff --cached
```

#### 分类文件变更
```markdown
## 变更文件清单

### 新增文件
- `bkflow/<module>/xxx.py` - <说明>
- `frontend/src/views/xxx.vue` - <说明>

### 修改文件
- `bkflow/<module>/models.py` - <修改内容>
- `bkflow/<module>/views.py` - <修改内容>
- `config/dev.py` - <修改内容>

### 删除文件
- `test_xxx.py` - <删除原因>

### 数据库迁移
- `bkflow/<module>/migrations/0001_xxx.py` - <迁移说明>
```

### 13.2 选择要提交的文件

#### 分批暂存文件
```powershell
# 暂存特定文件
git add bkflow/<module>/models.py
git add bkflow/<module>/views.py

# 暂存整个目录
git add bkflow/<module>/

# 暂存所有变更(谨慎使用)
git add .

# 取消暂存
git reset HEAD <file>
```

#### 排除不应提交的文件
```powershell
# 检查是否有不应提交的文件
git status -u | Select-String -Pattern "\.pyc|__pycache__|\.log|local_settings\.py"

# 如果发现,添加到 .gitignore
Add-Content .gitignore "local_settings.py"
```

### 13.3 生成 Commit Message

#### Commit Message 规范

**格式**:
```
<type>(<scope>): <subject>

<body>

<footer>
```

**Type 类型**:
- `feat`: 新功能
- `fix`: Bug 修复
- `refactor`: 重构(不改变功能)
- `docs`: 文档更新
- `style`: 代码格式调整
- `test`: 测试相关
- `chore`: 构建/工具配置

**Scope 范围**:
- 模块名: `kms`, `space`, `template`, `task` 等
- 功能域: `auth`, `api`, `ui` 等

**Subject 主题**:
- 简洁描述(50字符内)
- 使用动词开头
- 不加句号

**Body 正文**(可选):
- 详细说明变更内容
- 说明为什么做这个变更
- 每行不超过72字符

**Footer 脚注**(可选):
- 关联 Issue: `#123`
- 破坏性变更: `BREAKING CHANGE: xxx`

#### Commit Message 模板

**示例1: 新功能**
```
feat(kms): 接入蓝鲸 KMS 敏感变量加密服务

- 实现 KMS SDK 集成
- 添加敏感变量加密/解密功能
- 支持本地开发环境 Mock 模式
- 添加配置项和环境变量支持

#962
```

**示例2: Bug 修复**
```
fix(csrf): 修复 CSRF 403 错误支持 PaaS 部署

- 调整 CSRF 配置适配 PaaS 环境
- 修复 CSRF_TRUSTED_ORIGINS 配置
- 添加环境变量动态配置支持

#965
```

**示例3: 重构**
```
refactor(celery): 优化 Celery Worker 启动配置

- 统一使用 gevent 池替代 eventlet
- 调整并发数为 100
- 修复队列配置
```

### 13.4 交互式确认

#### 准备确认清单
```markdown
# 提交前确认

## 变更概述
**功能**: <一句话描述>
**类型**: feat/fix/refactor
**影响范围**: <模块列表>

## 变更文件 (共 X 个)
- [ ] `file1.py` - <说明>
- [ ] `file2.py` - <说明>
- [ ] `file3.vue` - <说明>

## 提交信息
```
<生成的 commit message>
```

## 检查清单
- [ ] 所有测试通过
- [ ] 代码已格式化
- [ ] 无调试代码
- [ ] 无敏感信息
- [ ] migration 已测试(如有)

## 待确认问题
1. 是否需要修改 commit message?
2. 是否有文件需要排除?
3. 是否现在提交?
```

#### 向用户确认
```
我准备提交以下变更:

📝 Commit Message:
---
feat(xxx): <subject>

<body>
---

📁 变更文件 (共 X 个):
- bkflow/<module>/models.py
- bkflow/<module>/views.py
- ...

请确认:
1. commit message 是否合适?
2. 是否有需要排除的文件?
3. 是否立即提交?
```

### 13.5 保存提交信息

将生成的 commit message 保存到文件:
```powershell
# 保存 commit message
$commitMsg = @"
feat(xxx): <subject>

<body>

#<issue-number>
"@
$commitMsg | Out-File -FilePath ".git/COMMIT_EDITMSG" -Encoding utf8
```

### 13.6 预提交检查

#### 运行快速测试
```powershell
# 运行关键测试
python manage.py test bkflow.<module> --failfast

# 检查代码格式
flake8 bkflow/<module>/ --max-line-length=120

# 前端检查
cd frontend
npm run lint
cd ..
```

#### 检查敏感信息
```powershell
# 搜索可能的敏感信息
git diff --cached | Select-String -Pattern "password|secret|token|key" -Context 2
```

## 预期输出
- ✅ 提交文件列表已确认
- ✅ Commit message 已生成
- ✅ 用户已确认可以提交
- ✅ 预提交检查通过

## 下一步
执行 `/14-commit` 执行提交
