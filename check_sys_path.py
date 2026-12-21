import sys
import os

print("=" * 80)
print("CURRENT DIRECTORY:", os.getcwd())
print("=" * 80)
print("sys.path:")
for i, path in enumerate(sys.path):
    if 'BKFlow' in path or 'bkflow' in path.lower():
        print(f"  [{i}] *** {path}")
    else:
        print(f"  [{i}] {path}")
print("=" * 80)
