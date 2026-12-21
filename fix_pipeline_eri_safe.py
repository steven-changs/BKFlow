"""
安全版本 - 使用二进制读写保持编码
"""
import re

file_path = r"D:\program\env\bkflow_env\Lib\site-packages\pipeline\eri\models.py"

# 使用二进制模式读取，保持原始编码
with open(file_path, 'rb') as f:
    content = f.read()

print("原始文件大小:", len(content), "字节")

# 转换为字符串处理（尝试多种编码）
try:
    text = content.decode('utf-8')
    encoding = 'utf-8'
except:
    try:
        text = content.decode('gbk')
        encoding = 'gbk'
    except:
        text = content.decode('latin1')
        encoding = 'latin1'

print(f"检测到编码: {encoding}")

# 备份
with open(file_path + '.safe_backup', 'wb') as f:
    f.write(content)
print("已创建安全备份")

# 统计
model_count = len(re.findall(r'class \w+\(models\.Model\):', text))
app_label_count = len(re.findall(r'app_label', text))
print(f"\n当前状态: {model_count} 个模型, {app_label_count} 个 app_label")

# 简单策略：在文件末尾之前，为每个模型类手动插入
# 不使用复杂的正则，而是逐行处理

lines = text.split('\n')
new_lines = []
models_to_fix = ['Process', 'Node', 'State', 'Data', 'ExecutionData', 'CallbackData', 'ContextOutputs']
current_model = None
model_fixed = set()

for i, line in enumerate(lines):
    new_lines.append(line)

    # 检测模型类定义
    for model_name in models_to_fix:
        if line.strip().startswith(f'class {model_name}(models.Model):'):
            current_model = model_name
            print(f"找到模型: {model_name} at line {i+1}")
            break

    # 如果当前在某个模型内，且遇到空行后面是另一个class，插入Meta
    if current_model and current_model not in model_fixed:
        # 检查下一行
        if i+1 < len(lines):
            next_line = lines[i+1]
            # 如果下一行是空行，再下一行是class，说明当前模型结束
            if line.strip() == '' and next_line.strip() != '' and next_line.startswith('class '):
                # 在这里插入Meta类
                new_lines.append('')
                new_lines.append('    class Meta:')
                new_lines.append('        app_label = "pipeline.eri"')
                model_fixed.add(current_model)
                print(f"✅ 为 {current_model} 添加 Meta 类")
                current_model = None

# 保存
new_text = '\n'.join(new_lines)
with open(file_path, 'w', encoding=encoding) as f:
    f.write(new_text)

print(f"\n✅ 修复完成！使用编码: {encoding}")

# 验证
final_model_count = len(re.findall(r'class \w+\(models\.Model\):', new_text))
final_app_label_count = len(re.findall(r'app_label.*pipeline\.eri', new_text))

print(f"\n最终结果:")
print(f"  模型数量: {final_model_count}")
print(f"  app_label 数量: {final_app_label_count}")
print(f"  修复数量: {len(model_fixed)}")

if final_app_label_count >= 7:
    print("\n✅ 至少修复了7个模型！")
