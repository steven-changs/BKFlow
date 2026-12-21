"""
新策略：在每个 models.Model 类的最后添加 Meta（如果没有的话）
"""
import re

file_path = r"D:\program\env\bkflow_env\Lib\site-packages\pipeline\eri\models.py"

with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()

# 使用正则表达式找到每个模型类，并在类结束前添加 Meta
# 策略：找到 class XXX(models.Model): 到下一个 class 或 EOF 之间，如果没有 Meta 就添加

def add_meta_to_model(match):
    model_def = match.group(0)

    # 检查是否已有 app_label
    if 'app_label' in model_def:
        return model_def

    # 检查是否有 class Meta
    if re.search(r'^\s+class Meta:', model_def, re.MULTILINE):
        # 有 Meta 但没有 app_label，在 Meta 类第一行后添加
        lines = model_def.split('\n')
        new_lines = []
        for i, line in enumerate(lines):
            new_lines.append(line)
            if re.match(r'^\s+class Meta:\s*$', line):
                # 获取下一行的缩进
                if i+1 < len(lines) and lines[i+1].strip():
                    indent_match = re.match(r'^(\s+)', lines[i+1])
                    indent = indent_match.group(1) if indent_match else '        '
                else:
                    indent = '        '
                new_lines.append(f'{indent}app_label = "pipeline.eri"')
                print(f"✅ 在现有 Meta 类中添加 app_label")
                break
        return '\n'.join(new_lines)
    else:
        # 没有 Meta 类，在类的最后添加一个
        # 在最后一个非空行前插入 Meta 类
        lines = model_def.split('\n')
        # 找到最后一个有内容的行（不是空行也不是下一个class）
        insert_pos = len(lines)
        for i in range(len(lines)-1, -1, -1):
            if lines[i].strip() and not lines[i].startswith('class '):
                insert_pos = i + 1
                break

        lines.insert(insert_pos, '')
        lines.insert(insert_pos+1, '    class Meta:')
        lines.insert(insert_pos+2, '        app_label = "pipeline.eri"')
        print(f"✅ 添加新的 Meta 类")
        return '\n'.join(lines)

# 匹配每个模型类（从 class 到下一个 class 或文件结束）
pattern = r'(class \w+\(models\.Model\):.*?)(?=\nclass |\Z)'
new_content = re.sub(pattern, add_meta_to_model, content, flags=re.DOTALL)

# 保存
with open(file_path, 'w', encoding='utf-8') as f:
    f.write(new_content)

print("\n✅ 处理完成！")

# 验证
model_count = len(re.findall(r'class \w+\(models\.Model\):', new_content))
app_label_count = len(re.findall(r'app_label.*=.*pipeline\.eri', new_content))

print(f"\n最终结果:")
print(f"  模型数量: {model_count}")
print(f"  app_label 数量: {app_label_count}")

if app_label_count >= model_count:
    print("\n✅✅✅ 成功！所有模型都已添加 app_label！")
else:
    print(f"\n还差 {model_count - app_label_count} 个")
