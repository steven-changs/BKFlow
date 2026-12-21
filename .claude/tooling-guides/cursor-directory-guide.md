# .cursor 目录使用指南

## 目录概述

`.cursor/` 目录是 **Cursor IDE** 的配置目录，用于定制 Cursor AI 编辑器在此项目中的行为。

Cursor 是一个基于 VS Code 的 AI 代码编辑器，集成了 GPT-4 等大语言模型，能够理解代码上下文并提供智能建议。

## 目录结构

```
.cursor/
└── .cli.json    # Cursor CLI 权限配置
```

## 文件详解

### .cli.json — CLI 权限配置

**文件路径**：`.cursor/.cli.json`

**当前配置**：
```json
{
  "permissions": {
    "deny": [
      "Shell(git push)",
      "Shell(gh pr create)",
      "Write(**)"
    ]
  }
}
```

**配置说明**：

此配置定义了 **Cursor AI 不允许自动执行的操作**，防止 AI 意外修改代码或推送代码到远程仓库。

#### deny 列表解释

1. **`"Shell(git push)"`**
   - **含义**：禁止 AI 自动执行 `git push` 命令
   - **原因**：推送代码到远程仓库是高风险操作，应由开发者手动确认后执行
   - **影响**：AI 可以建议执行 `git push`，但不会自动执行

2. **`"Shell(gh pr create)"`**
   - **含义**：禁止 AI 自动执行 `gh pr create`（GitHub CLI 创建 PR）
   - **原因**：创建 PR 涉及代码审查流程，应由开发者控制
   - **影响**：AI 可以准备 PR 内容，但不会自动提交

3. **`"Write(**)"`**
   - **含义**：禁止 AI 自动写入任何文件（`**` 表示所有路径）
   - **原因**：防止 AI 意外覆盖重要文件
   - **影响**：AI 生成代码后，需要开发者手动确认才能写入文件

#### 权限配置的权衡

**当前配置（严格模式）**：
- ✅ 安全性高：防止意外修改和推送
- ❌ 效率较低：每次写文件都需要手动确认

**可选配置（宽松模式）**：
```json
{
  "permissions": {
    "deny": [
      "Shell(git push)",
      "Shell(gh pr create)"
    ]
  }
}
```
- ✅ 效率较高：AI 可以直接写入文件
- ⚠️ 风险增加：需要信任 AI 不会误写重要文件

**建议**：
- 熟悉项目前期：使用严格模式（当前配置）
- 熟悉项目后：可考虑放宽 `Write(**)`，但保留 Git 相关限制

## Cursor IDE 如何使用此配置

### 工作原理

1. **加载配置**：Cursor 打开项目时，自动读取 `.cursor/.cli.json`
2. **权限检查**：AI 执行操作前，检查是否在 `deny` 列表中
3. **权限拦截**：如果操作被禁止，Cursor 会提示开发者手动确认
4. **日志记录**：Cursor 会记录所有被拦截的操作

### 典型交互场景

**场景1：AI 建议写入文件**

```
[Cursor AI]
我发现了一个 Bug，建议修改 bkflow/task/models.py：

[显示代码差异]

[Cursor UI 提示]
⚠️ AI 无法直接写入文件（权限限制）
[手动应用] [忽略]
```

**场景2：AI 建议推送代码**

```
[Cursor AI]
代码已提交到本地仓库，建议执行：
git push origin feature/new-plugin

[Cursor UI 提示]
⚠️ AI 无法执行 git push（权限限制）
[在终端手动执行] [复制命令]
```

### 调整权限配置

根据实际需求，可以调整权限配置：

#### 允许 AI 写入特定目录

```json
{
  "permissions": {
    "allow": [
      "Write(tests/**)",
      "Write(docs/**)"
    ],
    "deny": [
      "Shell(git push)",
      "Shell(gh pr create)",
      "Write(bkflow/**)",
      "Write(config/**)"
    ]
  }
}
```

**说明**：
- 允许 AI 写入测试和文档
- 禁止写入核心业务代码和配置

#### 允许 AI 执行安全的 Shell 命令

```json
{
  "permissions": {
    "allow": [
      "Shell(pytest **)",
      "Shell(python manage.py test)"
    ],
    "deny": [
      "Shell(git push)",
      "Shell(gh pr create)",
      "Shell(rm **)",
      "Shell(python manage.py migrate)"
    ]
  }
}
```

**说明**：
- 允许 AI 运行测试
- 禁止危险操作（删除文件、数据库迁移）

## Claude Code 与 Cursor 的区别

| 特性 | Claude Code | Cursor |
|------|-------------|--------|
| **运行环境** | 命令行 CLI / 桌面应用 / Web | VS Code 扩展 / 独立 IDE |
| **权限控制** | 用户实时审批（交互式） | `.cursor/.cli.json` 预定义 |
| **代码编辑** | 工具调用（Read/Edit/Write） | 直接在编辑器中修改 |
| **适用场景** | 自动化任务、脚本执行 | 交互式编码、代码建议 |
| **AI 模型** | Claude 5 系列 | GPT-4 / Claude / 其他 |

**互补使用**：
- **Claude Code**：用于自动化任务（启动服务、运行测试、批量重构）
- **Cursor**：用于交互式编码（写代码、调试、代码补全）

## 开发中的应用

### 1. 安全地使用 Cursor AI

**推荐流程**：
1. 让 AI 分析代码并给出建议
2. 查看 AI 生成的代码差异
3. 手动审查后应用修改
4. 手动运行测试验证
5. 手动提交和推送代码

**示例**：
```
你：修复 bkflow/task/models.py 中的 N+1 查询问题

Cursor AI：
[分析代码]
发现在 TaskViewSet.list() 中存在 N+1 查询，建议使用 select_related：

[显示修改后的代码]

你：[手动审查] → [应用修改] → 运行测试 → git commit
```

### 2. 配合 BKFlow 编码规范

Cursor AI 应遵守 `.ai/rules/bkflow-coding-convention.mdc` 中的规范：

**方法**：
1. 在 Cursor 设置中添加项目规范文档
2. 让 AI 在生成代码前先阅读规范
3. 代码生成后自动格式化（Black, Flake8）

**Cursor 配置**：
```json
// Cursor 用户设置（settings.json）
{
  "cursor.aiContext": {
    "files": [
      ".ai/rules/bkflow-coding-convention.mdc",
      ".ai/docs/architecture/core-concepts.md"
    ]
  }
}
```

### 3. 测试驱动开发（TDD）

由于 `.cursor/.cli.json` 禁止了 `Write(**)`，测试驱动开发流程需要手动确认：

**流程**：
```
1. 你：为 SpaceViewSet 添加权限检查测试

2. Cursor AI：生成测试代码
   [tests/test_space_viewset.py]

3. 你：[手动应用] → 运行 pytest

4. 你：测试失败，请修复实现代码

5. Cursor AI：修改 bkflow/space/viewsets.py
   [显示代码差异]

6. 你：[手动应用] → 再次运行 pytest

7. 测试通过 → git commit
```

### 4. 重构代码

**安全重构流程**：
```
1. 你：重构 TaskService，将复杂逻辑拆分为多个小方法

2. Cursor AI：
   - 分析现有代码结构
   - 识别可提取的方法
   - 生成重构后的代码

3. 你：逐个审查修改建议

4. 你：[手动应用每个修改]

5. 你：运行测试套件验证功能不变

6. 测试通过 → git commit -m "refactor(task): 拆分 TaskService 复杂方法"
```

## 开发测试中如何应用

### 1. 初始化开发环境

**不依赖 Cursor（使用 Claude Code）**：
```bash
# 参考启动手册
Read .claude/memory/bkflow-startup-guide.md

# 启动服务
PowerShell scripts/start-all.ps1
```

**辅助使用 Cursor**：
- 打开 Cursor IDE
- Cursor AI 自动加载 `.cursor/.cli.json` 权限配置
- 在编辑器中查看代码和配置
- 让 AI 解释不理解的代码

### 2. 编写和调试代码

**主要使用 Cursor**：
- 代码补全（AI 自动建议）
- 代码解释（选中代码 → Ctrl+K → "解释这段代码"）
- 快速修复（AI 建议修复方案）
- 单元测试生成（选中函数 → "生成测试"）

**注意**：所有文件写入都需要手动确认（因为 `Write(**)`）

### 3. 代码审查

**结合 Cursor 和 GitHub Actions**：

1. **本地审查（Cursor）**：
   ```
   你：审查我刚写的代码
   
   Cursor AI：
   - 检查是否符合编码规范
   - 检查潜在 Bug
   - 检查性能问题
   ```

2. **自动审查（GitHub Actions）**：
   - 推送代码到 PR
   - GitHub Actions 触发 `.github/workflows/code_review.yml`
   - AI 根据 `.ai/review/rules.md` 审查
   - 结果发布到 PR 评论

### 4. 提交代码

**推荐流程（手动控制）**：
```bash
# 1. Cursor AI 生成代码（需要手动应用）
# 2. 运行测试
pytest tests/

# 3. 格式化代码
black bkflow/
flake8 bkflow/

# 4. 提交（手动）
git add .
git commit -m "feat(plugin): 新增插件加载机制 #123"

# 5. 推送（手动，因为 Shell(git push) 被禁止）
git push origin feature/plugin-loader
```

**安全保障**：
- Cursor AI 无法自动推送代码
- 开发者完全控制代码提交流程

## 维护和更新

### 何时调整权限配置

**放宽权限（移除 `Write(**)`）**：
- 团队成员已熟悉项目
- AI 生成的代码质量稳定
- 希望提高开发效率

**收紧权限（添加更多 `deny`）**：
- 项目处于关键阶段（发布前）
- 出现过 AI 误操作
- 新成员加入团队

### 配置版本管理

`.cursor/.cli.json` 已纳入 Git 版本控制：
```bash
# 查看配置历史
git log .cursor/.cli.json

# 恢复到某个版本
git checkout <commit> .cursor/.cli.json
```

### 团队协作

**统一配置**：
- 团队共享同一份 `.cursor/.cli.json`
- 确保所有成员的 Cursor 行为一致

**个性化配置**：
- 如果需要个性化，可在本地覆盖（但不提交到 Git）
- 在 `.gitignore` 中添加 `.cursor/.cli.local.json`

## 最佳实践

1. **权限最小化原则**：默认禁止危险操作，仅允许安全操作
2. **渐进式信任**：初期严格限制，熟悉后逐步放宽
3. **人工最终检查**：AI 生成的代码必须经过人工审查
4. **配合 Git 保护分支**：即使 AI 能推送，主分支也应设置保护规则
5. **定期审查权限**：根据团队反馈调整权限配置

## 相关资源

- `.ai/rules/bkflow-coding-convention.mdc` — BKFlow 编码规范
- `.ai/review/rules.md` — 代码审查规则
- `.github/workflows/code_review.yml` — 自动代码审查工作流
- Cursor 官方文档：https://cursor.sh/docs

## 总结

`.cursor/` 目录通过 `.cli.json` 配置文件，精确控制 Cursor AI 在 BKFlow 项目中的操作权限：

- **安全性**：禁止 AI 自动推送代码和无审查地写入文件
- **灵活性**：可根据团队需求调整权限粒度
- **协作性**：团队共享配置，保持一致的开发体验

配合 `.ai/` 目录的编码规范和 `.github/` 的自动化审查，Cursor 成为 BKFlow 项目开发的有力助手，同时保持了必要的安全边界。
