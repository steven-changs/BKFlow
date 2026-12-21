---
skill: 5-deep-project-status
description: 深入确认项目状态(针对需求)
---

# 5. 深入确认项目状态

## 技能目标
- 针对具体需求深入分析相关代码
- 确认现有实现的技术细节
- 识别需要修改的具体文件和函数

## 执行步骤

### 5.1 定位相关代码

#### 后端代码定位
```bash
# 搜索相关的 views
grep -r "class.*View" --include="*.py" bkflow/

# 搜索相关的 models
grep -r "class.*Model" --include="*.py" bkflow/

# 搜索相关的 serializers
grep -r "class.*Serializer" --include="*.py" bkflow/

# 搜索 API 路由
grep -r "urlpatterns" --include="urls.py" bkflow/
```

#### 前端代码定位
```bash
# 搜索相关组件
grep -r "export default" --include="*.vue" frontend/

# 搜索 API 调用
grep -r "axios\." --include="*.js" frontend/
```

#### Celery 任务定位
```bash
# 搜索 Celery 任务
grep -r "@task\|@shared_task" --include="*.py" bkflow/
```

### 5.2 阅读关键代码
针对需求涉及的模块,阅读:
1. **数据模型** - `models.py`
2. **业务逻辑** - `views.py` 或 `viewsets.py`
3. **序列化器** - `serializers.py`
4. **路由配置** - `urls.py`
5. **前端组件** - `.vue` 文件
6. **工具函数** - `utils.py`

### 5.3 分析现有架构

#### 数据流分析
```
用户操作 → 前端组件 → API调用 → 后端View → 业务逻辑 → 数据库
                                     ↓
                                Celery任务(异步)
```

#### 依赖关系分析
- 模块之间的依赖
- 第三方库的使用
- 配置文件的影响

### 5.4 识别修改点

创建修改清单:
```markdown
## 需要修改的文件

### 后端
- [ ] `bkflow/<module>/models.py` - 新增字段 `xxx`
- [ ] `bkflow/<module>/views.py` - 修改方法 `xxx`
- [ ] `bkflow/<module>/serializers.py` - 新增验证逻辑

### 前端
- [ ] `frontend/src/views/<component>.vue` - 新增UI元素
- [ ] `frontend/src/api/<module>.js` - 新增API调用

### 配置
- [ ] `config/dev.py` - 新增配置项
- [ ] `.env` - 新增环境变量

### 数据库
- [ ] 需要新增 migration

### 测试
- [ ] 需要新增单元测试
- [ ] 需要新增接口测试
```

### 5.5 技术决策记录

记录关键技术决策:
1. **为什么选择这种实现方式?**
2. **有哪些替代方案?**
3. **这种方案的优缺点?**
4. **对现有代码的影响?**

## 预期输出
- ✅ 相关代码已定位
- ✅ 现有架构已理解
- ✅ 修改点已识别
- ✅ 技术方案已确定

## 下一步
执行 `/6-write-dev-doc` 整理成开发文档
