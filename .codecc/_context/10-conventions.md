# BKFlow 编码规范

> 代码风格、最佳实践和开发规范

---

## 🐍 Python 代码规范

### 代码风格

**遵循 PEP 8** - Python 官方代码风格指南

**关键规则**:
- 使用 4 个空格缩进（不使用 Tab）
- 每行最大长度 120 字符（Django 项目常用）
- 类名使用大驼峰 (`PascalCase`)
- 函数和变量名使用小写下划线 (`snake_case`)
- 常量使用全大写下划线 (`UPPER_SNAKE_CASE`)

**示例**:
```python
# Good
class SpaceManager:
    def get_user_spaces(self, user_id):
        MAX_SPACES = 100
        return Space.objects.filter(creator=user_id)[:MAX_SPACES]

# Bad
class spaceManager:
    def GetUserSpaces(self, userId):
        maxSpaces = 100
        return Space.objects.filter(creator=userId)[:maxSpaces]
```

### Import 排序

使用 `isort` 自动排序：
```python
# 1. 标准库
import os
import sys
from typing import List, Dict

# 2. 第三方库
import requests
from django.db import models
from rest_framework import serializers

# 3. 本地应用
from bkflow.space.models import Space
from bkflow.utils import helper

# 4. 相对导入
from .models import Task
from ..template.models import Template
```

### 类型提示

**Python 3.11+ 推荐使用类型提示**:
```python
from typing import List, Dict, Optional

def get_tasks(space_id: int, limit: int = 20) -> List[Dict]:
    """获取空间的任务列表
    
    Args:
        space_id: 空间 ID
        limit: 返回数量限制
        
    Returns:
        任务列表
    """
    tasks = Task.objects.filter(space_id=space_id)[:limit]
    return [task.to_dict() for task in tasks]

def find_task(task_id: int) -> Optional[Task]:
    """查找任务
    
    Returns:
        任务对象，如果不存在返回 None
    """
    try:
        return Task.objects.get(id=task_id)
    except Task.DoesNotExist:
        return None
```

### 文档字符串

**使用 Google 风格的 docstring**:
```python
def create_task(template_id, name, constants=None):
    """创建任务实例
    
    基于流程模板创建一个新的任务实例。
    
    Args:
        template_id (int): 流程模板 ID
        name (str): 任务名称
        constants (dict, optional): 常量参数. Defaults to None.
        
    Returns:
        Task: 创建的任务对象
        
    Raises:
        Template.DoesNotExist: 模板不存在
        ValidationError: 参数验证失败
        
    Example:
        >>> task = create_task(
        ...     template_id=1,
        ...     name="测试任务",
        ...     constants={"key": "value"}
        ... )
    """
    pass
```

---

## 🎨 Django 最佳实践

### Model 设计

```python
from django.db import models
from django.utils import timezone

class Task(models.Model):
    """任务模型"""
    
    # 状态常量定义为类属性
    class Status(models.TextChoices):
        CREATED = 'CREATED', '已创建'
        RUNNING = 'RUNNING', '执行中'
        FINISHED = 'FINISHED', '已完成'
        FAILED = 'FAILED', '失败'
    
    # 字段定义
    name = models.CharField('任务名称', max_length=255)
    status = models.CharField(
        '状态',
        max_length=32,
        choices=Status.choices,  # Django 4.x+ 使用 .choices
        default=Status.CREATED
    )
    created_at = models.DateTimeField('创建时间', default=timezone.now)
    
    class Meta:
        db_table = 'task_task'
        verbose_name = '任务'
        verbose_name_plural = '任务'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status', 'created_at']),
        ]
    
    def __str__(self):
        return f"{self.name} ({self.get_status_display()})"
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'name': self.name,
            'status': self.status,
            'created_at': self.created_at.isoformat(),
        }
```

### View 和 API

```python
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response

class TaskViewSet(viewsets.ModelViewSet):
    """任务 API"""
    
    queryset = Task.objects.all()
    serializer_class = TaskSerializer
    
    def get_queryset(self):
        """根据权限过滤查询集"""
        queryset = super().get_queryset()
        
        # 非管理员只能看到自己的任务
        if not self.request.user.is_admin:
            queryset = queryset.filter(creator=self.request.user.username)
        
        return queryset
    
    @action(detail=True, methods=['post'])
    def start(self, request, pk=None):
        """启动任务"""
        task = self.get_object()
        
        if task.status != Task.Status.CREATED:
            return Response(
                {'error': '任务状态不允许启动'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        task.start()
        
        return Response({
            'result': True,
            'message': '任务启动成功',
            'data': task.to_dict()
        })
```

### Serializer

```python
from rest_framework import serializers

class TaskSerializer(serializers.ModelSerializer):
    """任务序列化器"""
    
    # 只读字段
    creator_name = serializers.CharField(source='creator.username', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    
    class Meta:
        model = Task
        fields = [
            'id', 'name', 'status', 'status_display',
            'creator', 'creator_name', 'created_at'
        ]
        read_only_fields = ['id', 'creator', 'created_at']
    
    def validate_name(self, value):
        """验证任务名称"""
        if len(value) < 3:
            raise serializers.ValidationError('任务名称至少 3 个字符')
        return value
    
    def create(self, validated_data):
        """创建时自动设置创建者"""
        validated_data['creator'] = self.context['request'].user.username
        return super().create(validated_data)
```

### ORM 查询优化

```python
# Bad - N+1 查询问题
tasks = Task.objects.filter(space_id=1)
for task in tasks:
    print(task.template.name)  # 每次都查询数据库

# Good - 使用 select_related
tasks = Task.objects.filter(space_id=1).select_related('template')
for task in tasks:
    print(task.template.name)  # 只查询一次

# Good - 使用 prefetch_related (多对多关系)
spaces = Space.objects.prefetch_related('templates')
for space in spaces:
    for template in space.templates.all():
        print(template.name)

# Good - 只查询需要的字段
tasks = Task.objects.only('id', 'name', 'status').filter(space_id=1)

# Good - 使用 values 返回字典
task_dicts = Task.objects.filter(space_id=1).values('id', 'name', 'status')
```

---

## 🎯 前端代码规范

### Vue.js 组件

```vue
<template>
  <div class="task-list">
    <div
      v-for="task in tasks"
      :key="task.id"
      class="task-item"
    >
      {{ task.name }}
    </div>
  </div>
</template>

<script>
export default {
  name: 'TaskList',
  
  props: {
    spaceId: {
      type: Number,
      required: true
    }
  },
  
  data() {
    return {
      tasks: [],
      loading: false
    }
  },
  
  computed: {
    runningTasks() {
      return this.tasks.filter(task => task.status === 'RUNNING')
    }
  },
  
  mounted() {
    this.fetchTasks()
  },
  
  methods: {
    async fetchTasks() {
      this.loading = true
      try {
        const response = await this.$http.get('/api/task/', {
          params: { space_id: this.spaceId }
        })
        this.tasks = response.data.results
      } catch (error) {
        console.error('获取任务失败:', error)
        this.$message.error('获取任务失败')
      } finally {
        this.loading = false
      }
    }
  }
}
</script>

<style scoped>
.task-list {
  padding: 20px;
}

.task-item {
  margin-bottom: 10px;
  padding: 10px;
  border: 1px solid #ddd;
  border-radius: 4px;
}
</style>
```

### JavaScript 规范

```javascript
// 使用 ES6+ 语法
const getTasks = async (spaceId) => {
  try {
    const response = await fetch(`/api/task/?space_id=${spaceId}`)
    const data = await response.json()
    return data.results
  } catch (error) {
    console.error('Error:', error)
    throw error
  }
}

// 使用解构赋值
const { id, name, status } = task

// 使用扩展运算符
const newTask = { ...task, status: 'RUNNING' }

// 使用模板字符串
const message = `任务 ${task.name} 已启动`
```

---

## 🔧 Git 提交规范

### Commit Message 格式

```
<type>(<scope>): <subject>

<body>

<footer>
```

**Type 类型**:
- `feat`: 新功能
- `fix`: Bug 修复
- `docs`: 文档更新
- `style`: 代码格式（不影响功能）
- `refactor`: 重构（不是新功能或修复）
- `perf`: 性能优化
- `test`: 测试相关
- `chore`: 构建工具或辅助工具变动

**示例**:
```bash
feat(task): 添加任务批量启动功能

- 支持选择多个任务
- 一次性启动所有选中任务
- 显示启动进度

Closes #123

Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>
```

### 分支命名

```
# 功能分支
feature/任务名称
feature/flow-anti-stuck-3.11

# 修复分支
fix/问题描述
fix/celery-broker-url

# 发布分支
release/v1.11.13
```

---

## 📁 文件和目录结构

### Django App 结构

```
bkflow/task/
├── __init__.py
├── models.py           # 数据模型
├── views.py            # 视图（简单情况）
├── apis.py             # API 视图集（复杂情况）
├── serializers.py      # 序列化器
├── urls.py             # URL 路由
├── admin.py            # Admin 配置
├── apps.py             # App 配置
├── managers.py         # Model Manager
├── signals.py          # 信号处理
├── constants.py        # 常量定义
├── exceptions.py       # 自定义异常
├── utils.py            # 工具函数
├── tests/              # 测试
│   ├── __init__.py
│   ├── test_models.py
│   ├── test_views.py
│   └── test_apis.py
└── migrations/         # 数据库迁移
```

---

## ✅ 代码检查工具

### Python

```bash
# 格式化代码
black bkflow/

# 排序 import
isort bkflow/

# 代码检查
flake8 bkflow/

# 类型检查
mypy bkflow/
```

### JavaScript

```bash
# 代码检查
npm run lint

# 自动修复
npm run lint --fix
```

---

## 🧪 测试规范

### 单元测试

```python
from django.test import TestCase
from bkflow.task.models import Task

class TaskModelTestCase(TestCase):
    """任务模型测试"""
    
    def setUp(self):
        """测试前准备"""
        self.task = Task.objects.create(
            name='测试任务',
            status=Task.Status.CREATED
        )
    
    def test_task_creation(self):
        """测试任务创建"""
        self.assertEqual(self.task.name, '测试任务')
        self.assertEqual(self.task.status, Task.Status.CREATED)
    
    def test_task_start(self):
        """测试任务启动"""
        self.task.start()
        self.assertEqual(self.task.status, Task.Status.RUNNING)
        self.assertIsNotNone(self.task.started_at)
```

### API 测试

```python
from rest_framework.test import APITestCase
from rest_framework import status

class TaskAPITestCase(APITestCase):
    """任务 API 测试"""
    
    def test_create_task(self):
        """测试创建任务"""
        data = {
            'name': '测试任务',
            'template_id': 1
        }
        response = self.client.post('/api/task/create/', data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['name'], '测试任务')
```

---

## 📚 注释规范

### 何时写注释

**需要注释**:
- 复杂的业务逻辑
- 算法实现
- 技术决策的原因
- 临时解决方案（标记 TODO 或 FIXME）
- 公共 API 和工具函数

**不需要注释**:
- 显而易见的代码
- 变量名已经说明用途

```python
# Bad - 注释只是重复代码
# 获取任务
task = Task.objects.get(id=task_id)

# Good - 解释为什么这样做
# 使用 select_for_update 避免并发启动同一任务
task = Task.objects.select_for_update().get(id=task_id)
```

### TODO 和 FIXME

```python
# TODO: 添加任务超时检测
# FIXME: 这里可能有并发问题，需要加锁
# HACK: 临时解决方案，等待上游修复
# NOTE: 这个逻辑比较复杂，需要注意...
```

---

## 🔗 相关文档

- [系统架构](./01-architecture.md) - 了解系统设计
- [API 文档](./06-apis.md) - API 接口规范
- [问题和待办](./09-issues.md) - 技术债务和待办事项

**参考资源**:
- [PEP 8](https://pep8.org/) - Python 代码风格指南
- [Django Coding Style](https://docs.djangoproject.com/en/dev/internals/contributing/writing-code/coding-style/)
- [Vue.js Style Guide](https://vuejs.org/style-guide/)

---

**导航**: [←问题和待办](./09-issues.md) | [返回目录](./00-manifest.md)
