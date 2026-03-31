#!/usr/bin/env python3
"""
生成指定大小的PPTX文件 - V2
使用大尺寸低压缩图片来精确控制文件大小
"""

from pptx import Presentation
from pptx.util import Inches, Pt
from PIL import Image
import io
import os

TARGET_SIZE = 776 * 1024  # 776KB = 794624 bytes
OUTPUT_PATH = r"C:\Eric_Workspace\perf.data\data\test_776kb.pptx"

def create_sized_image(target_bytes):
    """创建指定大小的PNG图片（低压缩，接近原始大小）"""
    # PNG有压缩，但我们可以控制
    # 估算：RGB像素，每个像素3字节，PNG压缩比约1.5-2倍
    # 所以需要的像素数 = target_bytes * 2 / 3
    
    pixels_needed = int(target_bytes * 2.5 / 3)  # 预留余量
    
    # 计算图片尺寸（尽量正方形）
    width = int((pixels_needed ** 0.5))
    height = pixels_needed // width + 1
    
    print(f"创建图片: {width}x{height} = {width*height} 像素")
    
    # 创建图片，使用随机色彩（难压缩）
    img = Image.new('RGB', (width, height))
    pixels = img.load()
    
    # 填充随机数据（让PNG难以压缩）
    import random
    random.seed(42)  # 可重复
    
    for y in range(height):
        for x in range(width):
            r = random.randint(0, 255)
            g = random.randint(0, 255)
            b = random.randint(0, 255)
            pixels[x, y] = (r, g, b)
    
    # 保存为PNG（无损，但随机数据压缩率低）
    img_buffer = io.BytesIO()
    img.save(img_buffer, format='PNG', compress_level=3)  # 低压缩级别
    
    return img_buffer

def create_pptx_with_image(target_size, output_path):
    """创建包含大图片的PPTX"""
    
    prs = Presentation()
    
    # 添加标题页
    slide_layout = prs.slide_layouts[6]  # 空白布局
    slide = prs.slides.add_slide(slide_layout)
    
    # 添加标题文本框
    title_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.5), Inches(9), Inches(1))
    tf = title_box.text_frame
    tf.text = "性能测试文档 - 776KB样本"
    
    # 添加说明文本
    desc_box = slide.shapes.add_textbox(Inches(0.5), Inches(1.5), Inches(9), Inches(2))
    tf2 = desc_box.text_frame
    tf2.text = "这是一个用于性能测试的PPTX文件。\n文件包含可读文字内容，可以正常打开查看。\n文件大小：776KB"
    
    # 计算图片需要的大小（预留PPT结构本身的空间约50KB）
    image_target = target_size - 50000  # 预留50KB给PPT结构
    
    print(f"目标文件大小: {target_size} bytes ({target_size/1024:.2f} KB)")
    print(f"图片目标大小: {image_target} bytes ({image_target/1024:.2f} KB)")
    
    # 创建图片
    img_buffer = create_sized_image(image_target)
    img_size = img_buffer.tell()
    print(f"实际图片大小: {img_size} bytes ({img_size/1024:.2f} KB)")
    
    # 添加图片到PPT（缩小显示，但不改变文件大小）
    img_buffer.seek(0)
    slide.shapes.add_picture(img_buffer, Inches(1), Inches(3.5), width=Inches(8))
    
    # 保存
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    prs.save(output_path)
    
    final_size = os.path.getsize(output_path)
    print(f"\n最终文件: {output_path}")
    print(f"文件大小: {final_size} bytes ({final_size/1024:.2f} KB)")
    print(f"目标大小: {target_size} bytes ({target_size/1024:.2f} KB)")
    print(f"误差: {final_size - target_size} bytes ({(final_size - target_size)/1024:.2f} KB)")
    
    # 如果不够，调整图片大小重新生成
    if final_size < target_size:
        print("\n文件偏小，调整图片大小重新生成...")
        deficit = target_size - final_size
        new_image_target = image_target + deficit + 20000  # 多加一点
        
        # 重新创建
        img_buffer = create_sized_image(new_image_target)
        
        prs = Presentation()
        slide = prs.slides.add_slide(prs.slide_layouts[6])
        
        title_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.5), Inches(9), Inches(1))
        title_box.text_frame.text = "性能测试文档 - 776KB样本"
        
        desc_box = slide.shapes.add_textbox(Inches(0.5), Inches(1.5), Inches(9), Inches(2))
        desc_box.text_frame.text = "这是一个用于性能测试的PPTX文件。\n文件包含可读文字内容，可以正常打开查看。\n文件大小：776KB"
        
        img_buffer.seek(0)
        slide.shapes.add_picture(img_buffer, Inches(1), Inches(3.5), width=Inches(8))
        
        prs.save(output_path)
        
        final_size = os.path.getsize(output_path)
        print(f"调整后文件大小: {final_size} bytes ({final_size/1024:.2f} KB)")
        print(f"误差: {final_size - target_size} bytes ({(final_size - target_size)/1024:.2f} KB)")

if __name__ == "__main__":
    create_pptx_with_image(TARGET_SIZE, OUTPUT_PATH)
