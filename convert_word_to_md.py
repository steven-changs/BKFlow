"""
Word 文档转 Markdown 脚本
保留图片并使用相对路径
"""
import os
from docx import Document
from docx.oxml.text.paragraph import CT_P
from docx.oxml.table import CT_Tbl
from docx.table import _Cell, Table
from docx.text.paragraph import Paragraph
from docx.document import Document as DocumentType
import re

def extract_images_from_docx(doc_path, image_dir):
    """从 Word 文档中提取图片"""
    from docx import Document
    import zipfile
    from PIL import Image
    import io

    # 确保图片目录存在
    os.makedirs(image_dir, exist_ok=True)

    # Word 文档实际上是一个 zip 文件
    image_count = 0
    image_mapping = {}

    try:
        with zipfile.ZipFile(doc_path, 'r') as zip_ref:
            # 查找所有图片文件
            for file_info in zip_ref.filelist:
                if file_info.filename.startswith('word/media/'):
                    # 提取图片
                    image_data = zip_ref.read(file_info.filename)

                    # 获取文件扩展名
                    ext = os.path.splitext(file_info.filename)[1]
                    if not ext:
                        # 尝试从数据判断格式
                        try:
                            img = Image.open(io.BytesIO(image_data))
                            ext = '.' + img.format.lower()
                        except:
                            ext = '.png'

                    # 保存图片
                    image_count += 1
                    image_filename = f'image{image_count}{ext}'
                    image_path = os.path.join(image_dir, image_filename)

                    with open(image_path, 'wb') as f:
                        f.write(image_data)

                    # 记录映射关系
                    original_name = os.path.basename(file_info.filename)
                    image_mapping[original_name] = image_filename
                    print(f"提取图片: {original_name} -> {image_filename}")

    except Exception as e:
        print(f"提取图片时出错: {e}")

    return image_mapping, image_count

def has_image_in_paragraph(paragraph):
    """检查段落是否包含图片"""
    # 检查段落的 XML 中是否包含图片元素
    for run in paragraph.runs:
        # 检查多种图片标记
        xml_str = run._element.xml.decode('utf-8') if isinstance(run._element.xml, bytes) else str(run._element.xml)
        if any(tag in xml_str for tag in ['<w:drawing', '<pic:pic', '<v:imagedata', '<w:pict']):
            return True
    return False

def convert_paragraph_to_md(paragraph, image_counter):
    """将段落转换为 Markdown"""
    text = paragraph.text.strip()

    # 检查是否是标题
    style = paragraph.style.name.lower()

    if 'heading 1' in style:
        return f"# {text}\n\n", image_counter
    elif 'heading 2' in style:
        return f"## {text}\n\n", image_counter
    elif 'heading 3' in style:
        return f"### {text}\n\n", image_counter
    elif 'heading 4' in style:
        return f"#### {text}\n\n", image_counter
    elif 'heading 5' in style:
        return f"##### {text}\n\n", image_counter
    elif 'heading 6' in style:
        return f"###### {text}\n\n", image_counter

    # 检查段落中是否有图片
    has_image = has_image_in_paragraph(paragraph)

    if has_image:
        # 段落包含图片
        image_counter += 1
        md_text = ""
        if text:
            # 如果有文本，先输出文本
            md_text = f"{text}\n\n"
        md_text += f"![图片{image_counter}](.assret/image{image_counter}.png)\n\n"
        return md_text, image_counter
    elif text:
        # 普通文本段落
        md_text = text

        # 处理粗体和斜体
        runs = paragraph.runs
        if runs and len(runs) > 1:
            md_text = ""
            for run in runs:
                run_text = run.text
                if run.bold and run.italic:
                    run_text = f"***{run_text}***"
                elif run.bold:
                    run_text = f"**{run_text}**"
                elif run.italic:
                    run_text = f"*{run_text}*"
                md_text += run_text

        md_text += "\n\n"
        return md_text, image_counter
    else:
        return "", image_counter

def convert_table_to_md(table):
    """将表格转换为 Markdown"""
    md_lines = []

    rows = table.rows
    if not rows:
        return ""

    # 处理表头
    header_cells = [cell.text.strip() for cell in rows[0].cells]
    md_lines.append("| " + " | ".join(header_cells) + " |")
    md_lines.append("| " + " | ".join(["---"] * len(header_cells)) + " |")

    # 处理数据行
    for row in rows[1:]:
        cells = [cell.text.strip() for cell in row.cells]
        md_lines.append("| " + " | ".join(cells) + " |")

    return "\n".join(md_lines) + "\n\n"

def convert_docx_to_md(docx_path, md_path, image_dir):
    """主转换函数"""
    print(f"正在转换: {docx_path}")

    # 首先提取所有图片
    image_mapping, total_images = extract_images_from_docx(docx_path, image_dir)
    print(f"共提取 {total_images} 张图片")

    # 读取文档
    doc = Document(docx_path)

    markdown_content = []
    image_counter = 0

    # 遍历文档中的所有元素
    for element in doc.element.body:
        if isinstance(element, CT_P):
            # 段落
            paragraph = Paragraph(element, doc)
            md_text, image_counter = convert_paragraph_to_md(paragraph, image_counter)
            if md_text:
                markdown_content.append(md_text)

        elif isinstance(element, CT_Tbl):
            # 表格
            table = Table(element, doc)
            md_table = convert_table_to_md(table)
            if md_table:
                markdown_content.append(md_table)

    # 写入 Markdown 文件
    final_content = "".join(markdown_content)

    with open(md_path, 'w', encoding='utf-8') as f:
        f.write(final_content)

    print(f"转换完成: {md_path}")
    print(f"包含 {image_counter} 个图片引用")

    if image_counter < total_images:
        print(f"警告: 文档中有 {total_images} 张图片，但只找到了 {image_counter} 个图片位置")
        print("未匹配的图片可能在表格或其他特殊位置")

if __name__ == "__main__":
    # 设置路径
    base_dir = r"D:\program\project\BAK1\BKFlow\.codecc\需求\11、内置admin不写死"
    docx_path = os.path.join(base_dir, "内置的bk_admin不能写死硬编码.docx")
    md_path = os.path.join(base_dir, "11.内置admin不能写死.md")
    image_dir = os.path.join(base_dir, ".assret")

    # 执行转换
    convert_docx_to_md(docx_path, md_path, image_dir)
