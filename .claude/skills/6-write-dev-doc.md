---
skill: 6-write-dev-doc
description: 整理开发文档(初稿)
---

# 6. 整理开发文档

## 技能目标
- 将需求分析和技术调研整理成结构化文档
- 明确开发的具体步骤
- 为后续验证提供基础

## 文档模板

### 6.1 创建开发文档
```markdown
# <功能名称> 开发文档

## 1. 需求概述

### 1.1 业务背景
<描述业务背景和需求来源>

### 1.2 功能目标
<描述要实现的功能>

### 1.3 验收标准
- [ ] 标准1
- [ ] 标准2
- [ ] 标准3

---

## 2. 技术方案

### 2.1 架构设计
<描述整体架构或改动>

### 2.2 数据模型变更
#### 新增/修改的 Model
```python
# 示例代码
class ExampleModel(models.Model):
    field1 = models.CharField(max_length=100)
    field2 = models.IntegerField()
```

### 2.3 API 设计
#### 新增/修改的接口
| 方法 | 路径 | 说明 | 参数 | 返回 |
|------|------|------|------|------|
| POST | /api/xxx/ | 创建资源 | {name, type} | {id, status} |

### 2.4 前端改动
- 修改组件: `<component-path>`
- 新增页面: `<page-path>`
- UI设计要点: <描述>

---

## 3. 实现计划

### 3.1 后端实现
#### Step 1: 数据模型
- [ ] 创建/修改 Model: `path/to/models.py`
- [ ] 生成 migration: `python manage.py makemigrations`
- [ ] 应用 migration: `python manage.py migrate`

#### Step 2: 业务逻辑
- [ ] 实现 View/ViewSet: `path/to/views.py`
- [ ] 实现 Serializer: `path/to/serializers.py`
- [ ] 配置路由: `path/to/urls.py`

#### Step 3: 工具函数
- [ ] 实现辅助函数: `path/to/utils.py`
- [ ] 实现 Celery 任务(如需要): `path/to/tasks.py`

### 3.2 前端实现
- [ ] 修改/新增组件: `path/to/component.vue`
- [ ] 实现 API 调用: `path/to/api.js`
- [ ] 更新路由配置: `path/to/router.js`

### 3.3 配置变更
- [ ] 修改 `config/dev.py`
- [ ] 修改 `.env`
- [ ] 修改 `local_settings.py`(如需要)

---

## 4. 测试计划

### 4.1 单元测试
- [ ] 测试 Model 方法
- [ ] 测试 Serializer 验证
- [ ] 测试 View 逻辑

### 4.2 接口测试
- [ ] 测试 API 端点
- [ ] 测试参数验证
- [ ] 测试异常处理

### 4.3 集成测试
- [ ] 测试完整业务流程
- [ ] 测试与其他模块的集成

### 4.4 前端测试
- [ ] 测试 UI 交互
- [ ] 测试数据展示
- [ ] 测试错误提示

---

## 5. 风险与注意事项

### 5.1 技术风险
- <描述技术风险和应对措施>

### 5.2 兼容性考虑
- <描述兼容性问题>

### 5.3 性能影响
- <描述性能影响>

---

## 6. 参考资料
- 相关 Issue/TAPD: <链接>
- 相关文档: <链接>
- 相关讨论: <链接>
```

### 6.2 保存文档位置
```
docs/dev/<feature-name>-dev-plan.md
```

或者在项目根目录:
```
<FEATURE_NAME>_DEV_DOC.md
```

## 执行步骤

1. **复制模板** - 根据需求填充内容
2. **补充细节** - 基于前面的分析补充技术细节
3. **检查完整性** - 确保涵盖所有修改点
4. **保存文档** - 保存到合适的位置

## 预期输出
- ✅ 开发文档初稿已完成
- ✅ 包含所有关键信息
- ✅ 步骤清晰可执行

## 下一步
执行 `/7-verify-dev-doc` 验证开发文档
