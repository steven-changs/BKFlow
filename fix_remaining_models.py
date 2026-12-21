"""
修复文件末尾的 LogEntry 和其他可能遗漏的模型
"""
import re

file_path = r"D:\program\env\bkflow_env\Lib\site-packages\pipeline\eri\models.py"

with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()

print("文件总行数:", len(content.split('\n')))

# 查找所有模型类
models = re.findall(r'class (\w+)\(models\.Model\):', content)
print(f"\n找到 {len(models)} 个模型:")
for i, model in enumerate(models, 1):
    print(f"  {i}. {model}")

# 检查每个模型是否有 app_label
models_without_app_label = []
for model in models:
    # 提取模型定义到下一个class或文件结尾
    pattern = rf'class {model}\(models\.Model\):.*?(?=\nclass |\Z)'
    match = re.search(pattern, content, re.DOTALL)
    if match:
        model_def = match.group(0)
        if 'app_label' not in model_def:
            models_without_app_label.append(model)
            print(f"\n❌ {model} 缺少 app_label")

if not models_without_app_label:
    print("\n✅ 所有模型都有 app_label")
else:
    print(f"\n需要修复 {len(models_without_app_label)} 个模型")

    # 为每个缺少 app_label 的模型添加
    for model in models_without_app_label:
        # 找到模型定义
        pattern = rf'(class {model}\(models\.Model\):.*?)((?=\nclass )|(?=\Z))'

        def add_meta(match):
            model_content = match.group(1)
            next_part = match.group(2)

            # 检查是否已有 Meta
            if re.search(r'class Meta:', model_content):
                # 有 Meta，在第一个属性前添加 app_label
                lines = model_content.split('\n')
                new_lines = []
                meta_found = False
                for line in lines:
                    new_lines.append(line)
                    if 'class Meta:' in line and not meta_found:
                        new_lines.append('        app_label = "pipeline.eri"')
                        meta_found = True
                        print(f"✅ 在 {model} 的 Meta 类中添加 app_label")
                return '\n'.join(new_lines) + next_part
            else:
                # 没有 Meta，在最后添加
                # 在模型结束前添加空行和 Meta 类
                result = model_content.rstrip() + '\n\n    class Meta:\n        app_label = "pipeline.eri"\n' + next_part
                print(f"✅ 为 {model} 添加 Meta 类")
                return result

        content = re.sub(pattern, add_meta, content, flags=re.DOTALL)

    # 保存
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)

    print("\n✅ 修复完成！")

    # 验证
    final_count = len(re.findall(r'app_label.*=.*pipeline\.eri', content))
    print(f"\n最终 app_label 数量: {final_count}")
