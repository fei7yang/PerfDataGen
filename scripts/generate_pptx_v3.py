#!/usr/bin/env python3
"""
生成指定大小的PPTX文件 - V3
使用BMP格式（无压缩）精确控制大小
"""

from pptx import Presentation
from pptx.util import Inches, Pt
from PIL import Image
import io
import os
import struct

TARGET_SIZE = 776 * 1024  # 776KB = 794624 bytes
OUTPUT_PATH = r"C:\Eric_Workspace\perf.data\data\test_776kb.pptx"

def create_bmp_of_size(target_bytes):
    """创建指定大小的BMP图片（无压缩，大小精确）"""
    # BMP文件头: 14 bytes
    # DIB头: 40 bytes (BITMAPINFOHEADER)
    # 像素数据: width * height * 3 (24位色)
    # 每行对齐到4字节
    
    header_size = 14 + 40  # 54 bytes
    pixel_data_size = target_bytes - header_size
    
    # 估算尺寸
    # 每行像素数 = width * 3，然后对齐到4字节
    # 简单起见，用正方形，然后调整
    
    # 先估算
    approx_pixels = pixel_data_size // 3
    width = int(approx_pixels ** 0.5)
    
    # 计算实际需要的尺寸
    def calc_bmp_size(w, h):
        row_size = ((w * 3 + 3) // 4) * 4  # 对齐到4字节
        return header_size + row_size * h
    
    # 调整宽度找到最接近的大小
    best_width = width
    best_height = pixel_data_size // (((width * 3 + 3) // 4) * 4)
    
    # 微调高度以达到精确大小
    current_size = calc_bmp_size(best_width, best_height)
    
    while current_size < target_bytes and best_height < 10000:
        best_height += 1
        current_size = calc_bmp_size(best_width, best_height)
    
    while current_size > target_bytes and best_height > 1:
        best_height -= 1
        current_size = calc_bmp_size(best_width, best_height)
    
    width, height = best_width, best_height
    final_bmp_size = calc_bmp_size(width, height)
    
    print(f"BMP尺寸: {width}x{height}, 预估大小: {final_bmp_size} bytes")
    
    # 创建BMP文件
    row_size = ((width * 3 + 3) // 4) * 4
    padding = row_size - width * 3
    
    # BMP文件头
    file_header = b'BM'  # 签名
    file_header += struct.pack('<I', final_bmp_size)  # 文件大小
    file_header += struct.pack('<HH', 0, 0)  # 保留
    file_header += struct.pack('<I', 54)  # 数据偏移
    
    # DIB头 (BITMAPINFOHEADER)
    dib_header = struct.pack('<I', 40)  # 头大小
    dib_header += struct.pack('<i', width)  # 宽度
    dib_header += struct.pack('<i', height)  # 高度
    dib_header += struct.pack('<HH', 1, 24)  # 平面数, 位深度
    dib_header += struct.pack('<I', 0)  # 压缩方式 (0=无压缩)
    dib_header += struct.pack('<I', 0)  # 图像大小 (可为0)
    dib_header += struct.pack('<i', 2835)  # 水平分辨率
    dib_header += struct.pack('<i', 2835)  # 垂直分辨率
    dib_header += struct.pack('<I', 0)  # 颜色数
    dib_header += struct.pack('<I', 0)  # 重要颜色数
    
    # 像素数据 (BGR格式，从下往上)
    import random
    random.seed(42)
    
    pixel_data = bytearray()
    for y in range(height):
        row = bytearray()
        for x in range(width):
            b = random.randint(0, 255)
            g = random.randint(0, 255)
            r = random.randint(0, 255)
            row.extend([b, g, r])
        # 行填充
        row.extend([0] * padding)
        pixel_data.extend(row)
    
    bmp_data = file_header + dib_header + bytes(pixel_data)
    
    return bytes(bmp_data), final_bmp_size

def create_pptx_exact(target_size, output_path):
    """创建精确大小的PPTX"""
    
    # PPT结构本身大约占30-40KB
    # 所以我们需要一个约740KB的图片
    
    prs = Presentation()
    slide = prs.slides.add_slide(prs.slide_layouts[6])  # 空白
    
    # 添加可见文字
    title = slide.shapes.add_textbox(Inches(0.5), Inches(0.5), Inches(9), Inches(1))
    title.text_frame.text = "性能测试文档 - 776KB样本"
    
    desc = slide.shapes.add_textbox(Inches(0.5), Inches(1.5), Inches(9), Inches(1.5))
    desc.text_frame.text = "这是一个用于性能测试的PPTX文件。\n文件包含可读文字内容，可以正常打开查看。"
    
    # 先保存看空PPT多大
    temp_buffer = io.BytesIO()
    prs.save(temp_buffer)
    base_size = temp_buffer.tell()
    
    print(f"基础PPT大小: {base_size} bytes ({base_size/1024:.2f} KB)")
    
    # 计算图片需要的大小
    # PPTX会把BMP压缩存储，但BMP本身无压缩
    # 实际上PPTX里的图片会被重新编码，我们需要测试
    
    # 先尝试一个估计值
    img_target = target_size - base_size + 50000  # 多给一点
    
    bmp_data, bmp_size = create_bmp_of_size(img_target)
    print(f"BMP图片大小: {bmp_size} bytes ({bmp_size/1024:.2f} KB)")
    
    # 添加到PPT
    img_buffer = io.BytesIO(bmp_data)
    slide.shapes.add_picture(img_buffer, Inches(1), Inches(3), width=Inches(8))
    
    # 保存
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    prs.save(output_path)
    
    final_size = os.path.getsize(output_path)
    print(f"\n最终文件: {output_path}")
    print(f"文件大小: {final_size} bytes ({final_size/1024:.2f} KB)")
    print(f"目标大小: {target_size} bytes ({target_size/1024:.2f} KB)")
    print(f"误差: {final_size - target_size} bytes ({(final_size - target_size)/1024:.2f} KB)")
    
    return final_size

if __name__ == "__main__":
    # 可能需要迭代调整
    result = create_pptx_exact(TARGET_SIZE, OUTPUT_PATH)
    
    # 如果误差太大，简单调整
    if abs(result - TARGET_SIZE) > 10240:  # 误差大于10KB
        print("\n误差较大，尝试调整...")
        # 重新计算并生成
        diff = TARGET_SIZE - result
        new_target = TARGET_SIZE + diff + 20000  # 补偿
        
        # 这里简化处理，实际可以迭代
        print(f"建议: 调整图片目标大小为 {new_target} bytes")
