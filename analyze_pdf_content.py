import pymupdf
import sys

pdf_path = r"D:\program\project\BAK1\BKFlow\.codecc\需求\10、全局变量配置\全局配置title_footer_logo_favicon_产品名称可修改.pdf"

try:
    doc = pymupdf.open(pdf_path)

    print("=" * 80)
    print("PDF文档内容分析")
    print("=" * 80)
    print(f"\n总页数: {len(doc)}\n")

    for page_num in range(len(doc)):
        page = doc[page_num]

        print(f"\n{'=' * 80}")
        print(f"第 {page_num + 1} 页")
        print('=' * 80)

        # 获取文本
        text = page.get_text()
        print("\n【文本内容】")
        print(text)

        # 获取图片信息
        images = page.get_images()
        if images:
            print(f"\n【图片信息】共 {len(images)} 张图片")
            for idx, img in enumerate(images):
                xref = img[0]
                try:
                    base_image = doc.extract_image(xref)
                    print(f"\n  图片 {idx + 1}:")
                    print(f"    - 格式: {base_image['ext']}")
                    print(f"    - 尺寸: {base_image['width']} x {base_image['height']}")
                    print(f"    - 大小: {len(base_image['image'])} bytes")
                    print(f"    - 色彩空间: {base_image.get('colorspace', 'N/A')}")
                except Exception as e:
                    print(f"  图片 {idx + 1}: 提取失败 - {e}")
        else:
            print("\n【图片信息】无图片")

    doc.close()

except Exception as e:
    print(f"错误: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
