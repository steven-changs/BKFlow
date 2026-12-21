# BKFlow 工具目录使用指南

## 📚 文档概览

本目录包含 BKFlow 项目中四个重要工具目录的完整使用指南：

| 目录 | 核心用途 | 主要用户 | 文档链接 |
|------|---------|---------|---------|
| `.ai/` | AI 辅助开发知识库 | AI 助手、开发者 | [查看文档](./ai-directory-guide.md) |
| `.cursor/` | Cursor IDE 权限配置 | Cursor 用户 | [查看文档](./cursor-directory-guide.md) |
| `.github/` | GitHub Actions CI/CD | 全体开发者 | [查看文档](./github-directory-guide.md) |
| `bin/` | 生产部署脚本 | 运维、部署系统 | [查看文档](./bin-directory-guide.md) |

## 🎯 快速导航

### 我是 AI 助手（Claude Code / Cursor）

**首先阅读**：[.ai 目录指南](./ai-directory-guide.md)

**关键信息**：
- 📖 `.ai/docs/` — 项目架构、设计文档、业务知识
- 📏 `.ai/rules/` — 编码规范、Git 工作流、审查标准
- 🤖 `.ai/skills/` — 可执行的自动化工作流（TAPD 同步、API 文档同步等）
- 🔍 `.ai/review/` — 代码审查规则和知识

**工作流程**：
1. 会话初始化时加载 `.ai/rules/*.mdc` 中 `alwaysApply: true` 的规范
2. 开发新功能前查阅 `.ai/docs/specs/` 相关设计文档
3. 提交代码时遵守 `.ai/rules/git-commit-convention.mdc`
4. 执行重复性任务时调用 `.ai/skills/` 中的技能

### 我是使用 Cursor IDE 的开发者

**首先阅读**：[.cursor 目录指南](./cursor-directory-guide.md)

**关键信息**：
- 🔒 `.cursor/.cli.json` — 权限配置，控制 AI 可执行的操作
- 当前配置禁止：`git push`、`gh pr create`、`Write(**)`（所有文件写入）

**建议配置**：
- 熟悉项目前期：保持严格模式（当前配置）
- 熟悉项目后：可放宽 `Write(**)`，但保留 Git 相关限制

**配合使用**：
- `.ai/rules/bkflow-coding-convention.mdc` — 确保 AI 生成的代码符合规范
- `.ai/docs/` — 让 AI 理解项目架构和设计

### 我是开发者（准备提交 PR）

**首先阅读**：[.github 目录指南](./github-directory-guide.md)

**关键信息**：
- ✅ PR 会触发 5 个自动检查（commitlint、flake8、eslint、unittest、code_review）
- 📋 AI 代码审查会根据 `.ai/review/rules.md` 检查代码

**本地预检清单**：
```bash
# 1. Python 格式化
black bkflow/ --line-length 120

# 2. Python Lint
flake8 bkflow/ --max-line-length 120 --max-complexity 12

# 3. 前端 Lint（如有前端改动）
cd frontend && npm run lint

# 4. 运行测试
pytest tests/

# 5. 检查提交信息格式
# 格式：feat(scope): description #issue
```

**避免 CI 失败**：推送前在本地运行以上检查。

### 我是运维人员（部署到生产）

**首先阅读**：[bin 目录指南](./bin-directory-guide.md)

**关键信息**：
- 🚀 `bin/pre_release.sh` — 发布前自动执行（数据库迁移、配置同步）
- 🌐 `bin/start_web.sh` — 启动 Gunicorn Web 服务

**部署流程**（蓝鲸 PaaS 自动执行）：
1. 构建应用镜像
2. 执行 `bin/pre_release.sh`（初始化）
3. 执行 `bin/start_web.sh`（启动服务）
4. 健康检查，发布完成

**故障排查**：查看文档中的"故障排查"章节。

## 📖 详细文档索引

### [.ai 目录使用指南](./ai-directory-guide.md)

**章节结构**：
1. **目录概述** — AI 知识库的核心理念
2. **目录结构** — 完整的目录树和文件清单
3. **各子目录详解**
   - `docs/` — 架构文档、设计规范、知识库
   - `rules/` — 编码规范、Git 工作流、审查标准
   - `skills/` — 自动化技能（TAPD 同步、API 文档生成等）
   - `review/` — 代码审查配置
4. **Claude Code 如何应用** — 初始化、开发、审查流程
5. **开发测试中如何应用** — 环境搭建、编写测试、提交代码
6. **维护和更新** — 更新文档、新增规范、新增技能
7. **最佳实践** — 文档先行、规范遵守、知识沉淀

**关键概念**：
- **docs 告诉 AI "是什么"** — 架构、设计、领域知识
- **rules 告诉 AI "怎么做"** — 编码规范、工作流程
- **skills 告诉 AI "自动化什么"** — 可执行的工作流程

**重要文件**：
- `.ai/docs/README.md` — 文档索引（务必先读）
- `.ai/rules/bkflow-coding-convention.mdc` — 编码规范（`alwaysApply: true`）
- `.ai/rules/git-commit-convention.mdc` — 提交信息规范

### [.cursor 目录使用指南](./cursor-directory-guide.md)

**章节结构**：
1. **目录概述** — Cursor IDE 配置目录
2. **目录结构** — `.cursor/.cli.json`
3. **文件详解** — 权限配置的各个字段
4. **Cursor IDE 如何使用此配置** — 工作原理、交互场景
5. **Claude Code 与 Cursor 的区别** — 对比分析
6. **开发中的应用** — 安全使用、配合规范、TDD、重构
7. **开发测试中如何应用** — 初始化、编码、审查、提交
8. **维护和更新** — 调整权限、版本管理、团队协作
9. **最佳实践** — 权限最小化、渐进式信任、人工检查

**当前权限配置**：
```json
{
  "permissions": {
    "deny": [
      "Shell(git push)",          // 禁止推送
      "Shell(gh pr create)",      // 禁止创建 PR
      "Write(**)"                 // 禁止写入所有文件
    ]
  }
}
```

**配置权衡**：
- ✅ 安全性高 — 防止意外修改和推送
- ❌ 效率较低 — 每次写文件都需手动确认

**可选配置**：移除 `Write(**)`，提高效率（适合熟悉项目后）

### [.github 目录使用指南](./github-directory-guide.md)

**章节结构**：
1. **目录概述** — GitHub Actions CI/CD 配置
2. **目录结构** — workflows、scripts、release.yml
3. **各子目录和文件详解**
   - `workflows/` — 5 个自动化工作流
   - `scripts/` — CI/CD 辅助脚本
   - `release.yml` — Release Notes 配置
4. **工作流触发机制** — 事件类型、并发控制、权限模型
5. **Claude Code 如何应用** — 开发、提交、创建 PR、处理失败
6. **开发测试中如何应用** — 本地模拟、自动化脚本、查看日志
7. **维护和更新** — 更新模型、规则、配置、添加工作流
8. **最佳实践** — 本地优先、小步提交、及时修复
9. **故障排查** — AI 审查失败、测试失败、Lint 失败

**5 个自动化工作流**：

| 工作流 | 检查内容 | 预计耗时 |
|--------|---------|---------|
| `code_review.yml` | AI 智能代码审查 | 5-10 分钟 |
| `commitlint.yml` | 提交信息格式 | ~10 秒 |
| `flake8_and_black.yml` | Python 代码格式和质量 | ~1 分钟 |
| `eslint.yml` | 前端代码质量 | ~1 分钟 |
| `unittest.yml` | 单元测试 | 3-5 分钟 |

**AI 代码审查工作流**：
- 使用 **deepseek-v4-pro-ioa** 模型
- 根据 `.ai/review/rules.md` 审查代码
- 结果发布到 PR 评论
- 安全机制：pull_request_target、权限最小化、credential 隔离

### [bin 目录使用指南](./bin-directory-guide.md)

**章节结构**：
1. **目录概述** — 生产部署脚本集合
2. **目录结构** — pre_release.sh、start_web.sh
3. **脚本详解**
   - `pre_release.sh` — 发布前初始化（6 个步骤）
   - `start_web.sh` — 启动 Gunicorn Web 服务
4. **脚本使用场景** — 本地开发、生产部署、容器化、CI/CD
5. **脚本维护和扩展** — 添加步骤、调整配置、健康检查
6. **与项目其他脚本的关系** — bin/ vs scripts/
7. **故障排查** — pre_release 失败、start_web 失败、内存不足
8. **最佳实践** — 幂等性、错误处理、日志输出

**pre_release.sh 执行步骤**：

| 步骤 | 命令 | 是否必需 | 说明 |
|------|------|---------|------|
| 1 | `python manage.py migrate` | ✅ 必需 | 数据库迁移 |
| 2 | `python manage.py createcachetable` | ✅ 必需（幂等） | 创建缓存表 |
| 3 | `python manage.py update_component_models` | ✅ 必需 | 更新组件模型 |
| 4 | `python manage.py update_variable_models` | ✅ 必需 | 更新变量模型 |
| 5 | `python manage.py sync_superuser` | ✅ 必需 | 同步超级管理员 |
| 6 | `python manage.py sync_saas_apigw` | ✅ 必需（仅 default 模块） | 同步 API 网关 |
| 7 | `python manage.py sync_default_module` | ✅ 必需（仅 default 模块） | 同步默认模块 |
| 8 | `python manage.py register_bkflow_to_bknotice` | ⚠️ 可选 | 注册通知中心 |
| 9 | `python manage.py sync_webhook_events` | ⚠️ 可选 | 同步 Webhook |

**start_web.sh Gunicorn 配置**：
- Workers: 4（建议 2×CPU核心数 + 1）
- Worker Class: gevent（适合 I/O 密集型）
- Timeout: 120 秒
- 监听: 0.0.0.0:8000

## 🔄 四个目录的协作关系

### 开发流程中的协作

```
┌──────────────────────────────────────────────────────────────┐
│ 开发流程：从本地开发到生产部署                                  │
└──────────────────────────────────────────────────────────────┘

1. 本地开发（开发者 + AI 助手）
   ┌─────────────────────────────────────────────┐
   │ AI 助手（Claude Code/Cursor）               │
   │ - 读取 .ai/docs/ 理解架构                    │
   │ - 遵守 .ai/rules/ 编码规范                   │
   │ - 调用 .ai/skills/ 自动化任务                │
   │                                              │
   │ Cursor IDE                                   │
   │ - 受 .cursor/.cli.json 权限控制              │
   │ - AI 生成代码需手动确认                      │
   └─────────────────────────────────────────────┘
                        ↓
2. 提交代码（Git）
   ┌─────────────────────────────────────────────┐
   │ 提交前本地检查                               │
   │ - Black, Flake8（Python）                   │
   │ - ESLint（前端）                            │
   │ - pytest（测试）                            │
   │ - 提交信息格式检查                           │
   └─────────────────────────────────────────────┘
                        ↓
3. 创建 PR（GitHub）
   ┌─────────────────────────────────────────────┐
   │ GitHub Actions (.github/workflows/)         │
   │ - commitlint.yml → 提交信息检查              │
   │ - flake8_and_black.yml → Python 代码检查     │
   │ - eslint.yml → 前端代码检查                  │
   │ - unittest.yml → 单元测试                    │
   │ - code_review.yml → AI 代码审查              │
   │   └─ 根据 .ai/review/rules.md 审查           │
   └─────────────────────────────────────────────┘
                        ↓
4. 合并到主分支
   ┌─────────────────────────────────────────────┐
   │ 代码审查通过，合并到 master                   │
   └─────────────────────────────────────────────┘
                        ↓
5. 生产部署（蓝鲸 PaaS）
   ┌─────────────────────────────────────────────┐
   │ bin/pre_release.sh                          │
   │ - 数据库迁移                                 │
   │ - 初始化配置                                 │
   │ - 同步 API 网关                              │
   │                                              │
   │ bin/start_web.sh                            │
   │ - 启动 Gunicorn                              │
   │ - 服务健康检查                               │
   └─────────────────────────────────────────────┘
                        ↓
6. 生产环境运行 ✅
```

### 角色与工具映射

| 角色 | 主要使用的目录 | 使用方式 |
|------|--------------|---------|
| **AI 助手（Claude Code）** | `.ai/` | 读取文档、遵守规范、执行技能 |
| **AI 助手（Cursor）** | `.ai/` + `.cursor/` | 同上 + 受权限配置约束 |
| **开发者（编码）** | `.ai/` | 查阅文档、遵守规范 |
| **开发者（提交）** | `.github/` | 本地预检、处理 CI 失败 |
| **代码审查者** | `.ai/review/` + `.github/` | 参考审查规则、查看 AI 报告 |
| **运维人员** | `bin/` | 部署脚本维护、故障排查 |
| **CI/CD 系统** | `.github/` + `bin/` | 自动化检查、自动化部署 |

### 质量保障体系

```
┌─────────────────────────────────────────────────────────────┐
│ BKFlow 项目质量保障体系（多层防护）                           │
└─────────────────────────────────────────────────────────────┘

第 1 层：AI 辅助开发（.ai/）
├─ 架构文档（docs/） → 指导设计决策
├─ 编码规范（rules/） → 规范代码风格
├─ 自动化技能（skills/） → 减少人工错误
└─ 审查知识（review/） → 积累审查经验
                ↓
第 2 层：IDE 权限控制（.cursor/）
├─ 禁止危险操作（git push, write all）
├─ 人工审查 AI 生成的代码
└─ 防止意外修改和推送
                ↓
第 3 层：本地预检（开发者）
├─ Black, Flake8（代码格式）
├─ pytest（单元测试）
└─ 提交信息格式检查
                ↓
第 4 层：GitHub Actions CI（.github/）
├─ commitlint → 强制提交规范
├─ flake8_and_black → 强制代码格式
├─ eslint → 强制前端规范
├─ unittest → 强制测试通过
└─ code_review → AI 智能审查
                ↓
第 5 层：人工代码审查
├─ 参考 AI 审查报告
├─ 检查业务逻辑正确性
└─ 检查安全性和性能
                ↓
第 6 层：生产部署前检查（bin/）
├─ pre_release.sh → 数据库迁移
├─ 配置同步和初始化
└─ 健康检查
                ↓
生产环境运行 ✅
```

## 🛠️ 常见任务速查

### 任务 1：初始化新会话（AI 助手）

```bash
# 1. 读取项目记忆
Read .claude/memory/MEMORY.md

# 2. 读取 AI 文档索引
Read .ai/docs/README.md

# 3. 自动加载编码规范
# .ai/rules/bkflow-coding-convention.mdc (alwaysApply: true)
```

### 任务 2：实现新功能

```bash
# 1. 同步 TAPD 单据
Skill tapd-workitem-sync

# 2. 查阅设计文档
Read .ai/docs/specs/[相关功能].md

# 3. 实现代码（遵守编码规范）
# ...

# 4. 编写测试
# 遵守 .ai/rules/bkflow-coding-convention.mdc 中的测试规范

# 5. 本地检查
black bkflow/ --line-length 120
flake8 bkflow/
pytest tests/

# 6. 提交代码
git commit -m "feat(scope): 功能描述 #issue"

# 7. 推送并创建 PR
git push origin feature/xxx
gh pr create
```

### 任务 3：修复 CI 失败

```bash
# 1. 查看 CI 失败原因
gh pr checks

# 2. 根据失败类型修复

# Commitlint 失败
git commit --amend -m "feat(scope): 正确的提交信息 #123"
git push --force-with-lease

# Flake8 失败
black bkflow/
flake8 bkflow/ --max-line-length 120
git add . && git commit -m "style: 修复代码格式" && git push

# 测试失败
pytest tests/ -v  # 定位失败原因
# 修复后
git add . && git commit -m "test: 修复测试用例" && git push

# AI 审查发现问题
# 查看 PR 评论，评估是否需要修复
# 修复后重新推送
```

### 任务 4：调整 Cursor 权限

```bash
# 1. 编辑权限配置
Edit .cursor/.cli.json

# 2. 放宽写入权限（允许 AI 写入文件）
# 移除 "Write(**)"，保留 git push 和 gh pr create 限制

# 3. 或添加更细粒度的权限控制
# 允许写入测试和文档，禁止写入核心代码
```

### 任务 5：更新 AI 审查规则

```bash
# 1. 编辑审查规则
Edit .ai/review/rules.md

# 2. 编辑项目知识
Edit .ai/review/knowledge.md

# 3. 提交变更
git commit -m "docs(ai): 更新代码审查规则"
git push

# 4. 下次 PR 自动应用新规则
```

### 任务 6：排查生产部署失败

```bash
# 1. 查看部署日志（蓝鲸 PaaS）
# 定位失败步骤

# 2. 本地模拟 pre_release.sh
bash bin/pre_release.sh

# 3. 检查特定步骤
python manage.py migrate --verbosity 2
python manage.py update_component_models

# 4. 修复问题后重新部署
```

## 📋 检查清单

### 新成员入职检查清单

- [ ] 阅读本 README，了解四个目录的作用
- [ ] 阅读 `.ai/docs/README.md`，了解项目架构文档
- [ ] 阅读 `.ai/rules/bkflow-coding-convention.mdc`，了解编码规范
- [ ] 阅读 `.ai/rules/git-commit-convention.mdc`，了解提交规范
- [ ] 如果使用 Cursor，了解 `.cursor/.cli.json` 权限配置
- [ ] 了解 `.github/workflows/` 中的 5 个 CI 检查
- [ ] 本地搭建开发环境（参考 `.claude/memory/bkflow-startup-guide.md`）
- [ ] 本地运行一次 Black、Flake8、pytest
- [ ] 提交一个测试 PR，体验完整的 CI 流程

### 提交 PR 前检查清单

- [ ] 代码已格式化（`black bkflow/`）
- [ ] Lint 检查通过（`flake8 bkflow/`）
- [ ] 前端代码检查通过（`cd frontend && npm run lint`）
- [ ] 测试全部通过（`pytest tests/`）
- [ ] 提交信息格式正确（`type(scope): description #issue`）
- [ ] 已查阅相关设计文档（`.ai/docs/specs/`）
- [ ] 代码符合编码规范（`.ai/rules/bkflow-coding-convention.mdc`）
- [ ] 如有 TAPD 单据，已关联到提交信息

### 发布前检查清单

- [ ] 所有 PR 的 CI 检查已通过
- [ ] AI 代码审查无严重问题
- [ ] 人工代码审查已完成
- [ ] 测试覆盖率符合要求
- [ ] 数据库迁移文件已生成（如有 Model 变更）
- [ ] `bin/pre_release.sh` 在测试环境验证通过
- [ ] API 文档已同步（如有 API 变更）
- [ ] Release Notes 已准备

## 🔗 相关资源

### 项目核心文档

- `.claude/CLAUDE.md` — 项目全局配置和初始化指令
- `.claude/memory/MEMORY.md` — 项目记忆索引
- `.claude/memory/bkflow-startup-guide.md` — 服务启动指南
- `.claude/memory/bkflow-technical-guide.md` — 技术文档

### AI 知识库

- `.ai/docs/README.md` — 文档索引
- `.ai/docs/knowledge-base.md` — 长期知识库
- `.ai/rules/bkflow-coding-convention.mdc` — 编码规范
- `.ai/review/rules.md` — 代码审查规则

### 开发脚本

- `scripts/` — 开发环境脚本（PowerShell）
- `bin/` — 生产环境脚本（Bash）

### 外部资源

- [GitHub Actions 文档](https://docs.github.com/actions)
- [Cursor 官方文档](https://cursor.sh/docs)
- [Gunicorn 文档](https://docs.gunicorn.org/)
- [Black 文档](https://black.readthedocs.io/)
- [Flake8 文档](https://flake8.pycqa.org/)

## 🎓 学习路径

### 入门路径（新成员）

1. **第 1 周**：环境搭建和基础概念
   - 阅读本 README
   - 搭建本地开发环境
   - 了解项目架构（`.ai/docs/architecture/`）
   - 熟悉编码规范（`.ai/rules/`）

2. **第 2 周**：完整开发流程
   - 提交第一个测试 PR
   - 体验完整的 CI 流程
   - 处理 CI 失败
   - 查看 AI 代码审查报告

3. **第 3 周**：深入理解
   - 阅读设计文档（`.ai/docs/specs/`）
   - 理解 AI 审查规则（`.ai/review/`）
   - 了解部署流程（`bin/`）

4. **第 4 周**：熟练应用
   - 使用 AI 助手高效开发
   - 本地预检避免 CI 失败
   - 参与代码审查

### 进阶路径（熟练开发者）

1. **扩展 AI 知识库**
   - 更新架构文档（`.ai/docs/`）
   - 新增编码规范（`.ai/rules/`）
   - 开发新的自动化技能（`.ai/skills/`）

2. **优化 CI/CD**
   - 优化 GitHub Actions 工作流
   - 更新 AI 审查规则
   - 添加新的检查步骤

3. **改进部署流程**
   - 优化 `bin/pre_release.sh`
   - 调整 Gunicorn 配置
   - 添加健康检查

## 💡 最佳实践总结

### 开发阶段

1. **AI 辅助开发**
   - 让 AI 先查阅 `.ai/docs/` 相关文档
   - 确保 AI 遵守 `.ai/rules/` 编码规范
   - 利用 `.ai/skills/` 自动化重复性任务

2. **代码质量**
   - 本地优先：推送前运行所有检查
   - 小步提交：小的、增量的提交更容易通过 CI
   - 测试驱动：先写测试，再写实现

3. **工具使用**
   - Cursor 用户：理解权限配置，合理调整
   - Claude Code 用户：充分利用 `.ai/` 知识库
   - 全体开发者：重视 AI 代码审查建议

### 协作阶段

1. **代码审查**
   - 参考 AI 审查报告，但不盲目依赖
   - 关注业务逻辑正确性和安全性
   - 及时反馈审查意见

2. **知识沉淀**
   - 重要决策记录到 `.ai/docs/knowledge-base.md`
   - 新的规范添加到 `.ai/rules/`
   - 新的自动化流程封装为 `.ai/skills/`

3. **持续改进**
   - 定期审查和更新文档
   - 优化 CI/CD 流程
   - 分享最佳实践

### 部署阶段

1. **发布前检查**
   - 测试环境验证 `bin/pre_release.sh`
   - 检查数据库迁移
   - 准备回滚方案

2. **监控和响应**
   - 关注部署日志
   - 快速响应部署失败
   - 及时回滚问题版本

## 📞 获取帮助

### 遇到问题时

1. **AI 助手问题**
   - 查阅本指南和具体目录的文档
   - 检查 `.ai/` 知识库是否有相关信息

2. **CI 失败问题**
   - 查看 GitHub Actions 日志
   - 参考 `.github/` 目录文档的"故障排查"章节
   - 本地复现并修复

3. **部署问题**
   - 查看蓝鲸 PaaS 部署日志
   - 参考 `bin/` 目录文档的"故障排查"章节
   - 本地模拟 pre_release.sh

4. **其他问题**
   - 搜索项目文档（`.ai/docs/knowledge-base.md`）
   - 查看相关的设计文档（`.ai/docs/specs/`）
   - 咨询团队成员

---

**文档版本**：v1.0  
**最后更新**：2024-01-15  
**维护者**：BKFlow 开发团队

**反馈和建议**：如果这些文档有不清楚或需要补充的地方，欢迎提交 PR 或 Issue。
