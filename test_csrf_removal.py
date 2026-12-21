"""
临时移除 CSRF_TRUSTED_ORIGINS 配置用于测试
"""
import re

config_file = 'config/stag.py'

# 读取配置
with open(config_file, 'r', encoding='utf-8') as f:
    content = f.read()

# 注释掉 CSRF_TRUSTED_ORIGINS 配置
pattern = r'(CSRF_TRUSTED_ORIGINS\s*=\s*\[.*?\])'
modified = re.sub(pattern, r'# 临时注释用于测试\n# \1', content, flags=re.DOTALL)

# 保存修改后的配置
with open(config_file, 'w', encoding='utf-8') as f:
    f.write(modified)

print(f"✓ 已临时注释 {config_file} 中的 CSRF_TRUSTED_ORIGINS")
print("测试完成后请运行: git checkout config/stag.py 恢复配置")
