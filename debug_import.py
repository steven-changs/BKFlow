import sys
import os

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "settings")

print("=" * 80)
print("Before Django setup:")
print("sys.path entries with BKFlow:")
for path in sys.path:
    if 'BKFlow' in path:
        print(f"  - {path}")
print("=" * 80)

# Try to import the problematic module
try:
    import bkflow.template
    print("\nImported bkflow.template successfully")
    print(f"Module __path__: {bkflow.template.__path__}")
    print(f"Module __file__: {getattr(bkflow.template, '__file__', 'N/A')}")
except Exception as e:
    print(f"\nError importing bkflow.template: {e}")

print("=" * 80)

# Now try Django setup
try:
    import django
    django.setup()
    print("\nDjango setup successful!")
except Exception as e:
    print(f"\nDjango setup failed: {e}")
    import traceback
    traceback.print_exc()
