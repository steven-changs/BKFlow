# BKFlow 数据库设计

> MySQL 数据库表结构和数据模型

---

## 🗄️ 数据库信息

**数据库名**: `bkflow`  
**字符集**: utf8mb4  
**排序规则**: utf8mb4_unicode_ci  
**引擎**: InnoDB

**连接信息**:
- **主机**: localhost
- **端口**: 3306
- **用户**: root / bkflow
- **密码**: 见 `local_settings.py` 或环境变量

---

## 📊 核心表结构

### Space (空间管理)

#### space_space
**用途**: 存储工作空间信息

| 字段 | 类型 | 说明 |
|------|------|------|
| id | INT | 主键 |
| name | VARCHAR(255) | 空间名称 |
| description | TEXT | 空间描述 |
| creator | VARCHAR(64) | 创建者 |
| created_at | DATETIME | 创建时间 |
| updated_at | DATETIME | 更新时间 |
| is_deleted | BOOLEAN | 软删除标记 |

**索引**:
- PRIMARY KEY (id)
- INDEX idx_creator (creator)
- INDEX idx_created_at (created_at)

#### space_userfavorite
**用途**: 用户收藏的空间

| 字段 | 类型 | 说明 |
|------|------|------|
| id | INT | 主键 |
| user | VARCHAR(64) | 用户名 |
| space_id | INT | 空间 ID (外键) |
| created_at | DATETIME | 收藏时间 |

**索引**:
- PRIMARY KEY (id)
- UNIQUE KEY uk_user_space (user, space_id)
- FOREIGN KEY (space_id) REFERENCES space_space(id)

#### space_userpreference
**用途**: 用户偏好设置（记住最后访问的空间）

| 字段 | 类型 | 说明 |
|------|------|------|
| id | INT | 主键 |
| user | VARCHAR(64) | 用户名 |
| last_space_id | INT | 最后访问的空间 ID |
| updated_at | DATETIME | 更新时间 |

**索引**:
- PRIMARY KEY (id)
- UNIQUE KEY uk_user (user)

---

### Template (流程模板)

#### template_template
**用途**: 存储流程模板定义

| 字段 | 类型 | 说明 |
|------|------|------|
| id | INT | 主键 |
| space_id | INT | 所属空间 (外键) |
| name | VARCHAR(255) | 模板名称 |
| version | VARCHAR(64) | 版本号 |
| pipeline_tree | LONGTEXT | 流程定义 (JSON) |
| creator | VARCHAR(64) | 创建者 |
| created_at | DATETIME | 创建时间 |
| updated_at | DATETIME | 更新时间 |
| is_deleted | BOOLEAN | 软删除标记 |

**索引**:
- PRIMARY KEY (id)
- INDEX idx_space_id (space_id)
- INDEX idx_creator (creator)
- FOREIGN KEY (space_id) REFERENCES space_space(id)

**pipeline_tree 结构**:
```json
{
  "start_event": {
    "id": "start",
    "type": "EmptyStartEvent"
  },
  "end_event": {
    "id": "end",
    "type": "EmptyEndEvent"
  },
  "activities": {
    "node1": {
      "id": "node1",
      "type": "ServiceActivity",
      "name": "HTTP 请求",
      "component": {
        "code": "http_plugin",
        "data": {...}
      }
    }
  },
  "gateways": {},
  "flows": {
    "flow1": {
      "id": "flow1",
      "source": "start",
      "target": "node1"
    }
  }
}
```

---

### Task (任务管理)

#### task_task
**用途**: 存储任务实例

| 字段 | 类型 | 说明 |
|------|------|------|
| id | INT | 主键 |
| template_id | INT | 关联模板 (外键) |
| space_id | INT | 所属空间 (外键) |
| name | VARCHAR(255) | 任务名称 |
| pipeline_instance_id | VARCHAR(64) | Pipeline 实例 ID |
| state | VARCHAR(32) | 任务状态 |
| progress | INT | 执行进度 (0-100) |
| creator | VARCHAR(64) | 创建者 |
| created_at | DATETIME | 创建时间 |
| started_at | DATETIME | 开始时间 |
| finished_at | DATETIME | 完成时间 |

**任务状态**:
- `CREATED` - 已创建
- `RUNNING` - 执行中
- `SUSPENDED` - 已暂停
- `FINISHED` - 已完成
- `FAILED` - 失败
- `REVOKED` - 已撤销

**索引**:
- PRIMARY KEY (id)
- INDEX idx_template_id (template_id)
- INDEX idx_space_id (space_id)
- INDEX idx_state (state)
- INDEX idx_created_at (created_at)
- FOREIGN KEY (template_id) REFERENCES template_template(id)

---

### Bamboo Pipeline (流程引擎)

#### bamboo_pipelineinstance
**用途**: Pipeline 流程实例

| 字段 | 类型 | 说明 |
|------|------|------|
| id | INT | 主键 |
| instance_id | VARCHAR(64) | 实例 ID (UUID) |
| name | VARCHAR(255) | 流程名称 |
| start_time | DATETIME | 开始时间 |
| finish_time | DATETIME | 结束时间 |
| is_finished | BOOLEAN | 是否完成 |
| is_revoked | BOOLEAN | 是否撤销 |

**索引**:
- PRIMARY KEY (id)
- UNIQUE KEY uk_instance_id (instance_id)

#### bamboo_nodeinstance
**用途**: 节点执行实例

| 字段 | 类型 | 说明 |
|------|------|------|
| id | INT | 主键 |
| node_id | VARCHAR(64) | 节点 ID |
| pipeline_instance_id | VARCHAR(64) | 所属 Pipeline (外键) |
| name | VARCHAR(255) | 节点名称 |
| type | VARCHAR(64) | 节点类型 |
| state | VARCHAR(32) | 节点状态 |
| started_time | DATETIME | 开始时间 |
| finished_time | DATETIME | 结束时间 |
| error_message | TEXT | 错误信息 |

**节点类型**:
- `ServiceActivity` - 服务节点
- `SubProcess` - 子流程
- `ParallelGateway` - 并行网关
- `ConvergeGateway` - 汇聚网关
- `ExclusiveGateway` - 排他网关

**节点状态**:
- `READY` - 就绪
- `RUNNING` - 运行中
- `FINISHED` - 已完成
- `FAILED` - 失败
- `SUSPENDED` - 已暂停

**索引**:
- PRIMARY KEY (id)
- INDEX idx_node_id (node_id)
- INDEX idx_pipeline_instance_id (pipeline_instance_id)

#### bamboo_nodedata
**用途**: 节点输入输出数据

| 字段 | 类型 | 说明 |
|------|------|------|
| id | INT | 主键 |
| node_id | VARCHAR(64) | 节点 ID (外键) |
| inputs | LONGTEXT | 输入数据 (JSON) |
| outputs | LONGTEXT | 输出数据 (JSON) |

---

### Celery (任务队列)

#### celery_taskmeta
**用途**: Celery 任务元数据

| 字段 | 类型 | 说明 |
|------|------|------|
| id | INT | 主键 |
| task_id | VARCHAR(255) | 任务 ID |
| status | VARCHAR(50) | 任务状态 |
| result | LONGTEXT | 任务结果 (JSON) |
| date_done | DATETIME | 完成时间 |
| traceback | TEXT | 错误堆栈 |

**索引**:
- PRIMARY KEY (id)
- UNIQUE KEY uk_task_id (task_id)

#### django_celery_beat_periodictask
**用途**: 周期性任务定义

| 字段 | 类型 | 说明 |
|------|------|------|
| id | INT | 主键 |
| name | VARCHAR(255) | 任务名称 |
| task | VARCHAR(255) | 任务路径 |
| crontab_id | INT | Crontab 配置 (外键) |
| interval_id | INT | 间隔配置 (外键) |
| enabled | BOOLEAN | 是否启用 |

---

### Audit (审计日志)

#### audit_auditlog
**用途**: 操作审计日志

| 字段 | 类型 | 说明 |
|------|------|------|
| id | INT | 主键 |
| user | VARCHAR(64) | 操作用户 |
| action | VARCHAR(64) | 操作类型 |
| resource_type | VARCHAR(64) | 资源类型 |
| resource_id | VARCHAR(255) | 资源 ID |
| details | TEXT | 详细信息 (JSON) |
| created_at | DATETIME | 操作时间 |

**操作类型**:
- `CREATE` - 创建
- `UPDATE` - 更新
- `DELETE` - 删除
- `EXECUTE` - 执行

**索引**:
- PRIMARY KEY (id)
- INDEX idx_user (user)
- INDEX idx_action (action)
- INDEX idx_created_at (created_at)

---

## 📐 数据模型关系图

```
┌──────────────┐
│ space_space  │
└──────┬───────┘
       │ 1:N
       ├─────────────────┐
       │                 │
       ↓                 ↓
┌─────────────────┐  ┌──────────────┐
│template_template│  │  task_task   │
└────────┬────────┘  └──────┬───────┘
         │ 1:N              │ 1:1
         └─────────┬────────┘
                   ↓
         ┌──────────────────────┐
         │ bamboo_pipelineinstance │
         └──────────┬──────────────┘
                    │ 1:N
                    ↓
         ┌──────────────────┐
         │bamboo_nodeinstance│
         └──────────┬────────┘
                    │ 1:1
                    ↓
         ┌──────────────────┐
         │ bamboo_nodedata  │
         └──────────────────┘
```

---

## 🔧 数据库管理

### 迁移命令
```powershell
# 创建迁移文件
python manage.py makemigrations

# 应用迁移
$env:BKPAAS_ENVIRONMENT = "dev"
$env:APP_MODULE_NAME = "interface"
python manage.py migrate

# 查看迁移状态
python manage.py showmigrations
```

### 数据库备份
```bash
# 备份数据库
mysqldump -u root -p bkflow > bkflow_backup.sql

# 恢复数据库
mysql -u root -p bkflow < bkflow_backup.sql
```

### 清理测试数据
```sql
-- 清理任务数据
DELETE FROM task_task WHERE created_at < '2024-01-01';

-- 清理 Pipeline 实例
DELETE FROM bamboo_pipelineinstance WHERE start_time < '2024-01-01';

-- 清理 Celery 任务历史
DELETE FROM celery_taskmeta WHERE date_done < DATE_SUB(NOW(), INTERVAL 30 DAY);
```

---

## 📊 性能优化

### 索引建议
```sql
-- 为常用查询添加复合索引
CREATE INDEX idx_task_space_state ON task_task(space_id, state, created_at);
CREATE INDEX idx_template_space_deleted ON template_template(space_id, is_deleted);
```

### 查询优化
```python
# 使用 select_related 减少查询次数
tasks = Task.objects.select_related('template', 'space').filter(state='RUNNING')

# 使用 prefetch_related 优化多对多关系
spaces = Space.objects.prefetch_related('templates').all()

# 使用 only 只查询需要的字段
tasks = Task.objects.only('id', 'name', 'state').filter(space_id=2)
```

---

## 🔗 相关文档

- [系统架构](./01-architecture.md) - 了解数据流
- [业务领域模型](./02-domain.md) - 了解业务概念
- [API 文档](./06-apis.md) - API 与数据模型的关系

**Model 源码位置**: `bkflow/*/models.py`

---

**导航**: [←API文档](./06-apis.md) | [常用命令→](./08-scripts.md)
