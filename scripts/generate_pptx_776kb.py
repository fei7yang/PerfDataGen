#!/usr/bin/env python3
"""
生成776KB的PPTX文件
文件名: 性能测试数据_PPT1.pptx
"""

from pptx import Presentation
from pptx.util import Inches
from PIL import Image
import io
import os
import struct
import random

TARGET_SIZE = 776 * 1024  # 776KB
OUTPUT_PATH = r"C:\Eric_Workspace\perf.data\data\perf_test_PPT1.pptx"

def create_bmp_of_size(target_bytes):
    """创建指定大小的BMP图片（无压缩）"""
    header_size = 14 + 40
    pixel_data_size = target_bytes - header_size
    
    approx_pixels = pixel_data_size // 3
    width = int(approx_pixels ** 0.5)
    
    def calc_bmp_size(w, h):
        row_size = ((w * 3 + 3) // 4) * 4
        return header_size + row_size * h
    
    best_width = width
    best_height = pixel_data_size // (((width * 3 + 3) // 4) * 4)
    
    current_size = calc_bmp_size(best_width, best_height)
    while current_size < target_bytes and best_height < 10000:
        best_height += 1
        current_size = calc_bmp_size(best_width, best_height)
    while current_size > target_bytes and best_height > 1:
        best_height -= 1
        current_size = calc_bmp_size(best_width, best_height)
    
    width, height = best_width, best_height
    final_bmp_size = calc_bmp_size(width, height)
    
    row_size = ((width * 3 + 3) // 4) * 4
    padding = row_size - width * 3
    
    file_header = b'BM'
    file_header += struct.pack('<I', final_bmp_size)
    file_header += struct.pack('<HH', 0, 0)
    file_header += struct.pack('<I', 54)
    
    dib_header = struct.pack('<I', 40)
    dib_header += struct.pack('<i', width)
    dib_header += struct.pack('<i', height)
    dib_header += struct.pack('<HH', 1, 24)
    dib_header += struct.pack('<I', 0)
    dib_header += struct.pack('<I', 0)
    dib_header += struct.pack('<i', 2835)
    dib_header += struct.pack('<i', 2835)
    dib_header += struct.pack('<I', 0)
    dib_header += struct.pack('<I', 0)
    
    random.seed(42)
    pixel_data = bytearray()
    for y in range(height):
        row = bytearray()
        for x in range(width):
            b = random.randint(0, 255)
            g = random.randint(0, 255)
            r = random.randint(0, 255)
            row.extend([b, g, r])
        row.extend([0] * padding)
        pixel_data.extend(row)
    
    return bytes(file_header + dib_header + bytes(pixel_data)), final_bmp_size

def main():
    prs = Presentation()
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    
    title = slide.shapes.add_textbox(Inches(0.5), Inches(0.5), Inches(9), Inches(1))
    title.text_frame.text = '性能测试数据 - PPT1'
    
    desc = slide.shapes.add_textbox(Inches(0.5), Inches(1.5), Inches(9), Inches(1.5))
    desc.text_frame.text = '这是一个用于性能测试的PPTX文件。\n文件大小：776KB'
    
    # 748KB图片 + 28KB基础 = 776KB
    img_target = 748 * 1024
    bmp_data, bmp_size = create_bmp_of_size(img_target)
    
    img_buffer = io.BytesIO(bmp_data)
    slide.shapes.add_picture(img_buffer, Inches(1), Inches(3), width=Inches(8))
    
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    prs.save(OUTPUT_PATH)
    
    final_size = os.path.getsize(OUTPUT_PATH)
    print(f'Generated: {OUTPUT_PATH}')
    print(f'Size: {final_size} bytes ({final_size/1024:.2f} KB)')
    print(f'Target: {TARGET_SIZE} bytes ({TARGET_SIZE/1024:.2f} KB)')

if __name__ == '__main__':
    main()
