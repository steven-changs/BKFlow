# BKFlow API 文档

> REST API 接口概览和使用说明

---

## 🌐 基础信息

**Base URL**: 
- 本地开发: `http://localhost:8000`
- 生产环境: `https://bkflow.example.com` (待补充)

**认证方式**:
- 本地开发: 无需认证（自动使用 admin 用户）
- 生产环境: 蓝鲸统一登录 (bk-login)

**数据格式**: JSON

**响应格式**:
```json
{
  "result": true,
  "code": 0,
  "message": "success",
  "data": {...}
}
```

---

## 📚 API 文档入口

### Swagger UI
**地址**: http://localhost:8000/swagger/

提供交互式 API 文档，可以直接在浏览器中测试 API。

### ReDoc
**地址**: http://localhost:8000/redoc/

提供更友好的 API 文档阅读体验。

---

## 🏢 Space API (空间管理)

### 获取空间列表
```http
GET /api/space/
```

**参数**:
- `limit` (int, optional): 每页数量，默认 20
- `offset` (int, optional): 偏移量，默认 0
- `search` (string, optional): 搜索关键词

**响应**:
```json
{
  "result": true,
  "data": {
    "count": 10,
    "results": [
      {
        "id": 1,
        "name": "默认空间",
        "created_at": "2024-01-01T00:00:00Z",
        "creator": "admin"
      }
    ]
  }
}
```

### 创建空间
```http
POST /api/space/
```

**请求体**:
```json
{
  "name": "新空间",
  "description": "空间描述"
}
```

### 获取空间详情
```http
GET /api/space/{id}/
```

### 更新空间
```http
PUT /api/space/{id}/
```

### 删除空间
```http
DELETE /api/space/{id}/
```

### 获取用户收藏的空间
```http
GET /api/space/user-preference/favorites/
```

**响应**:
```json
{
  "result": true,
  "data": [
    {
      "space_id": 2,
      "space_name": "我的空间",
      "favorite_at": "2024-10-01T00:00:00Z"
    }
  ]
}
```

---

## 📋 Template API (流程模板)

### 获取模板列表
```http
GET /api/template/
```

**参数**:
- `space_id` (int, required): 空间 ID
- `limit` (int, optional): 每页数量
- `offset` (int, optional): 偏移量
- `search` (string, optional): 搜索关键词

**响应**:
```json
{
  "result": true,
  "data": {
    "count": 5,
    "results": [
      {
        "id": 1,
        "name": "HTTP 请求流程",
        "space_id": 2,
        "version": "v1.0",
        "created_at": "2024-01-01T00:00:00Z",
        "creator": "admin"
      }
    ]
  }
}
```

### 创建模板
```http
POST /api/template/
```

**请求体**:
```json
{
  "name": "新模板",
  "space_id": 2,
  "pipeline_tree": {
    "nodes": [...],
    "edges": [...]
  }
}
```

### 获取模板详情
```http
GET /api/template/{id}/
```

**响应**:
```json
{
  "result": true,
  "data": {
    "id": 1,
    "name": "HTTP 请求流程",
    "pipeline_tree": {
      "nodes": [
        {
          "id": "node1",
          "type": "ServiceActivity",
          "name": "HTTP 请求",
          "component": "http_plugin",
          "config": {...}
        }
      ],
      "edges": [...]
    }
  }
}
```

### 更新模板
```http
PUT /api/template/{id}/
```

### 删除模板
```http
DELETE /api/template/{id}/
```

### 获取管理员模板
```http
GET /api/template/admin/
```

**参数**:
- `space_id` (int, required)
- `limit`, `offset`

---

## 📝 Task API (任务管理)

### 创建任务
```http
POST /api/task/create/
```

**请求体**:
```json
{
  "template_id": 1,
  "name": "测试任务",
  "constants": {
    "key1": "value1"
  }
}
```

**响应**:
```json
{
  "result": true,
  "data": {
    "task_id": 12345,
    "pipeline_instance_id": "abc123"
  }
}
```

### 获取任务详情
```http
GET /api/task/{id}/
```

**响应**:
```json
{
  "result": true,
  "data": {
    "id": 12345,
    "name": "测试任务",
    "template_id": 1,
    "state": "RUNNING",
    "progress": 50,
    "created_at": "2024-01-01T00:00:00Z",
    "started_at": "2024-01-01T00:01:00Z"
  }
}
```

### 启动任务
```http
POST /api/task/{id}/start/
```

### 暂停任务
```http
POST /api/task/{id}/pause/
```

### 恢复任务
```http
POST /api/task/{id}/resume/
```

### 撤销任务
```http
POST /api/task/{id}/revoke/
```

### 获取任务状态
```http
GET /api/task/{id}/status/
```

**响应**:
```json
{
  "result": true,
  "data": {
    "state": "RUNNING",
    "progress": 50,
    "current_node": "node2",
    "nodes_status": {
      "node1": "FINISHED",
      "node2": "RUNNING"
    }
  }
}
```

### 获取节点详情
```http
GET /api/task/{task_id}/node/{node_id}/
```

**响应**:
```json
{
  "result": true,
  "data": {
    "node_id": "node1",
    "name": "HTTP 请求",
    "state": "FINISHED",
    "started_at": "2024-01-01T00:01:00Z",
    "finished_at": "2024-01-01T00:01:05Z",
    "inputs": {...},
    "outputs": {...}
  }
}
```

---

## 🔌 Plugin API (插件管理)

### 获取插件列表
```http
GET /api/plugin/
```

**响应**:
```json
{
  "result": true,
  "data": [
    {
      "code": "http_plugin",
      "name": "HTTP 请求",
      "version": "1.0",
      "description": "发送 HTTP 请求",
      "inputs": [
        {
          "key": "url",
          "name": "URL",
          "type": "string",
          "required": true
        }
      ],
      "outputs": [
        {
          "key": "response",
          "name": "响应内容",
          "type": "string"
        }
      ]
    }
  ]
}
```

### 获取插件详情
```http
GET /api/plugin/{code}/
```

---

## 🔔 Notice API (通知管理)

### 获取公告列表
```http
GET /notice/announcements/
```

**注意**: 本地开发环境该接口会返回 500 错误，这是正常的（没有配置公告服务）。

---

## 👤 User API (用户管理)

### 检查是否管理员
```http
GET /is_admin_user/
```

**响应**:
```json
{
  "result": true,
  "data": {
    "is_admin": true
  }
}
```

### 获取用户信息
```http
GET /api/user/info/
```

**响应**:
```json
{
  "result": true,
  "data": {
    "username": "admin",
    "nickname": "管理员",
    "email": "admin@example.com"
  }
}
```

---

## 🔍 搜索和过滤

### 通用查询参数

**分页**:
- `limit` (int): 每页数量，默认 20
- `offset` (int): 偏移量，默认 0

**搜索**:
- `search` (string): 关键词搜索

**排序**:
- `ordering` (string): 排序字段，如 `-created_at` (降序), `name` (升序)

**过滤**:
- 各个 API 支持不同的过滤参数，详见 Swagger 文档

---

## 🚨 错误码

| 错误码 | 说明 |
|--------|------|
| 0 | 成功 |
| 400 | 请求参数错误 |
| 401 | 未认证 |
| 403 | 无权限 |
| 404 | 资源不存在 |
| 500 | 服务器内部错误 |

**错误响应示例**:
```json
{
  "result": false,
  "code": 400,
  "message": "参数错误",
  "data": null
}
```

---

## 🔧 API 测试

### 使用 curl
```bash
# 获取空间列表
curl http://localhost:8000/api/space/

# 创建任务
curl -X POST http://localhost:8000/api/task/create/ \
  -H "Content-Type: application/json" \
  -d '{"template_id": 1, "name": "测试任务"}'
```

### 使用 Python requests
```python
import requests

# 获取空间列表
response = requests.get('http://localhost:8000/api/space/')
data = response.json()
print(data)

# 创建任务
response = requests.post(
    'http://localhost:8000/api/task/create/',
    json={'template_id': 1, 'name': '测试任务'}
)
print(response.json())
```

---

## 📚 相关文档

- [系统架构](./01-architecture.md) - 了解 API 的技术架构
- [业务领域模型](./02-domain.md) - 了解数据模型
- [Swagger UI](http://localhost:8000/swagger/) - 交互式 API 文档

**API 源码位置**: `bkflow/*/views.py` 和 `bkflow/*/apis.py`

---

**导航**: [←变更记录](./05-changelog.md) | [数据库设计→](./07-database.md)
