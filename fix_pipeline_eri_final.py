"""
终极修复版 - 直接基于当前文件修改
"""
import re

file_path = r"D:\program\env\bkflow_env\Lib\site-packages\pipeline\eri\models.py"

# 读取当前文件
with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()

model_pattern = r'class \w+\(models\.Model\):'
model_count = len(re.findall(model_pattern, content))
app_label_count = len(re.findall(r'app_label', content))

print("原始状态:")
print(f"  模型数量: {model_count}")
print(f"  app_label 数量: {app_label_count}")

# 创建新备份
with open(file_path + '.before_final_fix', 'w', encoding='utf-8') as f:
    f.write(content)
print("\n已创建备份: " + file_path + '.before_final_fix')

# 逐行处理
lines = content.split('\n')
new_lines = []
i = 0

while i < len(lines):
    line = lines[i]
    new_lines.append(line)

    # 情况1: 找到 objects = xxxManager() 行
    if re.match(r'^\s+objects = \w+Manager\(\)\s*$', line):
        # 看下面几行是否有 class Meta
        j = i + 1
        found_meta = False
        found_next_class = False

        while j < len(lines) and j < i + 10:
            if re.search(r'class Meta:', lines[j]):
                found_meta = True
                break
            if re.match(r'^class \w+', lines[j]):
                found_next_class = True
                break
            if lines[j].strip() == '':
                j += 1
                continue
            break

        # 如果没有 Meta 且不是立即遇到下一个类，添加 Meta
        if not found_meta and not found_next_class:
            new_lines.append('')
            new_lines.append('    class Meta:')
            new_lines.append('        app_label = "pipeline.eri"')
            print(f"✅ 在行 {i+1} (objects = ...) 后添加 Meta 类")

    # 情况2: 找到 class Meta: 行
    elif re.match(r'^\s+class Meta:\s*$', line):
        # 检查这个 Meta 类里是否有 app_label
        j = i + 1
        has_app_label = False
        indent = '        '  # 默认缩进

        while j < len(lines):
            if re.match(r'^\s+\w+.*=', lines[j]):
                # 这是 Meta 类的属性
                if 'app_label' in lines[j]:
                    has_app_label = True
                    break
                # 获取缩进
                match = re.match(r'^(\s+)', lines[j])
                if match:
                    indent = match.group(1)
            elif re.match(r'^\s+class ', lines[j]) or re.match(r'^class ', lines[j]):
                # 遇到下一个类定义
                break
            elif lines[j].strip() == '':
                # 空行，继续
                j += 1
                continue
            else:
                # 其他内容，结束
                break
            j += 1

        if not has_app_label:
            new_lines.append(f'{indent}app_label = "pipeline.eri"')
            print(f"✅ 在行 {i+1} (class Meta:) 中添加 app_label")

    i += 1

# 保存
result = '\n'.join(new_lines)
with open(file_path, 'w', encoding='utf-8') as f:
    f.write(result)

print("\n✅ 修复完成！")

# 最终验证
final_model_count = len(re.findall(model_pattern, result))
final_app_label_count = len(re.findall(r'app_label.*pipeline\.eri', result))

print(f"\n最终结果:")
print(f"  模型数量: {final_model_count}")
print(f"  app_label 数量: {final_app_label_count}")

if final_app_label_count >= final_model_count:
    print("\n✅✅✅ 所有模型都已添加 app_label！")
else:
    diff = final_model_count - final_app_label_count
    print(f"\n⚠️ 还差 {diff} 个")

