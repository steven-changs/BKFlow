---
skill: 10-verify-code
description: 代码逻辑、架构、格式验证
---

# 10. 代码验证

## 技能目标
- 验证代码逻辑正确性
- 检查代码架构合理性
- 确保代码格式规范

## 执行步骤

### 10.1 代码逻辑验证

#### 自我代码审查清单
- [ ] 所有功能都已实现
- [ ] 边界条件已处理
- [ ] 异常情况已捕获
- [ ] 数据验证充分
- [ ] 业务逻辑正确

#### 关键逻辑检查
```python
# 检查点1: 输入验证
# - 是否验证了必填字段?
# - 是否验证了数据类型?
# - 是否验证了取值范围?

# 检查点2: 权限控制
# - 是否检查了用户权限?
# - 是否防止了越权访问?

# 检查点3: 数据一致性
# - 数据库操作是否使用事务?
# - 是否正确处理并发?

# 检查点4: 资源清理
# - 文件是否正确关闭?
# - 连接是否正确释放?
```

### 10.2 代码架构验证

#### 架构原则检查
- [ ] **单一职责**: 每个函数/类只做一件事
- [ ] **开闭原则**: 对扩展开放,对修改封闭
- [ ] **依赖倒置**: 依赖抽象而非具体实现
- [ ] **接口隔离**: 接口小而专注

#### 代码结构检查
```
✅ 好的结构:
- 模块职责清晰
- 函数长度适中(< 50行)
- 嵌套层级合理(< 4层)
- 重复代码已提取

❌ 需要重构:
- 超长函数(> 100行)
- 深层嵌套(> 5层)
- 大量重复代码
- 循环依赖
```

#### BKFlow 架构规范
- [ ] Interface/Engine 模块分离正确
- [ ] Celery 任务在 Engine 模块
- [ ] API 设计符合 RESTful
- [ ] 前端组件结构合理

### 10.3 代码格式验证

#### Python 代码格式
```powershell
# 使用 flake8 检查
pip install flake8
flake8 bkflow/<module>/ --max-line-length=120

# 使用 black 格式化(如果项目使用)
pip install black
black bkflow/<module>/ --check
```

#### JavaScript/Vue 代码格式
```powershell
# 进入前端目录
cd frontend

# 运行 ESLint
npm run lint

# 自动修复格式问题
npm run lint -- --fix
```

#### 代码格式清单
- [ ] 缩进一致(Python: 4空格, JS: 2空格)
- [ ] 行长度合理(< 120字符)
- [ ] 导入语句有序
- [ ] 空行使用恰当
- [ ] 命名规范一致

### 10.4 代码质量检查

#### 命名规范
```python
# Python 命名规范
class UserManager:           # 类: PascalCase
    def get_user_by_id():   # 函数: snake_case
        user_id = 1          # 变量: snake_case
        MAX_RETRY = 3        # 常量: UPPER_SNAKE_CASE
```

```javascript
// JavaScript 命名规范
class UserManager {}         // 类: PascalCase
function getUserById() {}    // 函数: camelCase
const userId = 1            // 变量: camelCase
const MAX_RETRY = 3         // 常量: UPPER_SNAKE_CASE
```

#### 注释质量
- [ ] 复杂逻辑有注释说明
- [ ] 公共API有文档字符串
- [ ] 注释与代码一致
- [ ] 没有注释掉的废代码

#### 代码复杂度
```powershell
# 使用 radon 检查复杂度
pip install radon
radon cc bkflow/<module>/ -s -a

# 目标: 保持复杂度 < 10
```

### 10.5 安全检查

#### 常见安全问题
- [ ] SQL注入防护: 使用 ORM 或参数化查询
- [ ] XSS防护: 前端输出转义
- [ ] CSRF防护: 使用 Django CSRF 中间件
- [ ] 敏感信息: 不在日志中输出密码/token
- [ ] 权限检查: API需要权限验证

#### 敏感数据处理
```python
# ❌ 错误: 明文记录密码
logger.info(f"User login: {username}, password: {password}")

# ✅ 正确: 不记录敏感信息
logger.info(f"User login: {username}")
```

### 10.6 性能检查

#### 常见性能问题
- [ ] N+1查询: 使用 select_related/prefetch_related
- [ ] 大列表操作: 使用生成器或分页
- [ ] 重复计算: 使用缓存
- [ ] 阻塞操作: 使用异步或 Celery

### 10.7 生成验证报告

创建验证报告:
```markdown
# 代码验证报告

## 逻辑验证
- [✅] 所有功能正确实现
- [✅] 边界条件已处理
- [✅] 异常处理完善

## 架构验证
- [✅] 模块职责清晰
- [✅] 代码结构合理
- [✅] 符合项目规范

## 格式验证
- [✅] Flake8: 0 errors
- [✅] ESLint: 0 errors
- [✅] 命名规范一致

## 安全检查
- [✅] 无安全漏洞
- [✅] 敏感信息已保护

## 性能检查
- [✅] 无明显性能问题
- [⚠️] 待优化: <描述>

## 问题清单
1. [已修复] <问题描述>
2. [待处理] <问题描述>
```

## 预期输出
- ✅ 代码逻辑正确
- ✅ 架构设计合理
- ✅ 格式规范一致
- ✅ 无明显安全/性能问题

## 下一步
执行 `/11-local-test` 进行本地测试
