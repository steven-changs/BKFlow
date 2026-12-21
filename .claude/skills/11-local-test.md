---
skill: 11-local-test
description: 本地测试(自测用例、接口测试、功能测试)
---

# 11. 本地测试

## 技能目标
- 编写和执行自测用例
- 进行接口测试验证
- 执行端到端功能测试
- 确保功能符合预期

## 执行步骤

### 11.1 环境准备

#### 确保所有服务运行
```bash
/startup status

# 如果有服务未运行
/startup all
```

#### 准备测试数据
```powershell
# 如果需要特定的测试数据
python manage.py shell
>>> from bkflow.<module>.models import *
>>> # 创建测试数据
```

### 11.2 单元测试

#### 编写单元测试
```python
# 文件: bkflow/<module>/tests/test_<feature>.py
from django.test import TestCase
from bkflow.<module>.models import MyModel

class MyModelTestCase(TestCase):
    def setUp(self):
        """测试前准备"""
        self.obj = MyModel.objects.create(name="test")
    
    def test_model_method(self):
        """测试模型方法"""
        result = self.obj.some_method()
        self.assertEqual(result, expected_value)
    
    def test_validation(self):
        """测试数据验证"""
        with self.assertRaises(ValidationError):
            MyModel.objects.create(name="")
```

#### 运行单元测试
```powershell
# 运行所有测试
python manage.py test

# 运行特定模块的测试
python manage.py test bkflow.<module>

# 运行特定测试类
python manage.py test bkflow.<module>.tests.test_<feature>.MyModelTestCase

# 详细输出
python manage.py test --verbosity=2
```

### 11.3 接口测试

#### 使用 Django Test Client
```python
# 文件: bkflow/<module>/tests/test_api.py
from django.test import TestCase, Client
from django.urls import reverse
import json

class APITestCase(TestCase):
    def setUp(self):
        self.client = Client()
    
    def test_get_list(self):
        """测试列表接口"""
        response = self.client.get('/api/<module>/<resource>/')
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn('results', data)
    
    def test_create(self):
        """测试创建接口"""
        payload = {'name': 'test', 'type': 'example'}
        response = self.client.post(
            '/api/<module>/<resource>/',
            data=json.dumps(payload),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 201)
    
    def test_validation_error(self):
        """测试参数验证"""
        payload = {'name': ''}  # 缺少必填字段
        response = self.client.post(
            '/api/<module>/<resource>/',
            data=json.dumps(payload),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 400)
```

#### 使用 curl 手动测试
```powershell
# GET 请求
curl http://localhost:8000/api/<module>/<resource>/

# POST 请求
curl -X POST http://localhost:8000/api/<module>/<resource>/ `
  -H "Content-Type: application/json" `
  -d '{"name": "test", "type": "example"}'

# PUT 请求
curl -X PUT http://localhost:8000/api/<module>/<resource>/<id>/ `
  -H "Content-Type: application/json" `
  -d '{"name": "updated"}'

# DELETE 请求
curl -X DELETE http://localhost:8000/api/<module>/<resource>/<id>/
```

#### 使用 Postman/Insomnia
1. 导出接口定义(如果有 Swagger)
2. 在 Postman 中创建请求集合
3. 测试各种场景

### 11.4 功能测试(端到端)

#### 测试场景设计
```markdown
## 测试场景1: 正常流程
1. 打开页面 https://localhost:9007/<page>
2. 填写表单
3. 点击提交
4. 验证: 显示成功提示
5. 验证: 数据已保存到数据库

## 测试场景2: 异常处理
1. 填写不完整的表单
2. 点击提交
3. 验证: 显示错误提示
4. 验证: 数据未保存

## 测试场景3: 边界条件
1. 输入超长字符串
2. 点击提交
3. 验证: 正确处理或提示错误
```

#### 前端功能测试
```markdown
## 前端测试检查点
- [ ] 页面正常加载
- [ ] UI元素正确显示
- [ ] 表单验证工作正常
- [ ] 提交后有反馈
- [ ] 错误信息清晰
- [ ] 加载状态显示
- [ ] 响应式布局正常
```

#### 后台任务测试(Celery)
```powershell
# 1. 触发异步任务
# 通过前端或 API 触发

# 2. 查看 Celery Worker 日志
# 在 Worker 窗口查看任务执行情况

# 3. 查看 Redis 队列
redis-cli
> LLEN celery
> LRANGE celery 0 -1

# 4. 验证任务结果
# 检查数据库或文件系统
```

### 11.5 测试用例文档

创建测试记录:
```markdown
# 测试用例

## TC001: 创建资源
**前置条件**: 用户已登录
**测试步骤**:
1. 访问创建页面
2. 填写必填字段: name="测试", type="example"
3. 点击"提交"按钮

**预期结果**:
- 页面显示"创建成功"
- 页面跳转到列表页
- 列表中显示新创建的资源

**实际结果**: ✅ 通过

---

## TC002: 参数验证
**前置条件**: 用户已登录
**测试步骤**:
1. 访问创建页面
2. 不填写必填字段
3. 点击"提交"按钮

**预期结果**:
- 显示错误提示"该字段不能为空"
- 页面不跳转
- 数据未创建

**实际结果**: ✅ 通过

---

## TC003: 异步任务执行
**前置条件**: Celery Worker 正在运行
**测试步骤**:
1. 触发异步任务
2. 观察 Worker 日志
3. 查询任务结果

**预期结果**:
- Worker 日志显示任务接收
- 任务执行成功
- 结果正确保存

**实际结果**: ✅ 通过
```

### 11.6 性能测试(可选)

#### 简单压力测试
```powershell
# 使用 Apache Bench
ab -n 100 -c 10 http://localhost:8000/api/<endpoint>/

# 分析结果
# - Requests per second: 期望 > 50
# - Time per request: 期望 < 200ms
# - Failed requests: 期望 = 0
```

### 11.7 测试报告

生成测试报告:
```markdown
# 测试报告

**测试日期**: 2024-XX-XX
**测试环境**: 本地开发环境
**测试人**: <your-name>

## 测试概况
- 总用例数: 15
- 通过: 15
- 失败: 0
- 跳过: 0

## 单元测试
- 测试文件: `bkflow/<module>/tests/`
- 测试覆盖率: XX%
- 结果: ✅ 全部通过

## 接口测试
| 接口 | 方法 | 状态 | 备注 |
|------|------|------|------|
| /api/<resource>/ | GET | ✅ | 正常 |
| /api/<resource>/ | POST | ✅ | 参数验证正常 |
| /api/<resource>/<id>/ | PUT | ✅ | 更新成功 |
| /api/<resource>/<id>/ | DELETE | ✅ | 删除成功 |

## 功能测试
- [✅] 正常流程测试通过
- [✅] 异常处理正确
- [✅] 边界条件处理正常
- [✅] 前端UI显示正常

## 性能测试
- QPS: XX req/s
- 平均响应时间: XX ms
- 结论: 性能满足要求

## 发现的问题
1. [已修复] <问题描述>
2. [已修复] <问题描述>

## 遗留问题
<无> 或 <列出遗留问题>

## 测试结论
✅ 功能测试通过,可以提交代码
```

## 预期输出
- ✅ 所有测试用例通过
- ✅ 功能符合需求
- ✅ 性能满足要求
- ✅ 测试文档完整

## 下一步
执行 `/12-cleanup-test` 清理测试代码
