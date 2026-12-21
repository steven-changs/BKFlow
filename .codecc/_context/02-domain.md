# BKFlow 业务领域模型

## 🎯 核心概念

### 1. Space (空间)
**定义**: 用户的工作空间，用于隔离和组织流程模板和任务。

**属性**:
- 空间 ID
- 空间名称
- 创建者
- 成员列表
- 权限配置

**关系**:
- 一个空间包含多个流程模板
- 一个空间包含多个任务
- 一个用户可以属于多个空间

**代码位置**: `bkflow/space/`

**API 端点**:
- `GET /api/space/` - 获取空间列表
- `POST /api/space/` - 创建空间
- `GET /api/space/{id}/` - 获取空间详情
- `GET /api/space/user-preference/favorites/` - 获取收藏的空间

### 2. Template (流程模板)
**定义**: 可重用的流程定义，描述流程的节点、连线和配置。

**属性**:
- 模板 ID
- 模板名称
- 版本号
- 流程定义（JSON）
- 所属空间
- 创建时间
- 最后修改时间

**流程定义结构**:
```json
{
  "nodes": [
    {
      "id": "node1",
      "type": "ServiceActivity",
      "name": "HTTP 请求",
      "component": "http_plugin",
      "config": {...}
    },
    {
      "id": "node2",
      "type": "DecisionNode",
      "name": "条件判断",
      "conditions": [...]
    }
  ],
  "edges": [
    {"source": "node1", "target": "node2"}
  ]
}
```

**代码位置**: `bkflow/template/`

**API 端点**:
- `GET /api/template/` - 获取模板列表
- `POST /api/template/` - 创建模板
- `GET /api/template/{id}/` - 获取模板详情
- `PUT /api/template/{id}/` - 更新模板

### 3. Task (任务)
**定义**: 基于模板创建的流程实例，代表一次实际的流程执行。

**状态**:
- `CREATED` - 已创建
- `RUNNING` - 执行中
- `SUSPENDED` - 已暂停
- `FINISHED` - 已完成
- `FAILED` - 失败
- `REVOKED` - 已撤销

**属性**:
- 任务 ID
- 任务名称
- 关联模板
- 当前状态
- 执行进度
- 创建时间
- 开始时间
- 结束时间
- 执行人

**代码位置**: `bkflow/task/`, `bkflow/taskflow/`

**API 端点**:
- `POST /api/task/create/` - 创建任务
- `GET /api/task/{id}/` - 获取任务详情
- `POST /api/task/{id}/start/` - 启动任务
- `POST /api/task/{id}/pause/` - 暂停任务
- `POST /api/task/{id}/resume/` - 恢复任务
- `POST /api/task/{id}/revoke/` - 撤销任务

### 4. Pipeline (流程实例)
**定义**: bamboo-pipeline 引擎管理的流程执行实例。

**组成**:
- **Pipeline**: 整个流程
- **Node**: 流程节点
  - `StartEvent` - 开始节点
  - `EndEvent` - 结束节点
  - `ServiceActivity` - 服务节点（插件）
  - `SubProcess` - 子流程节点
  - `ParallelGateway` - 并行网关
  - `ConvergeGateway` - 汇聚网关
  - `ExclusiveGateway` - 排他网关（条件分支）
- **Flow**: 节点间的连线

**状态流转**:
```
CREATED → READY → RUNNING → FINISHED
                    ↓
                  FAILED
                    ↓
                  SUSPENDED
                    ↓
                  RUNNING
```

**代码位置**: 
- `bamboo-pipeline` (外部依赖)
- `bkflow/contrib/` (扩展和集成)

### 5. Node (流程节点)
**定义**: 流程中的单个执行单元。

**节点类型**:

#### ServiceActivity (服务节点)
执行具体的业务逻辑或调用外部服务。

**常见插件**:
- **HTTP 插件**: 发送 HTTP 请求
- **决策插件**: 条件判断和分支
- **审批插件**: 人工审批
- **定时器插件**: 延时等待
- **脚本插件**: 执行自定义脚本
- **子流程插件**: 调用其他流程

#### Gateway (网关)
控制流程流向。

**类型**:
- **ParallelGateway**: 并行分支，同时执行多个分支
- **ConvergeGateway**: 汇聚节点，等待所有分支完成
- **ExclusiveGateway**: 排他网关，根据条件选择一个分支

**代码位置**: `bkflow/contrib/`

### 6. Plugin (插件)
**定义**: 可在流程节点中调用的功能组件。

**插件结构**:
```python
class HttpPlugin(Service):
    def execute(self, data, parent_data):
        # 插件逻辑
        url = data.get_one_of_inputs('url')
        response = requests.get(url)
        data.set_outputs('response', response.text)
        return True
    
    def outputs_format(self):
        return [
            self.OutputItem(name='response', key='response', type='str')
        ]
```

**代码位置**: `bkflow/contrib/`

### 7. Callback (回调)
**定义**: 节点执行完成后的通知机制。

**用途**:
- 节点状态更新
- 异步任务完成通知
- 外部系统集成

**代码位置**: `tools/callback/`

## 🔄 业务流程

### 流程创建和执行

```
1. 用户创建流程模板 (Template)
   ↓
2. 在模板中添加节点 (Node) 和连线 (Flow)
   ↓
3. 配置节点参数（插件配置）
   ↓
4. 保存模板
   ↓
5. 基于模板创建任务 (Task)
   ↓
6. 启动任务
   ↓
7. Engine 创建 Pipeline 实例
   ↓
8. 按流程定义执行节点
   ↓
9. Celery Worker 执行插件逻辑
   ↓
10. 更新节点和任务状态
   ↓
11. 流程完成或失败
```

### 节点执行流程

```
1. Engine 将节点任务发送到 Celery 队列
   ↓
2. Celery Worker 接收任务
   ↓
3. Worker 调用插件的 execute() 方法
   ↓
4. 插件执行业务逻辑
   - 调用 HTTP API
   - 执行脚本
   - 等待审批
   - 等待定时器
   ↓
5. 返回执行结果
   ↓
6. Engine 更新节点状态
   ↓
7. 继续执行下一节点或结束
```

## 🏢 空间和权限

### 空间权限模型
```
Space (空间)
├── Owner (所有者)
│   └── 完全控制权限
├── Admin (管理员)
│   ├── 管理模板
│   ├── 管理任务
│   └── 管理成员
├── Member (成员)
│   ├── 查看模板
│   ├── 创建任务
│   └── 查看任务
└── Viewer (访客)
    ├── 查看模板
    └── 查看任务
```

**代码位置**: `bkflow/space/permissions.py`

## 📦 数据模型关系

```
User (用户)
  ↓ 1:N
Space (空间)
  ↓ 1:N
Template (模板)
  ↓ 1:N
Task (任务)
  ↓ 1:1
Pipeline (流程实例)
  ↓ 1:N
Node (节点实例)
  ↓ N:1
Plugin (插件定义)
```

## 🔧 扩展机制

### 自定义插件
开发者可以编写自定义插件扩展 BKFlow 功能。

**插件开发步骤**:
1. 继承 `Service` 基类
2. 实现 `execute()` 方法
3. 定义输入和输出
4. 注册插件
5. 在模板中使用

**示例**:
```python
from pipeline.component_framework.component import Component
from pipeline.core.flow.activity import Service

class MyCustomPlugin(Service):
    def execute(self, data, parent_data):
        # 自定义逻辑
        return True
    
    def outputs_format(self):
        return []

class MyCustomComponent(Component):
    name = "自定义插件"
    code = "my_custom_plugin"
    bound_service = MyCustomPlugin
```

**代码位置**: `bkflow/contrib/custom/`

## 📚 相关文档

- [系统架构](./01-architecture.md) - 了解技术架构
- [API 文档](./06-apis.md) - REST API 接口详情
- [数据库设计](./07-database.md) - 数据表结构

---

**导航**: [←架构](./01-architecture.md) | [需求追踪→](./03-requirements.md)
