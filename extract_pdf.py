import fitz  # PyMuPDF
import sys

pdf_path = r"D:\program\project\BAK1\BKFlow\.codecc\需求\10、全局变量配置\全局配置title_footer_logo_favicon_产品名称可修改.pdf"
output_path = r"D:\program\project\BAK1\BKFlow\.codecc\需求\10、全局变量配置\全局配置title_footer_logo_favicon_产品名称可修改.txt"

try:
    # 打开PDF文件
    doc = fitz.open(pdf_path)

    # 提取所有页面的文本
    full_text = []
    for page_num in range(len(doc)):
        page = doc[page_num]
        text = page.get_text()
        full_text.append(f"=== 第 {page_num + 1} 页 ===\n\n{text}\n")

    # 保存为文本文件
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(full_text))

    print(f"成功提取PDF内容到: {output_path}")
    print(f"总共 {len(doc)} 页")

    doc.close()
except Exception as e:
    print(f"错误: {e}")
    sys.exit(1)
