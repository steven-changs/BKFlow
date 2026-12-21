"""
修复 pipeline.eri.models 中缺少 app_label 的问题 - 改进版
"""
import re

file_path = r"D:\program\env\bkflow_env\Lib\site-packages\pipeline\eri\models.py"

# 读取文件
with open(file_path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

# 备份
with open(file_path + '.backup3', 'w', encoding='utf-8') as f:
    f.writelines(lines)
print("已创建备份: " + file_path + '.backup3')

new_lines = []
i = 0
modified_count = 0

while i < len(lines):
    line = lines[i]
    new_lines.append(line)

    # 检查是否是 objects = xxxManager()
    if re.match(r'^\s+objects = \w+Manager\(\)\s*$', line):
        # 检查接下来几行是否有 class Meta
        has_meta = False
        for j in range(i+1, min(i+5, len(lines))):
            if re.match(r'^\s+class Meta:', lines[j]):
                has_meta = True
                break
            if re.match(r'^class ', lines[j]):  # 遇到下一个类定义
                break

        # 如果没有 Meta 类，添加一个
        if not has_meta:
            new_lines.append('\n')
            new_lines.append('    class Meta:\n')
            new_lines.append('        app_label = "pipeline.eri"\n')
            modified_count += 1
            print(f"✅ 在第 {i+1} 行后添加 Meta 类")

    # 检查是否是 class Meta: 且下一行没有 app_label
    if re.match(r'^\s+class Meta:\s*$', line):
        # 检查 Meta 类中是否已有 app_label
        has_app_label = False
        j = i + 1
        while j < len(lines) and re.match(r'^\s+\w+', lines[j]) and not re.match(r'^class ', lines[j]):
            if 'app_label' in lines[j]:
                has_app_label = True
                break
            j += 1

        # 如果没有 app_label，添加
        if not has_app_label:
            # 下一行应该是 Meta 类的内容，获取缩进
            if i+1 < len(lines):
                next_line = lines[i+1]
                if re.match(r'^(\s+)\w+', next_line):
                    indent = re.match(r'^(\s+)', next_line).group(1)
                else:
                    indent = '        '
            else:
                indent = '        '

            new_lines.append(f'{indent}app_label = "pipeline.eri"\n')
            modified_count += 1
            print(f"✅ 在第 {i+1} 行的 Meta 类中添加 app_label")

    i += 1

# 保存
with open(file_path, 'w', encoding='utf-8') as f:
    f.writelines(new_lines)

print(f"\n✅ 修复完成！共修改 {modified_count} 处")

# 验证
with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()

model_count = len(re.findall(r'class \w+\(models\.Model\):', content))
app_label_count = len(re.findall(r'app_label = ["\']pipeline\.eri["\']', content))

print(f"\n验证结果:")
print(f"模型数量: {model_count}")
print(f"app_label 数量: {app_label_count}")

if app_label_count >= model_count:
    print("✅ 所有模型都已添加 app_label！")
else:
    print(f"⚠️  还有 {model_count - app_label_count} 个模型需要处理")
