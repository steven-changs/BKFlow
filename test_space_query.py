import os
os.environ['DJANGO_SETTINGS_MODULE'] = 'config.dev'
os.environ['BKFLOW_MODULE_TYPE'] = 'interface'

import django
django.setup()

from bkflow.space.models import Space
from django.conf import settings

print(f'ENABLE_MULTI_TENANT_MODE: {settings.ENABLE_MULTI_TENANT_MODE}')
print(f'Space count: {Space.objects.filter(is_deleted=False).count()}')
spaces = Space.objects.filter(is_deleted=False).values('id', 'name', 'tenant_id')
for space in spaces:
    print(f'Space: {space}')
