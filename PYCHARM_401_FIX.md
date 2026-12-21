# PyCharm 配置更新和 401 认证问题解决方案

## 问题描述

启动服务后访问以下 API 返回 401 Unauthorized：
- `https://localhost:9007/api/bk_plugin/is_manager/`
- `https://localhost:9007/is_admin_user/`

## 根本原因

1. **缺少环境变量**：PyCharm 配置中缺少 `BKFLOW_DEFAULT_CALLBACK_KEY`
2. **中间件未生效**：`DisableLoginMiddleware` 可能没有正确插入到中间件链中
3. **认证未跳过**：`local_settings.py` 中的认证跳过配置需要确保生效

## 解决方案

### 1. 更新 PyCharm 配置文件

已更新以下文件，添加了 `BKFLOW_DEFAULT_CALLBACK_KEY`：
- ✅ `.idea/runConfigurations/1__Interface__8000_.xml`

需要更新其他配置文件：
- `.idea/runConfigurations/2__Engine__8001_.xml`
- `.idea/runConfigurations/3__Celery_Worker.xml`
- `.idea/runConfigurations/4__Celery_Beat.xml`

### 2. 使用推荐的启动配置

**推荐使用 "1-ENV. Interface (8000)" 配置**：
- 自动加载环境变量
- 配置简单
- 已包含所有必需的变量

### 3. 确保 local_settings.py 配置生效

`local_settings.py` 已包含以下配置：

#### a. FakeUser 配置
```python
class FakeUser:
    is_authenticated = True
    is_staff = True
    is_superuser = True  # 确保 is_admin_user 返回 True
    is_active = True
    username = 'admin'
    pk = 1
    id = 1
    tenant_id = 'default'
```

#### b. DisableLoginMiddleware
```python
class DisableLoginMiddleware:
    def __call__(self, request):
        request.user = _FAKE_USER  # 所有请求使用 admin 用户
        response = self.get_response(request)
        return response
```

#### c. 认证配置
```python
IS_AJAX_PLAIN_MODE = True
LOGIN_EXEMPT_WHITE_LIST = ['*']
AUTHENTICATION_BACKENDS = []
```

### 4. 验证中间件配置

启动服务时查看日志，确保以下信息出现：

```
[local_settings] ✅ 中间件配置成功
[DisableLoginMiddleware] 已初始化 - 使用 FakeUser，不查询数据库
```

如果看到：
```
[local_settings] ⚠️ MIDDLEWARE 尚未初始化，跳过中间件配置
```

说明中间件没有生效，需要手动配置。

## 手动配置中间件（备选方案）

如果自动配置失败，在 `config/dev.py` 末尾添加：

```python
# 在文件最后添加
try:
    from local_settings import setup_middleware
    setup_middleware()
    print("[config.dev] DisableLoginMiddleware 已配置")
except Exception as e:
    print(f"[config.dev] 中间件配置失败: {e}")
```

## 测试认证是否生效

### 方法一：通过浏览器测试

1. 启动服务
2. 访问：http://localhost:8000/is_admin_user/
3. 预期结果：
```json
{
    "result": true,
    "data": {
        "is_admin": true,
        "is_space_superuser": false
    },
    "message": ""
}
```

### 方法二：使用 curl 测试

```bash
curl http://localhost:8000/is_admin_user/
```

### 方法三：检查日志

启动后每个请求应该显示：
```
[DisableLoginMiddleware] request.user.is_superuser=True, type=FakeUser
```

## 更新所有 PyCharm 配置

创建一个脚本来批量更新配置文件：

```python
import os
import xml.etree.ElementTree as ET

config_dir = '.idea/runConfigurations'
files = [
    '1__Interface__8000_.xml',
    '2__Engine__8001_.xml',
    '3__Celery_Worker.xml',
    '4__Celery_Beat.xml'
]

for file in files:
    file_path = os.path.join(config_dir, file)
    if os.path.exists(file_path):
        tree = ET.parse(file_path)
        root = tree.getroot()
        
        # 查找 envs 节点
        envs = root.find('.//envs')
        if envs is not None:
            # 检查是否已存在
            exists = False
            for env in envs.findall('env'):
                if env.get('name') == 'BKFLOW_DEFAULT_CALLBACK_KEY':
                    exists = True
                    break
            
            # 如果不存在，添加
            if not exists:
                new_env = ET.Element('env')
                new_env.set('name', 'BKFLOW_DEFAULT_CALLBACK_KEY')
                new_env.set('value', 'jbSH1_3PFsM8WRZZpUXJPhlJuvuA44A7Ov0nPhFk5ZY=')
                
                # 在 APP_INTERNAL_TOKEN 之后插入
                for i, env in enumerate(envs.findall('env')):
                    if env.get('name') == 'APP_INTERNAL_TOKEN':
                        envs.insert(i + 1, new_env)
                        break
                
                tree.write(file_path, encoding='utf-8', xml_declaration=True)
                print(f'✅ 已更新: {file}')
            else:
                print(f'⏭️  跳过（已存在）: {file}')
        else:
            print(f'❌ 未找到 envs 节点: {file}')
    else:
        print(f'❌ 文件不存在: {file}')
```

## 常见问题排查

### Q1: 仍然返回 401
**排查步骤：**
1. 检查 `local_settings.py` 是否在 `config/dev.py` 中被导入
2. 检查启动日志中是否有 `[DisableLoginMiddleware]` 相关信息
3. 确认 `MIDDLEWARE` 中包含 `local_settings.DisableLoginMiddleware`

### Q2: 中间件配置失败
**解决方案：**
1. 在 `config/dev.py` 末尾手动调用 `setup_middleware()`
2. 或者直接修改 `config/dev.py` 中的 `MIDDLEWARE` 元组

### Q3: FakeUser 没有 tenant_id 属性
**解决方案：**
`local_settings.py` 中的 `FakeUser` 已包含 `tenant_id = 'default'`

### Q4: 前端访问 https://localhost:9007 但后端在 8000
**说明：**
- 前端运行在 9007 端口（配置 5）
- 后端 API 运行在 8000 端口（配置 1）
- 前端通过代理转发请求到后端

## 推荐的开发流程

1. ✅ 使用 "1-ENV. Interface (8000)" 启动后端
2. ✅ 使用 "5. Frontend (9007)" 启动前端
3. ✅ 访问 https://localhost:9007
4. ✅ 前端通过代理访问后端 API

## 注意事项

1. **仅用于本地开发**：这些配置跳过了所有认证，仅限本地开发使用
2. **不要提交到版本控制**：`local_settings.py` 已在 `.gitignore` 中
3. **生产环境**：生产环境使用正常的认证流程，不会加载 `local_settings.py`

## 环境变量对比

### ENV 配置 vs 完整配置

| 特性 | 1-ENV. Interface | 1. Interface |
|------|-----------------|--------------|
| 环境变量加载 | 自动（脚本） | 手动（PyCharm） |
| 配置文件 | `run_interface_with_env.py` | `manage.py` |
| 维护成本 | 低 | 高 |
| 推荐度 | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ |

## 下一步

1. 重启 PyCharm 中的服务
2. 检查启动日志
3. 测试 API 是否返回 200
4. 如果还有问题，检查浏览器控制台的完整错误信息
