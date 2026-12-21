# .github 目录使用指南

## 目录概述

`.github/` 目录是 **GitHub 仓库配置目录**，包含 GitHub Actions 工作流、CI/CD 脚本、发布配置等。

**核心功能**：
- 自动化代码审查（AI Code Review）
- 代码质量检查（Linting、Formatting）
- 自动化测试（Unit Tests）
- 提交信息规范检查（Commitlint）
- 发布配置（Release）

## 目录结构

```
.github/
├── workflows/                      # GitHub Actions 工作流定义
│   ├── code_review.yml            # AI 代码审查（核心）
│   ├── commitlint.yml             # 提交信息规范检查
│   ├── eslint.yml                 # 前端代码检查
│   ├── flake8_and_black.yml       # Python 代码检查和格式化
│   └── unittest.yml               # 单元测试
│
├── scripts/                       # CI/CD 辅助脚本
│   ├── ai_review.py              # AI 审查主脚本
│   ├── ai_review_report.py       # AI 审查报告生成
│   ├── test_ai_review.py         # AI 审查脚本测试
│   └── test_ai_review_report.py  # 报告生成测试
│
└── release.yml                    # GitHub Release 配置
```

## 各子目录和文件详解

### 1. workflows/ — GitHub Actions 工作流

#### code_review.yml — AI 代码审查（核心工作流）

**触发条件**：
- PR 打开、同步、重新打开、标记为 ready for review
- 审查脚本或配置文件变更时（用于自测）

**工作流程**：

```
┌─────────────────────────────────────────────────────┐
│ PR 事件触发（pull_request_target）                   │
└────────────────┬────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────────┐
│ Job 1: validate（自测）                              │
│ - 在 pull_request 事件时运行                         │
│ - 无需模型凭据，验证脚本可用性                        │
└────────────────┬────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────────┐
│ Job 2: review（核心审查）                            │
│ ├─ Step 1: 检查目标分支是否已接入审查系统            │
│ │   - 检查 .github/scripts/ai_review.py             │
│ │   - 检查 .ai/review/knowledge.md                  │
│ │   - 检查 .ai/review/rules.md                      │
│ │                                                    │
│ ├─ Step 2: 权限检查和源码快照准备                    │
│ │   - 检查 PR 作者权限                              │
│ │   - 准备待审查的代码快照                           │
│ │                                                    │
│ ├─ Step 3: 安装 CodeBuddy CLI                       │
│ │   - npm install @tencent-ai/codebuddy-code@2.147.0│
│ │                                                    │
│ ├─ Step 4: 执行模型审查                              │
│ │   - 使用 deepseek-v4-pro-ioa 模型                 │
│ │   - 根据 .ai/review/rules.md 审查代码             │
│ │   - 生成 review.json 结果文件                      │
│ │                                                    │
│ └─ Step 5: 上传审查结果 artifact                     │
└────────────────┬────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────────┐
│ Job 3: publish（发布结果）                           │
│ ├─ Step 1: 下载审查结果 artifact                     │
│ ├─ Step 2: 生成审查历史状态文件                      │
│ ├─ Step 3: 发布审查评论到 PR                         │
│ └─ Step 4: 发布复核回复（如有历史对比）              │
└────────────────┬────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────────┐
│ Job 4: report（状态总结）                            │
│ - 生成可读的审查状态摘要                             │
│ - 显示在 GitHub Actions Summary 页面                │
└─────────────────────────────────────────────────────┘
```

**关键配置**：

```yaml
env:
  AI_REVIEW_MODEL: deepseek-v4-pro-ioa  # 使用的 AI 模型

permissions:
  contents: read          # 读取代码
  pull-requests: write    # 写入 PR 评论（仅 publish job）
```

**安全机制**：

1. **pull_request_target 事件**：审查脚本来自目标分支（已审查），而非 PR 分支（未审查）
2. **权限最小化**：不同 job 有不同的权限范围
3. **credential 隔离**：模型 API Key 仅在 review job 中可用
4. **代码注入防护**：report job 不插值 PR 内容到代码中

**审查结果示例**：

PR 评论格式：
```markdown
## 🔎 AI 代码审查报告

### 📋 审查概览
- **模型**：deepseek-v4-pro-ioa
- **审查时间**：2024-01-15 10:30:00
- **变更文件**：5 个

### ⚠️ 发现的问题

#### 1. 潜在的 N+1 查询问题
**文件**：bkflow/task/viewsets.py:45
**严重性**：中等
**描述**：在 TaskViewSet.list() 中循环调用 task.space 会触发 N+1 查询
**建议**：使用 select_related('space') 优化

#### 2. 缺少异常处理
**文件**：bkflow/plugin/loader.py:78
**严重性**：高
**描述**：plugin_class() 调用未捕获可能的 ImportError
**建议**：添加 try-except 并记录日志

### ✅ 审查通过的方面
- 代码符合 Black 格式化规范
- 测试覆盖率充足
- 无明显安全问题

---
💡 本报告由 AI 生成，仅供参考，最终决策由人工审查确定
```

**Claude Code 使用场景**：
- 通常不直接调用此工作流（GitHub 自动触发）
- 但可以参考审查规则来预审代码：
  ```bash
  Read .ai/review/rules.md
  ```

#### commitlint.yml — 提交信息规范检查

**触发条件**：
- PR 打开或同步
- 推送到主分支

**检查规则**：
- 提交信息格式：`type(scope): description #issue`
- 合法类型：feat, fix, refactor, docs, test, chore, style, perf
- scope 必须是有意义的模块名
- description 不超过 72 字符

**失败示例**：
```
❌ add new feature
   → 缺少 type 和 scope

❌ feature: add plugin loader
   → type 应为 feat，不是 feature

✅ feat(plugin): add dynamic plugin loader #123
```

**Claude Code 使用场景**：
```bash
# 提交前检查格式
Read .ai/rules/git-commit-convention.mdc

# 正确的提交
git commit -m "feat(plugin): 新增插件动态加载机制 #123"
```

#### eslint.yml — 前端代码检查

**触发条件**：
- PR 变更了前端代码（`frontend/**/*.js`, `*.vue` 等）

**检查内容**：
- JavaScript 语法错误
- Vue 组件规范
- 未使用的变量
- 代码风格问题

**配置文件**：`frontend/.eslintrc.js`

**Claude Code 使用场景**：
```bash
# 本地运行 ESLint
cd frontend
npm run lint

# 自动修复部分问题
npm run lint -- --fix
```

#### flake8_and_black.yml — Python 代码检查和格式化

**触发条件**：
- PR 变更了 Python 代码（`*.py`）

**检查内容**：

1. **Black 格式化检查**
   - line-length = 120
   - 检查代码是否已格式化

2. **Flake8 Lint 检查**
   - max-line-length = 120
   - max-complexity = 12
   - 忽略：C901, W503, F405, E203

**失败示例**：
```
❌ bkflow/task/models.py:45:121: E501 line too long (125 > 120 characters)
❌ bkflow/plugin/loader.py:78:1: C901 'load_plugin' is too complex (15)
```

**Claude Code 使用场景**：
```bash
# 本地格式化代码
black bkflow/ --line-length 120

# 本地运行 Flake8
flake8 bkflow/ --max-line-length 120 --max-complexity 12
```

#### unittest.yml — 单元测试

**触发条件**：
- PR 变更了代码或测试文件

**测试内容**：
- 运行所有 pytest 测试
- 检查测试覆盖率
- 失败时显示错误详情

**测试环境**：
- Python 3.11
- PostgreSQL / MySQL（根据配置）
- Redis

**Claude Code 使用场景**：
```bash
# 本地运行测试
pytest tests/

# 运行特定测试文件
pytest tests/test_task_viewset.py

# 查看覆盖率
pytest --cov=bkflow tests/
```

### 2. scripts/ — CI/CD 辅助脚本

#### ai_review.py — AI 审查主脚本

**功能**：
- 准备审查输入（源码快照、元数据）
- 调用 CodeBuddy CLI 执行审查
- 校验审查结果（结构、证据完整性）
- 发布审查评论到 PR

**命令**：
```bash
# 准备审查输入
python3 .github/scripts/ai_review.py prepare --work-dir /tmp/review

# 执行审查
python3 .github/scripts/ai_review.py review --work-dir /tmp/review

# 发布结果
python3 .github/scripts/ai_review.py publish --work-dir /tmp/review
```

**Claude Code 不直接调用此脚本**（由 GitHub Actions 调用）

#### ai_review_report.py — AI 审查报告生成

**功能**：
- 解析 review.json
- 生成可读的 Markdown 报告
- 格式化审查发现的问题

**测试脚本**：
- `test_ai_review.py` — 测试审查逻辑
- `test_ai_review_report.py` — 测试报告生成

### 3. release.yml — GitHub Release 配置

**功能**：定义 GitHub Release 的分类规则

**配置示例**：
```yaml
changelog:
  categories:
    - title: 🚀 新功能
      labels: [feature, enhancement]
    - title: 🐛 Bug 修复
      labels: [bug, fix]
    - title: 📝 文档
      labels: [documentation]
    - title: 🔧 其他变更
      labels: ['*']
```

**Claude Code 使用场景**：
```bash
# 发布新版本时，GitHub 会根据此配置生成 Release Notes
# 开发者通常不需要手动操作
```

## 工作流触发机制

### 事件类型

| 工作流 | 触发事件 | 触发条件 |
|--------|---------|---------|
| code_review.yml | pull_request_target | PR 打开/同步/ready for review |
| commitlint.yml | pull_request, push | PR 或推送到主分支 |
| eslint.yml | pull_request | 前端代码变更 |
| flake8_and_black.yml | pull_request | Python 代码变更 |
| unittest.yml | pull_request | 代码或测试文件变更 |

### 并发控制

```yaml
concurrency:
  group: ai-review-${{ github.event.pull_request.number }}
  cancel-in-progress: true  # 新推送取消旧审查
```

**含义**：同一 PR 的多次推送，只有最新的审查会运行，旧的自动取消。

### 权限模型

| Job | contents | actions | pull-requests |
|-----|----------|---------|---------------|
| validate | read | - | - |
| review | read | read | - |
| publish | read | - | write |
| report | - | - | - |

**设计原则**：最小权限 + 职责分离

## Claude Code 如何应用

### 1. 开发前准备

```bash
# 确保本地代码符合 CI 检查标准

# Python 格式化
black bkflow/ --line-length 120

# Python Lint
flake8 bkflow/ --max-line-length 120

# 前端 Lint
cd frontend && npm run lint
```

### 2. 提交代码

```bash
# 遵守提交信息规范（避免 commitlint 失败）
Read .ai/rules/git-commit-convention.mdc

# 提交
git commit -m "feat(plugin): 新增插件加载机制 #123"

# 推送
git push origin feature/plugin-loader
```

### 3. 创建 PR

```bash
# 使用 GitHub CLI 创建 PR
gh pr create --title "新增插件加载机制" --body "..." --base master

# 或手动在 GitHub 网页创建
```

### 4. 等待 CI 检查

PR 创建后，GitHub Actions 会自动运行：
1. **commitlint** — 检查提交信息（~10 秒）
2. **flake8_and_black** — 检查 Python 代码（~1 分钟）
3. **eslint** — 检查前端代码（~1 分钟）
4. **unittest** — 运行单元测试（~3-5 分钟）
5. **code_review** — AI 代码审查（~5-10 分钟）

### 5. 处理 CI 失败

**Commitlint 失败**：
```bash
# 修改最后一次提交信息
git commit --amend -m "feat(plugin): 新增插件加载机制 #123"

# 强制推送
git push --force-with-lease
```

**Flake8 失败**：
```bash
# 查看错误详情（在 GitHub Actions 日志中）
# 修复代码后重新推送
git add .
git commit -m "fix(plugin): 修复代码格式问题"
git push
```

**测试失败**：
```bash
# 本地运行测试定位问题
pytest tests/test_plugin_loader.py -v

# 修复后重新推送
git add .
git commit -m "test(plugin): 修复插件加载器测试"
git push
```

**AI 审查发现问题**：
```bash
# 查看 PR 评论中的审查报告
# 评估是否需要修复（AI 建议仅供参考）
# 如需修复，修改代码后重新推送
```

## 开发测试中如何应用

### 本地模拟 CI 检查

在提交代码前，本地运行 CI 检查，避免 CI 失败：

```powershell
# 1. Python 格式化检查
black --check bkflow/ --line-length 120

# 2. Python Lint
flake8 bkflow/ --max-line-length 120 --max-complexity 12

# 3. 前端 Lint
cd frontend
npm run lint

# 4. 运行测试
cd ..
pytest tests/

# 5. 检查提交信息格式（手动检查）
# feat(scope): description #issue
```

### 自动化脚本

可以创建一个 pre-push 脚本：

```powershell
# scripts/pre-push-check.ps1

Write-Host "运行 pre-push 检查..." -ForegroundColor Cyan

# Python 格式化
Write-Host "1. 检查 Python 代码格式..." -ForegroundColor Yellow
black --check bkflow/ --line-length 120
if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Black 格式检查失败，请运行: black bkflow/" -ForegroundColor Red
    exit 1
}

# Flake8
Write-Host "2. 运行 Flake8..." -ForegroundColor Yellow
flake8 bkflow/ --max-line-length 120 --max-complexity 12
if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Flake8 检查失败" -ForegroundColor Red
    exit 1
}

# 测试
Write-Host "3. 运行单元测试..." -ForegroundColor Yellow
pytest tests/
if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ 测试失败" -ForegroundColor Red
    exit 1
}

Write-Host "✅ 所有检查通过，可以推送" -ForegroundColor Green
```

使用方法：
```powershell
# 推送前运行
.\scripts\pre-push-check.ps1

# 通过后再推送
git push
```

### 查看 CI 日志

```bash
# 使用 GitHub CLI 查看 CI 状态
gh pr checks

# 查看特定工作流的日志
gh run view <run-id> --log

# 查看失败的 job
gh run view <run-id> --log-failed
```

## 维护和更新

### 更新 AI 审查模型

编辑 `.github/workflows/code_review.yml`：
```yaml
env:
  AI_REVIEW_MODEL: deepseek-v4-pro-ioa  # 修改为新模型
```

### 更新审查规则

编辑 `.ai/review/rules.md`，规则会在下次 PR 时自动生效。

### 更新 Linting 配置

**Python**：编辑 `pyproject.toml` 或 `setup.cfg`
**前端**：编辑 `frontend/.eslintrc.js`

### 添加新的工作流

```bash
# 创建新工作流文件
Write .github/workflows/new-workflow.yml
```

工作流模板：
```yaml
name: New Workflow

on:
  pull_request:
    paths:
      - 'path/to/watch/**'

jobs:
  job-name:
    runs-on: ubuntu-24.04
    timeout-minutes: 10
    steps:
      - uses: actions/checkout@v4
      - name: Run checks
        run: |
          # 检查命令
```

## 最佳实践

1. **本地优先**：推送前在本地运行所有检查，避免 CI 失败
2. **小步提交**：小的、增量的提交更容易通过 CI
3. **关注 AI 审查**：AI 建议虽非强制，但通常能发现潜在问题
4. **及时修复**：CI 失败后尽快修复，避免阻塞其他 PR
5. **保护主分支**：主分支应设置保护规则，要求所有 CI 通过才能合并

## 故障排查

### AI 审查失败

**症状**：code_review workflow 失败

**排查步骤**：
1. 查看 review job 的日志
2. 检查是否是模型超时（timeout: 900s）
3. 检查 API Key 是否有效
4. 查看是否是审查结果校验失败

**解决方案**：
- 超时：简化 PR，减少变更文件数量
- API Key：联系管理员更新 Secret
- 校验失败：检查 `.ai/review/rules.md` 是否格式正确

### 测试失败

**症状**：unittest workflow 失败

**排查步骤**：
1. 查看失败的测试用例
2. 本地运行相同的测试
3. 检查是否是环境差异（数据库、依赖版本）

**解决方案**：
```bash
# 本地复现
pytest tests/test_xxx.py::test_method -v

# 修复后重新推送
```

### Lint 失败

**症状**：flake8_and_black 或 eslint workflow 失败

**解决方案**：
```bash
# Python
black bkflow/
flake8 bkflow/ --max-line-length 120

# 前端
cd frontend && npm run lint -- --fix

# 提交修复
git add .
git commit -m "style: 修复代码格式问题"
git push
```

## 相关资源

- `.ai/review/rules.md` — AI 代码审查规则
- `.ai/rules/git-commit-convention.mdc` — 提交信息规范
- `.ai/rules/bkflow-coding-convention.mdc` — 编码规范
- GitHub Actions 文档：https://docs.github.com/actions

## 总结

`.github/` 目录是 BKFlow 项目的 **自动化质量保障系统**：

- **code_review.yml** — AI 智能审查，发现潜在问题
- **commitlint.yml** — 规范提交信息，便于追溯
- **flake8_and_black.yml** — 强制代码风格，提高可读性
- **eslint.yml** — 检查前端代码质量
- **unittest.yml** — 确保功能正确性

通过这些工作流，BKFlow 项目在每个 PR 合并前都经过了多重检查，确保代码质量和稳定性。

开发者应在本地提前运行相同的检查，避免 CI 失败，提高开发效率。
