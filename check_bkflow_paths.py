import sys
import os
from pathlib import Path

# Check all paths that could contain bkflow
print("=" * 80)
print("Checking for bkflow directories in sys.path:")
for path in sys.path:
    bkflow_path = Path(path) / "bkflow"
    if bkflow_path.exists():
        print(f"\n  Found: {bkflow_path}")
        template_path = bkflow_path / "template"
        if template_path.exists():
            print(f"    -> Has template subdirectory")
            init_file = template_path / "__init__.py"
            print(f"    -> Has __init__.py: {init_file.exists()}")

print("\n" + "=" * 80)
print("Checking parent directories:")
current = Path.cwd()
for parent in [current] + list(current.parents):
    print(f"\n  {parent}")
    if (parent / "bkflow").exists():
        print(f"    -> Contains bkflow directory")

print("\n" + "=" * 80)
