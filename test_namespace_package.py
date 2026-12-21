import sys
import os

os.chdir("D:\\program\\project\\BAK1\\BKFlow")
sys.path.insert(0, "D:\\program\\project\\BAK1\\BKFlow")

print("=" * 80)
print("WORKING DIRECTORY:", os.getcwd())
print("=" * 80)

# Import the module
import bkflow.template
print("\nInitial import of bkflow.template:")
print(f"  __path__: {bkflow.template.__path__}")
print(f"  __path__ items: {list(bkflow.template.__path__)}")

# Now try what Django does - it tries to get the module path
try:
    from django.apps.config import AppConfig

    # This is what Django does internally
    app_module = bkflow.template
    print("\nDjango AppConfig trying to determine path:")

    # This is the problematic code from django.apps.config.AppConfig._path_from_module
    paths = list(getattr(app_module, '__path__', []))
    print(f"  Module __path__ list: {paths}")

    if len(paths) != 1:
        print(f"  ERROR: Multiple paths found! Django will fail here.")
        print(f"  Django expects exactly 1 path, but found {len(paths)}")
    else:
        print(f"  OK: Single path found")

except Exception as e:
    print(f"\nError: {e}")
    import traceback
    traceback.print_exc()

print("=" * 80)
