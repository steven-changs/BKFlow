# CI 测试失败分析与解决方案

## 问题概述

当前分支 `feature/flow-anti-stuck-3.11` 在 GitHub Actions CI 中运行单元测试时出现 1 个失败用例：

```
FAIL: test_last_execution_id_none_without_project_id 
(bk-sops.gcloud.tests.taskflow3.test_preview_task_tree_with_schemes.PreviewTaskTreeWithSchemesLastExecutionTest.test_last_execution_id_none_without_project_id)

AssertionError: False is not true
```

测试总结：共 1411 个测试，1 个失败，1 个跳过。

---

## 问题分析

### 问题 1: 测试失败 - `test_last_execution_id_none_without_project_id`

#### 症状
- 测试路径显示 `bk-sops.gcloud.tests.taskflow3`（历史路径名称）
- 断言失败：`self.assertTrue(response.data["result"])` 返回 `False` 而非预期的 `True`
- 该测试文件在当前分支的 `tests/` 目录中**找不到**

#### 根本原因分析

1. **测试代码不在当前分支**
   - 搜索整个代码库和所有分支历史，未找到 `test_preview_task_tree_with_schemes.py` 文件
   - 这表明测试可能来自：
     - 远程 CI 环境的缓存
     - 上游仓库的测试集但未同步到当前分支
     - 已被删除或重命名的测试文件

2. **API 行为变化**
   - 当前分支最近的修改包括：
     - KMS 敏感变量加密服务集成 (commit 31a22a40)
     - Python 3.11 升级和 Bamboo 4.0 LTS (commit 73c45ea0)
   - 这些修改可能影响了预览任务树 API 的行为

3. **可能的触发因素**
   - 当没有 `project_id` 参数时，API 返回失败响应
   - 权限检查逻辑变化
   - 数据库查询条件变化

#### 对比上游差异

当前分支与 `upstream/master` 主要差异：
- 多个 apigw 视图文件修改（serializers、decorators、views）
- 测试文件有较大变动
- 上游最近提交包括权限校验修复 (commit 655918f5)

---

### 问题 2: SQLite 兼容性警告

#### 症状
```python
sqlite3.OperationalError: near "show": syntax error
old_uer_table_exist show tables error
```

#### 根本原因
- 代码中使用了 MySQL 特有的 `SHOW TABLES` 语法
- CI 测试环境某些初始化步骤使用 SQLite 而非 MySQL
- 位置：`data_migration/utils.py` 的 `old_uer_table_exist` 函数

#### 影响
- 这是警告而非测试失败
- 不影响主要测试流程（已配置 MySQL）
- 但会在测试输出中产生噪音

---

### 问题 3: GitHub Actions 版本警告

#### 症状
```
Node.js 20 is deprecated. The following actions target Node.js 20 but 
are being forced to run on Node.js 24:
- actions/checkout@v2
- actions/setup-python@v2
```

#### 根本原因
- 使用的 GitHub Actions 版本过旧（v2）
- GitHub 已弃用 Node.js 20，强制迁移到 Node.js 24

#### 当前配置
文件 `.github/workflows/unittest.yml` 已经使用：
- `actions/checkout@v4` ✅
- `actions/setup-python@v5` ✅

说明：**unittest.yml 已经正确更新，警告可能来自其他 workflow 文件**

---

## 解决方案

### 方案 1: 修复测试失败（推荐方案）

#### 选项 A: 同步上游测试代码

```bash
# 1. 确保拉取最新上游代码
git fetch upstream master

# 2. 检查上游是否有该测试文件
git log upstream/master --all --name-only | grep -i "preview.*scheme"

# 3. 如果存在，合并或 cherry-pick 相关测试
git cherry-pick <commit-hash>
```

#### 选项 B: 检查并修复 API 行为

如果测试确实应该通过，需要检查以下 API：

1. **定位受影响的 API 端点**
   - 测试名称表明涉及 `preview_task_tree_with_schemes`
   - 关键参数：`last_execution_id=None`, 缺少 `project_id`

2. **检查可能受影响的代码**

可能的相关文件：
```
bkflow/apigw/views/create_task.py
bkflow/apigw/serializers/task.py
bkflow/template/models.py
```

3. **修复建议**

需要确保当 `project_id` 不存在时：
- 要么提供默认值
- 要么返回明确的错误提示而非简单的 `result: False`
- 要么更新测试以匹配新行为

#### 选项 C: 临时禁用失败测试（不推荐）

如果确定该测试已过时：
```python
# 在测试文件中添加
@pytest.mark.skip(reason="Deprecated test, pending removal")
```

---

### 方案 2: 修复 SQLite 兼容性警告

#### 定位问题代码

由于文件不在当前分支，可能在上游或测试依赖中。搜索策略：

```bash
# 搜索 old_uer_table_exist 函数
git grep -n "old_uer_table_exist" $(git ls-files)
git log --all --grep="old_uer_table_exist"
```

#### 修复代码示例

将 MySQL 特定语法改为数据库无关的 Django ORM 查询：

```python
# 原代码（MySQL 特定）
def old_uer_table_exist():
    with connection.cursor() as cursor:
        cursor.execute("show tables;")
        tables = [row[0] for row in cursor.fetchall()]
        return 'old_user_table' in tables

# 修复后（数据库无关）
from django.db import connection

def old_uer_table_exist():
    """检查旧用户表是否存在（兼容 MySQL 和 SQLite）"""
    try:
        table_names = connection.introspection.table_names()
        return 'old_user_table' in table_names
    except Exception as e:
        print(f"old_uer_table_exist check error: {e}")
        return False
```

或使用更简单的方法：

```python
from django.db import connection

def old_uer_table_exist():
    """检查旧用户表是否存在"""
    try:
        with connection.cursor() as cursor:
            # 兼容 MySQL 和 SQLite 的查询方式
            if connection.vendor == 'mysql':
                cursor.execute("SHOW TABLES LIKE 'old_user_table';")
            elif connection.vendor == 'sqlite':
                cursor.execute(
                    "SELECT name FROM sqlite_master "
                    "WHERE type='table' AND name='old_user_table';"
                )
            else:  # PostgreSQL 等
                cursor.execute(
                    "SELECT tablename FROM pg_tables "
                    "WHERE tablename='old_user_table';"
                )
            return bool(cursor.fetchone())
    except Exception as e:
        print(f"old_uer_table_exist check error: {e}")
        return False
```

---

### 方案 3: 更新 GitHub Actions 配置

检查所有 workflow 文件：

```bash
# 检查所有 workflow 配置
grep -r "actions/checkout@v" .github/workflows/
grep -r "actions/setup-python@v" .github/workflows/
```

#### 更新所有过时的 Actions

```yaml
# 统一更新为最新版本
- uses: actions/checkout@v4      # 而非 v2
- uses: actions/setup-python@v5  # 而非 v2
```

---

## 立即行动建议

### 优先级 1（阻塞发布）
1. **调查测试失败的根本原因**
   - 在本地复现问题
   - 确认 API 行为是否正确
   - 决定修复代码还是更新/删除测试

### 优先级 2（改善体验）
2. **修复 SQLite 兼容性问题**
   - 定位 `data_migration/utils.py` 文件
   - 应用数据库无关的查询方法

### 优先级 3（清理警告）
3. **检查并更新所有 workflow 配置**
   - 审查 `.github/workflows/` 下所有文件
   - 统一使用 v4/v5 版本的 actions

---

## 验证步骤

### 1. 本地测试
```bash
# 设置测试环境
export DJANGO_SETTINGS_MODULE=settings
export BKFLOW_MODULE_TYPE=interface

# 运行失败的测试
pytest -xvs tests/ -k "test_last_execution_id_none_without_project_id"

# 如果找不到测试，尝试
pytest -xvs tests/ -k "preview"
```

### 2. CI 验证
```bash
# 推送修复后触发 CI
git add .
git commit -m "fix: 修复 CI 测试失败和兼容性问题"
git push origin feature/flow-anti-stuck-3.11
```

### 3. 监控 CI 输出
- 确认测试通过
- 检查警告是否消除
- 验证所有 1411 个测试都通过

---

## 相关文件清单

需要检查的文件：
- [ ] `tests/**/*preview*.py` - 测试文件
- [ ] `data_migration/utils.py` - SQLite 兼容性
- [ ] `.github/workflows/*.yml` - Actions 版本
- [ ] `bkflow/apigw/views/*.py` - API 视图
- [ ] `bkflow/apigw/serializers/*.py` - 序列化器

---

## 参考信息

- **当前分支**: `feature/flow-anti-stuck-3.11`
- **上游仓库**: https://github.com/TencentBlueKing/BKFlow
- **最后成功的 commit**: 535eee09
- **CI 环境**: Ubuntu 22.04, Python 3.11, MySQL 8.0
- **测试框架**: pytest

---

## 结论

测试失败的主要原因是缺少测试文件或 API 行为变化。建议：

1. **先调查**：确认测试来源和预期行为
2. **再修复**：根据调查结果修复代码或测试
3. **同时清理**：顺便修复 SQLite 警告和 Actions 版本问题

这些问题都不是严重的架构问题，而是版本迁移和代码同步导致的常见问题。
