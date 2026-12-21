import os
os.environ['DJANGO_SETTINGS_MODULE'] = 'config.dev'
os.environ['BKFLOW_MODULE_TYPE'] = 'interface'

import django
django.setup()

from django.test import RequestFactory
from bkflow.space.views import SpaceViewSet
from django.conf import settings

# 创建一个模拟请求
factory = RequestFactory()
request = factory.get('/api/space/')

# 模拟用户
from local_settings import FakeUser
request.user = FakeUser()

# 创建 ViewSet 实例
view = SpaceViewSet()
view.request = request
view.format_kwarg = None

# 获取 queryset
queryset = view.get_queryset()
print(f'ENABLE_MULTI_TENANT_MODE: {settings.ENABLE_MULTI_TENANT_MODE}')
print(f'Queryset count: {queryset.count()}')
print(f'Queryset SQL: {queryset.query}')

# 打印所有 Space
for space in queryset:
    print(f'Space: id={space.id}, name={space.name}, tenant_id={space.tenant_id}')
