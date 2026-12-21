"""
Django CSRF_TRUSTED_ORIGINS 功能引入时间线验证
"""

print("="*70)
print("Django CSRF_TRUSTED_ORIGINS 历史版本调查")
print("="*70)

timeline = """
Django 版本变更历史：

Django 3.1 (2020-08-04):
  - CSRF_TRUSTED_ORIGINS 首次引入
  - 但格式是域名，不需要协议前缀
  - 示例: ['example.com']

Django 4.0 (2021-12-07):
  ⚠️ BREAKING CHANGE:
  - CSRF_TRUSTED_ORIGINS 必须包含协议
  - 旧格式: ['example.com'] ❌ 不再有效
  - 新格式: ['https://example.com'] ✅ 必须
  - 如果不配置或格式错误 → 跨域 POST 请求 403

Django 3.2.x (LTS):
  - 3.2.0 发布: 2021-04-06
  - 3.2.25 发布: 2024-02-06
  - 仍使用旧格式（不强制协议）
  - 但 CSRF Origin 检查已经存在

关键问题：
  Django 3.2.25 是否强制要求 CSRF_TRUSTED_ORIGINS？

  答案: 取决于请求类型
  - 如果是"安全"的跨域请求（同源或 Referer 正确）→ 可能通过
  - 如果是"不安全"的跨域请求（Origin 头存在但不匹配）→ 403
"""

print(timeline)

print("\n" + "="*70)
print("验证建议")
print("="*70)

verification = """
需要验证的问题：

1. 容器内实际 Django 版本是 3.2.25 还是更高？
   检查: pip list | grep -i django

2. 前端请求是否携带 Origin 头？
   检查浏览器 Network 面板的请求头

3. Django 3.2.25 在什么条件下检查 CSRF_TRUSTED_ORIGINS？

可能的情况：

A. Django 3.2.25 + 无 CSRF_TRUSTED_ORIGINS + 有 Origin 头
   → 仍可能触发 403

B. Django 3.2.25 行为可能更宽松
   → 需要查看 Django 3.2.25 源码确认

C. 可能不是 Django 版本问题，而是：
   - 中间件配置变化
   - CORS 配置变化
   - nginx/网关配置变化
"""

print(verification)

print("\n" + "="*70)
print("需要进一步检查")
print("="*70)
print("""
请检查以下内容：

1. 容器内准确的 Django 版本：
   docker exec <container> python -c "import django; print(django.VERSION)"

2. 请求的实际头信息：
   - Origin 头是否存在
   - Referer 头是否存在
   - X-CSRFToken 头是否正确

3. 错误的完整堆栈信息：
   容器日志中应该有更详细的错误信息

4. 查看 Django 3.2.25 的 CSRF 中间件源码：
   检查 _check_origin 方法的实现
""")
