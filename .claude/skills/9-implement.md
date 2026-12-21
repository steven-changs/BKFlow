---
skill: 9-implement
description: 按照开发文档执行开发
---

# 9. 执行开发

## 技能目标
- 严格按照开发文档实施
- 保持代码质量和风格一致
- 及时记录开发过程中的问题

## 执行步骤

### 9.1 准备工作

#### 创建开发分支(如果还没有)
```powershell
git checkout -b feature/<feature-name>
```

#### 启动开发环境
```bash
# 使用 startup skill
/startup all

# 或手动启动必要服务
```

### 9.2 按顺序实施

#### Phase 1: 后端数据模型
```powershell
# 1. 修改/新增 Model
# 编辑 bkflow/<module>/models.py

# 2. 生成 migration
python manage.py makemigrations

# 3. 检查 migration
python manage.py sqlmigrate <app> <migration_number>

# 4. 应用 migration
python manage.py migrate

# 5. 验证数据库变更
python manage.py dbshell
# 或
mysql -u bkflow -pbkflow123 bkflow -e "DESC <table_name>"
```

#### Phase 2: 后端业务逻辑
```powershell
# 1. 实现 Serializer
# 编辑 bkflow/<module>/serializers.py

# 2. 实现 View/ViewSet
# 编辑 bkflow/<module>/views.py

# 3. 配置路由
# 编辑 bkflow/<module>/urls.py
# 确认在主 urls.py 中已包含

# 4. 实现工具函数(如需要)
# 编辑 bkflow/<module>/utils.py
```

#### Phase 3: Celery 任务(如需要)
```powershell
# 1. 实现任务
# 编辑 bkflow/<module>/tasks.py

# 2. 注册任务
# 确认任务被正确导入到 config/celery.py

# 3. 重启 Celery Worker
/startup stop celery-worker
/startup celery-worker
```

#### Phase 4: 前端实现
```powershell
# 1. 实现 API 调用
# 编辑 frontend/src/api/<module>.js

# 2. 修改/新增组件
# 编辑 frontend/src/views/<component>.vue
# 或 frontend/src/components/<component>.vue

# 3. 更新路由(如需要)
# 编辑 frontend/src/router/index.js

# 4. 实时预览
# Frontend 服务应该自动热重载
```

#### Phase 5: 配置变更(如需要)
```powershell
# 1. 修改配置文件
# 编辑 config/dev.py
# 编辑 .env
# 编辑 local_settings.py

# 2. 重启受影响的服务
/startup stop interface
/startup interface
```

### 9.3 开发过程中的最佳实践

#### 代码风格
- **Python**: 遵循 PEP 8
- **JavaScript/Vue**: 遵循项目现有风格
- **注释**: 复杂逻辑必须注释
- **命名**: 清晰表达意图

#### 错误处理
```python
# 示例: 后端错误处理
try:
    # 业务逻辑
    result = perform_operation()
    return Response({"result": result})
except ValidationError as e:
    return Response({"error": str(e)}, status=400)
except Exception as e:
    logger.error(f"Unexpected error: {e}")
    return Response({"error": "Internal error"}, status=500)
```

#### 日志记录
```python
import logging
logger = logging.getLogger(__name__)

# 关键操作记录日志
logger.info(f"User {user.username} performed action {action}")
logger.error(f"Failed to process: {error}")
```

#### 提交策略
- **小步提交**: 每完成一个小功能就 commit
- **清晰的 commit message**: 描述做了什么
- **不提交调试代码**: 删除 print/console.log

### 9.4 开发日志

在开发过程中记录:
```markdown
## 开发日志

### 2024-XX-XX HH:MM
- [✅] 完成数据模型修改
- [✅] 生成并应用 migration

### 2024-XX-XX HH:MM
- [✅] 实现后端 API
- [⚠️] 遇到问题: <描述问题>
- [✅] 解决方案: <描述解决方案>

### 2024-XX-XX HH:MM
- [✅] 实现前端组件
- [🔄] 待联调
```

### 9.5 问题追踪

遇到问题时记录:
```markdown
## 问题记录

### 问题1: <简短描述>
- **发现时间**: 2024-XX-XX
- **详细描述**: <详细描述>
- **影响范围**: <影响>
- **解决方案**: <方案>
- **状态**: 已解决/待解决/已规避

### 问题2: ...
```

## 预期输出
- ✅ 所有计划功能已实现
- ✅ 代码质量符合标准
- ✅ 开发日志记录完整
- ✅ 已完成初步自测

## 下一步
执行 `/10-verify-code` 进行代码逻辑验证
