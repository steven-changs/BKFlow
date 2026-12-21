import pymupdf
from docx import Document
from docx.shared import Inches, Pt
from PIL import Image
import io
import os
import sys

pdf_path = r"D:\program\project\BAK1\BKFlow\.codecc\需求\10、全局变量配置\全局配置title_footer_logo_favicon_产品名称可修改.pdf"
output_path = r"D:\program\project\BAK1\BKFlow\.codecc\需求\10、全局变量配置\全局配置title_footer_logo_favicon_产品名称可修改.docx"
image_dir = r"D:\program\project\BAK1\BKFlow\.codecc\需求\10、全局变量配置\images"

try:
    # 创建图片保存目录
    os.makedirs(image_dir, exist_ok=True)

    # 打开PDF文件
    doc_pdf = pymupdf.open(pdf_path)

    # 创建Word文档
    doc_word = Document()

    # 设置默认字体
    style = doc_word.styles['Normal']
    style.font.name = '微软雅黑'
    style.font.size = Pt(11)

    print(f"开始转换 {len(doc_pdf)} 页PDF...")

    # 遍历每一页
    for page_num in range(len(doc_pdf)):
        page = doc_pdf[page_num]

        # 添加页码标题
        heading = doc_word.add_heading(f'第 {page_num + 1} 页', level=2)

        # 提取文本
        text = page.get_text()
        if text.strip():
            # 按段落分割并添加到Word
            paragraphs = text.split('\n')
            for para in paragraphs:
                if para.strip():
                    doc_word.add_paragraph(para)

        # 提取图片
        image_list = page.get_images()
        print(f"第 {page_num + 1} 页找到 {len(image_list)} 张图片")

        for img_index, img in enumerate(image_list):
            xref = img[0]
            try:
                # 提取图片数据
                base_image = doc_pdf.extract_image(xref)
                image_bytes = base_image["image"]
                image_ext = base_image["ext"]

                # 保存图片到文件
                image_filename = f"page{page_num + 1}_img{img_index + 1}.{image_ext}"
                image_path = os.path.join(image_dir, image_filename)

                with open(image_path, "wb") as img_file:
                    img_file.write(image_bytes)

                # 将图片插入Word文档
                try:
                    # 尝试获取图片尺寸以适配页面宽度
                    img_obj = Image.open(io.BytesIO(image_bytes))
                    width, height = img_obj.size

                    # 设置最大宽度为6英寸（适合A4纸张）
                    max_width = 6.0
                    if width > height:
                        doc_word.add_picture(image_path, width=Inches(max_width))
                    else:
                        # 竖版图片按比例缩放
                        ratio = height / width
                        if ratio > 2:
                            doc_word.add_picture(image_path, width=Inches(max_width / 2))
                        else:
                            doc_word.add_picture(image_path, width=Inches(max_width * 0.7))

                    print(f"  - 已插入图片: {image_filename}")
                except Exception as e:
                    print(f"  - 插入图片失败 {image_filename}: {e}")

            except Exception as e:
                print(f"  - 提取图片 {img_index + 1} 失败: {e}")

        # 页面之间添加分隔
        if page_num < len(doc_pdf) - 1:
            doc_word.add_paragraph("")

    # 保存Word文档
    doc_word.save(output_path)
    doc_pdf.close()

    print(f"\n转换完成！")
    print(f"Word文档: {output_path}")
    print(f"图片目录: {image_dir}")

except Exception as e:
    print(f"错误: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
