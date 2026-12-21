"""
修复 pipeline.eri.models 中缺少 app_label 的问题
"""
import re

file_path = r"D:\program\env\bkflow_env\Lib\site-packages\pipeline\eri\models.py"

# 读取文件
with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()

# 备份
with open(file_path + '.backup2', 'w', encoding='utf-8') as f:
    f.write(content)
print("已创建备份: " + file_path + '.backup2')

# 方法1: 为已有 Meta 类但没有 app_label 的添加
# 查找 class Meta: 后面没有 app_label 的情况
pattern1 = r'(    class Meta:\n)(        (?!app_label))'
replacement1 = r'\1        app_label = "pipeline.eri"\n\2'
content = re.sub(pattern1, replacement1, content)

# 方法2: 为没有 Meta 类的模型添加（在 objects = xxxManager() 后）
# 查找 objects = xxxManager() 后面不是 class Meta 的情况
pattern2 = r'(    objects = \w+Manager\(\)\n)(\n(?!    class Meta:))'
replacement2 = r'\1\n    class Meta:\n        app_label = "pipeline.eri"\n'
content = re.sub(pattern2, replacement2, content)

# 保存
with open(file_path, 'w', encoding='utf-8') as f:
    f.write(content)

print("✅ 修复完成！")

# 验证
model_count = len(re.findall(r'class \w+\(models\.Model\):', content))
app_label_count = len(re.findall(r'app_label = ["\']pipeline\.eri["\']', content))

print(f"\n验证结果:")
print(f"模型数量: {model_count}")
print(f"app_label 数量: {app_label_count}")

if app_label_count >= model_count:
    print("✅ 所有模型都已添加 app_label！")
else:
    print(f"⚠️  还有 {model_count - app_label_count} 个模型需要处理")
