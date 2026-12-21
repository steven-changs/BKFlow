# Git 提交指令文档

> **用途**: 提交"内置admin随机化"功能代码  
> **分支**: feature/admin-randomization  
> **提交时间**: 待执行

---

## 📋 提交前检查清单

在执行提交命令前，请确认：

- [x] ✅ 功能测试通过（10/10）
- [x] ✅ 语法检查通过（5/5）
- [x] ✅ 代码符合规范
- [x] ✅ 已创建必要的工具函数
- [x] ✅ 已修改11处硬编码
- [x] ✅ 已添加单元测试
- [x] ✅ 向后兼容性验证通过
- [x] ✅ Git 分支正确

---

## 🚀 提交步骤

### 步骤 1: 确认当前分支

```bash
cd D:\program\project\BAK1\BKFlow
git branch
```

**预期输出**: `* feature/admin-randomization`

---

### 步骤 2: 查看待提交文件

```bash
git status
```

**预期输出**: 应该看到以下修改和新增文件（untracked files 不包括）：
```
修改的文件:
  - bkflow/contrib/itsm_workflow/management/commands/migrate_itsm_workflow.py
  - bkflow/pipeline_converter/converters/a2flow_v2/plugin_resolver.py
  - bkflow/plugin/services/open_plugin_catalog.py
  - bkflow/plugin/services/plugin_schema_service.py
  - config/default.py
  - env.py
  - module_settings.py

新增的文件:
  - bkflow/utils/admin.py
  - tests/utils/test_admin.py
```

---

### 步骤 3: 添加文件到暂存区

```bash
git add bkflow/utils/admin.py
git add env.py
git add config/default.py
git add module_settings.py
git add bkflow/contrib/itsm_workflow/management/commands/migrate_itsm_workflow.py
git add bkflow/pipeline_converter/converters/a2flow_v2/plugin_resolver.py
git add bkflow/plugin/services/plugin_schema_service.py
git add bkflow/plugin/services/open_plugin_catalog.py
git add tests/utils/test_admin.py
```

**或者一次性添加所有修改**:
```bash
git add bkflow/utils/admin.py env.py config/default.py module_settings.py \
  bkflow/contrib/itsm_workflow/management/commands/migrate_itsm_workflow.py \
  bkflow/pipeline_converter/converters/a2flow_v2/plugin_resolver.py \
  bkflow/plugin/services/plugin_schema_service.py \
  bkflow/plugin/services/open_plugin_catalog.py \
  tests/utils/test_admin.py
```

---

### 步骤 4: 确认暂存状态

```bash
git status
```

**预期输出**: 
```
Changes to be committed:
  (use "git restore --staged <file>..." to unstage)
        modified:   bkflow/contrib/itsm_workflow/management/commands/migrate_itsm_workflow.py
        modified:   bkflow/pipeline_converter/converters/a2flow_v2/plugin_resolver.py
        modified:   bkflow/plugin/services/open_plugin_catalog.py
        modified:   bkflow/plugin/services/plugin_schema_service.py
        new file:   bkflow/utils/admin.py
        modified:   config/default.py
        modified:   env.py
        modified:   module_settings.py
        new file:   tests/utils/test_admin.py
```

---

### 步骤 5: 提交代码

```bash
git commit -m "feat: 支持系统管理员用户名随机化配置

- 新增 bkflow/utils/admin.py 工具函数，从环境变量 BK_ADMIN_USERNAME 读取配置
- 修改 env.py、config/default.py、module_settings.py 添加配置传递
- 修改11处硬编码，使用 get_admin_username() 替代硬编码值：
  * migrate_itsm_workflow.py: 1处
  * plugin_resolver.py: 3处
  * plugin_schema_service.py: 4处
  * open_plugin_catalog.py: 1处
  * env.py: 1处 (BK_APIGW_MANAGER_MAINTAINERS)
  * config/default.py: 1处 (INIT_SUPERUSER)
- 添加单元测试 tests/utils/test_admin.py，覆盖默认值和配置值场景
- 支持降级：未配置时使用 'admin' 作为默认值
- 兼容历史遗留值：admin、bk_admin

相关需求：内置admin不能写死

Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>"
```

---

### 步骤 6: 确认提交成功

```bash
git log -1 --stat
```

**预期输出**: 显示刚才的提交信息和修改的文件列表

---

### 步骤 7: 查看提交历史

```bash
git log --oneline -5
```

应该能看到最新的提交记录。

---

## 📝 提交信息说明

### Commit Message 结构

```
feat: 支持系统管理员用户名随机化配置

[主体部分 - 详细说明修改内容]
- 新增的功能
- 修改的文件
- 测试覆盖

[关联信息]
相关需求：XXX

[协作标记]
Co-Authored-By: XXX
```

### Commit Type 说明
- `feat`: 新功能
- `fix`: 修复 bug
- `refactor`: 代码重构
- `test`: 测试相关
- `docs`: 文档更新
- `chore`: 构建/工具链相关

---

## 🔄 如果需要修改提交

### 修改最近一次提交信息
```bash
git commit --amend
```

### 撤销暂存
```bash
git reset HEAD <file>
```

### 撤销所有暂存
```bash
git reset HEAD
```

### 撤销最近一次提交（保留修改）
```bash
git reset --soft HEAD^
```

---

## 📤 推送到远程仓库（可选）

**注意**: 仅在本地测试验证完成后推送

```bash
# 推送到远程仓库
git push origin feature/admin-randomization

# 如果是第一次推送该分支
git push -u origin feature/admin-randomization
```

---

## ✅ 提交后验证

### 1. 查看提交是否成功
```bash
git log -1
```

### 2. 查看分支状态
```bash
git status
```

应该显示 `nothing to commit, working tree clean`

### 3. 查看修改的文件
```bash
git show --name-only
```

---

## 🎯 下一步操作

提交完成后，可以：

1. **继续开发**: 如果还有其他修改，继续在当前分支开发
2. **推送远程**: 将本地提交推送到远程仓库
3. **创建 PR**: 在 GitHub/GitLab 上创建 Pull Request
4. **切换分支**: 切换到其他分支进行其他工作

---

## 📞 常见问题

### Q1: 提交后发现遗漏文件怎么办？
```bash
# 添加遗漏的文件
git add <missed-file>

# 修正最近一次提交（不会创建新提交）
git commit --amend --no-edit
```

### Q2: 提交信息写错了怎么办？
```bash
# 修改最近一次提交信息
git commit --amend
```

### Q3: 不小心提交了不该提交的文件？
```bash
# 从暂存区移除文件（保留修改）
git reset HEAD <file>

# 修正提交
git commit --amend
```

### Q4: 想撤销刚才的提交？
```bash
# 撤销提交但保留修改
git reset --soft HEAD^

# 撤销提交并放弃修改（慎用！）
git reset --hard HEAD^
```

---

## 📌 重要提醒

1. **确认分支**: 确保在 `feature/admin-randomization` 分支上提交
2. **检查文件**: 确保只提交本次需求相关的文件
3. **测试通过**: 确保测试验证通过后再提交
4. **提交信息**: 提交信息要清晰、完整，便于 Code Review
5. **不要强制推送**: 除非确实需要，否则不要使用 `git push -f`

---

**文档版本**: v1.0  
**创建时间**: 2024-11-16  
**适用分支**: feature/admin-randomization
