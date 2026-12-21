import sys
import os

os.chdir("D:\\program\\project\\BAK1\\BKFlow")

print("=" * 80)
print("sys.path before any modification:")
for i, path in enumerate(sys.path):
    print(f"  [{i}] {path}")

print("\n" + "=" * 80)
print("Checking for duplicates:")
seen = {}
for i, path in enumerate(sys.path):
    normalized = os.path.normpath(path).lower()
    if normalized in seen:
        print(f"  DUPLICATE: [{i}] {path} (same as [{seen[normalized]}])")
    else:
        seen[normalized] = i

print("\n" + "=" * 80)
print("Paths containing BKFlow:")
for i, path in enumerate(sys.path):
    if 'bkflow' in path.lower():
        print(f"  [{i}] {path}")

print("\n" + "=" * 80)
