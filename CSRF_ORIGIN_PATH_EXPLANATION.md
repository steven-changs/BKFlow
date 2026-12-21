"""
验证 CSRF_TRUSTED_ORIGINS 的匹配规则
Django 如何处理带路径前缀的应用
"""

print("="*70)
print("Django CSRF_TRUSTED_ORIGINS 匹配规则")
print("="*70)

explanation = """
## Django CSRF Origin 检查机制

### 1. Origin 头的内容

浏览器发送的 Origin 头 **只包含协议和域名，不包含路径**：

```
实际访问: https://apps.paas3-dev.bktencent.com/bkflow-eng-svc/api/test/
浏览器 Origin 头: https://apps.paas3-dev.bktencent.com
```

这是 HTTP 标准的 Origin 头规范（RFC 6454）。

### 2. CSRF_TRUSTED_ORIGINS 配置

Django 比对的是 Origin 头（只有域名），不是完整 URL：

```python
# ✅ 正确配置
CSRF_TRUSTED_ORIGINS = [
    "https://apps.paas3-dev.bktencent.com",
]

# ❌ 错误配置（不需要路径）
CSRF_TRUSTED_ORIGINS = [
    "https://apps.paas3-dev.bktencent.com/bkflow-eng-svc/",
]
```

### 3. 路径前缀的处理

应用的路径前缀（如 `/bkflow-eng-svc/`）由以下配置处理：

- `SITE_URL` - 应用根路径
- `FORCE_SCRIPT_NAME` - URL 路由前缀
- nginx/网关配置 - 路由转发

这些与 CSRF_TRUSTED_ORIGINS 无关。

---

## 验证示例

假设应用部署在: https://apps.paas3-dev.bktencent.com/bkflow-eng-svc/

### 请求流程

```
1. 前端页面: https://apps.paas3-dev.bktencent.com/bkflow-eng-svc/
2. 发送 POST: https://apps.paas3-dev.bktencent.com/bkflow-eng-svc/api/test/
3. 浏览器自动添加 Origin 头: https://apps.paas3-dev.bktencent.com
4. Django CSRF 中间件检查:
   - 读取 Origin 头: https://apps.paas3-dev.bktencent.com
   - 比对 CSRF_TRUSTED_ORIGINS: ["https://apps.paas3-dev.bktencent.com"]
   - 匹配成功 ✅
```

### Django 源码简化版

```python
def _check_origin(request):
    request_origin = request.META.get('HTTP_ORIGIN')  # 只有域名
    
    for trusted_origin in CSRF_TRUSTED_ORIGINS:
        if request_origin == trusted_origin:
            return True
    
    return False
```

---

## 结论

✅ **当前配置是正确的**

```python
CSRF_TRUSTED_ORIGINS = [
    "https://apps.paas3-dev.bktencent.com",
]
```

这个配置会匹配所有来自该域名的请求，无论路径是什么：
- ✅ /bkflow-eng-svc/api/test/
- ✅ /bkflow-eng-svc/task_admin/get_tasks_states/
- ✅ /any/other/path/

---

## 如果仍然出现 403 错误

可能的原因：

1. **配置未生效**
   - 检查是否重新部署
   - 检查容器是否使用了新配置

2. **Origin 头不匹配**
   - 实际 Origin 可能不是你预期的
   - 需要查看实际请求的 Origin 头

3. **其他 CSRF 问题**
   - CSRF token 无效
   - Cookie 设置问题
   - 中间件顺序问题

## 如何验证

查看实际请求的 Origin 头：

```javascript
// 浏览器控制台 Network 面板
// 找到返回 403 的请求
// 查看 Request Headers → Origin
```

应该看到：
```
Origin: https://apps.paas3-dev.bktencent.com
```

如果 Origin 头与配置不匹配，那就需要调整配置。
"""

print(explanation)

print("\n" + "="*70)
print("总结")
print("="*70)
print("""
你的疑问: 应用在 /bkflow-eng-svc/ 路径下，配置是否需要包含路径？

答案: ❌ 不需要

原因: Origin 头只包含 "协议://域名"，不包含路径

当前配置: ✅ 完全正确

如果仍有问题: 需要查看实际请求的 Origin 头内容
""")
