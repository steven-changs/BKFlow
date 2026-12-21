# BKFlow 问题和待办事项

> 当前问题、已解决问题和待办事项

---

## 🔥 当前阻塞性问题

**无阻塞性问题**  
当前 Python 3.11 升级项目已 95% 完成，主要功能正常运行。

---

## 📝 已知问题

### 1. Django 5.x 兼容性问题
**优先级**: P2  
**状态**: ✅ 已解决  
**影响**: Django 4.2+ 中 choices 字段语法变化

**问题描述**:
```python
# Django 3.x 语法（已弃用）
status = models.CharField(choices=STATUS_CHOICES.items())

# Django 4.x+ 要求
status = models.CharField(choices=STATUS_CHOICES.choices)
```

**解决方案**: 已修复所有 Model 中的 choices 字段

**详细文档**: `.claude/issue/django-compatibility/DJANGO5_SET_CHOICES_FIX.md`

---

### 2. Celery Worker BROKER_URL 配置问题
**优先级**: P0  
**状态**: ✅ 已解决  
**影响**: Celery Worker 无法启动或任务无法执行

**问题描述**:
- 配置文件中使用 RabbitMQ: `amqp://guest:guest@localhost:5672/`
- 启动脚本中使用错误的应用路径: `-A blueapps.core.celery`
- 使用 eventlet 池在 Windows 上无法工作

**解决方案**:
1. 修改 `config/dev.py` 使用 Redis:
   ```python
   BROKER_URL = "redis://localhost:6379/0"
   ```
2. 修改启动命令:
   ```powershell
   celery -A config worker -Q celery,default,... -l info -P gevent -c 100
   ```

**详细文档**: 
- `.claude/memory/bkflow-celery-worker-fix.md`
- `.claude/issue/celery/CELERY_WORKER_SOLUTION.md`

---

### 3. 本地开发环境频繁 API 调用和数据库连接问题
**优先级**: P1  
**状态**: ✅ 已解决  
**影响**: MySQL "Too many connections" 错误

**问题描述**:
- 频繁调用 bk-login API 获取用户信息
- 中间件每次请求都查询数据库
- 导致数据库连接泄漏

**解决方案**:
创建 `local_settings.py`:
- 使用 `DisableLoginMiddleware` 和 `FakeUser`
- 禁用外部 API 调用
- 中间件不查询数据库

**详细文档**: 
- `owner/问题处理/本地开发环境频繁API调用和数据库连接问题.md`
- `.claude/issue/login-auth/INTERFACE_LOGIN_FIX_SUMMARY.md`

---

### 4. MCP 前端检测问题
**优先级**: P2  
**状态**: ✅ 已解决  
**影响**: `/startup status` 无法检测到前端服务

**问题描述**:
MCP 进程缓存了旧的技能代码，导致前端检测逻辑失效。

**解决方案**:
重启 Claude Code，MCP 重新加载技能代码。

**详细文档**: `.claude/memory/mcp-frontend-detection-fix.md`

---

### 5. Celery Worker 启动脚本输出重定向问题
**优先级**: P3  
**状态**: ✅ 已解决  
**影响**: 启动日志无法正常显示

**问题描述**:
PowerShell 脚本中 `>>` 重定向导致输出被截断或乱码。

**解决方案**:
移除输出重定向，直接在控制台显示日志。

**详细文档**: `.claude/memory/celery-worker-startup-fix.md`

---

## 📌 待办事项

### 高优先级 (P0/P1)

- [ ] **完成 Python 3.11 升级的完整功能验证测试**
  - 状态: 🔄 进行中
  - 负责人: 开发团队
  - 预计完成: 2024-12
  - 详细: [REQ-001](./03-requirements.md#req-001)

- [ ] **等待 PaaS 团队完成 KMS 集成框架**
  - 状态: ⏸️ 等待中
  - 负责人: 江凯龙 (PaaS 团队)
  - 预计开始: 待通知
  - 详细: [REQ-002](./03-requirements.md#req-002)

- [ ] **KMS 改造实施**
  - 状态: ⏸️ 等待中 (依赖上一项)
  - 任务:
    - [ ] 更新 blueapps SDK
    - [ ] 调用 `init_kms_credentials()`
    - [ ] 提供凭证清单给运维
    - [ ] 测试验证

- [ ] **流程防卡死优化**
  - 状态: 🔄 进行中
  - 任务:
    - [x] 修复 Celery Worker 配置
    - [ ] 添加节点超时检测
    - [ ] 实现自动重试机制
    - [ ] 任务健康检查

### 中优先级 (P2)

- [ ] **API 响应性能优化**
  - 分析慢查询
  - 添加数据库索引
  - 优化 ORM 查询

- [ ] **前端打包体积优化**
  - 代码分割
  - 按需加载
  - 图片压缩

- [ ] **数据库查询优化**
  - 使用 `select_related` 和 `prefetch_related`
  - 添加复合索引
  - 查询结果缓存

- [ ] **更新部署文档**
  - S-mart 包构建流程
  - 生产环境配置
  - 回滚流程

### 低优先级 (P3)

- [ ] **流程模板版本管理**
  - 模板历史记录
  - 版本对比
  - 版本回滚

- [ ] **流程执行历史对比**
  - 相同模板不同执行对比
  - 性能分析
  - 失败原因分析

- [ ] **更丰富的插件生态**
  - 数据库操作插件
  - 文件操作插件
  - 更多第三方服务集成

- [ ] **监控告警集成**
  - 接入蓝鲸监控
  - 自定义告警规则
  - 健康检查接口

- [ ] **日志聚合和分析**
  - 结构化日志
  - 日志查询界面
  - 错误统计

---

## 🐛 Bug 追踪

### 待修复

**无待修复 Bug**

### 已修复

详见"已知问题"部分的已解决问题。

---

## 💡 技术债务

### 需要重构的代码

- [ ] **中间件顺序依赖**
  - 当前: `DisableLoginMiddleware` 必须在最前面
  - 改进: 使用更健壮的中间件设计

- [ ] **环境变量管理**
  - 当前: 多个 .env 文件
  - 改进: 考虑使用 python-dotenv 或 django-environ

- [ ] **本地配置管理**
  - 当前: `local_settings.py` 不在版本控制
  - 改进: 提供 `local_settings.py.example` 模板

### 需要改进的文档

- [x] 启动流程文档 (已完成)
- [x] 技术决策记录 (已完成)
- [ ] API 详细文档（补充请求/响应示例）
- [ ] 插件开发指南
- [ ] 部署运维手册

---

## 🚀 功能请求

### 来自用户

**待补充**

### 来自开发团队

- [ ] 流程调试功能增强
- [ ] 节点执行可视化
- [ ] 更好的错误提示
- [ ] 批量任务执行

---

## 📊 问题统计

**总问题数**: 5  
**已解决**: 5  
**进行中**: 0  
**待处理**: 0

**按优先级**:
- P0 (关键): 0
- P1 (重要): 0
- P2 (一般): 0
- P3 (低): 0

**按类型**:
- Bug: 0
- 配置问题: 0
- 性能问题: 0
- 兼容性问题: 0

---

## 🔗 相关文档

- [需求追踪](./03-requirements.md) - 功能需求和技术升级
- [技术决策日志](./04-decisions.md) - 技术选型决策
- [变更记录](./05-changelog.md) - 版本历史

**详细问题文档位置**: `.claude/issue/`

---

**导航**: [←常用命令](./08-scripts.md) | [编码规范→](./10-conventions.md)
