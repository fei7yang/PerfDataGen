#!/usr/bin/env python3
"""
生成795KB的PPTX文件 - data2
文件名: 性能测试数据_PPT2_795KB.pptx
目标: 795KB = 814080 bytes
"""

from pptx import Presentation
from pptx.util import Inches
import io
import os
import struct
import random

TARGET_SIZE = 795 * 1024  # 814080 bytes
OUTPUT_PATH = r"C:\Eric_Workspace\perf.data\data\性能测试数据_PPT2_795KB.pptx"

def create_bmp_of_exact_size(target_bytes):
    """创建指定大小的BMP图片（无压缩）"""
    header_size = 54
    pixel_data_size = target_bytes - header_size
    
    def calc_bmp_size(w, h):
        row_size = ((w * 3 + 3) // 4) * 4
        return header_size + row_size * h
    
    approx_pixels = pixel_data_size // 3
    width = int(approx_pixels ** 0.5)
    best_height = pixel_data_size // (((width * 3 + 3) // 4) * 4)
    
    current_size = calc_bmp_size(width, best_height)
    while current_size < target_bytes and best_height < 10000:
        best_height += 1
        current_size = calc_bmp_size(width, best_height)
    while current_size > target_bytes and best_height > 1:
        best_height -= 1
        current_size = calc_bmp_size(width, best_height)
    
    width, height = width, best_height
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

def generate_with_adjustment():
    """通过迭代调整达到精确大小"""
    img_target = 767 * 1024  # 估计值
    
    for attempt in range(10):
        prs = Presentation()
        slide = prs.slides.add_slide(prs.slide_layouts[6])
        
        title = slide.shapes.add_textbox(Inches(0.5), Inches(0.5), Inches(9), Inches(1))
        title.text_frame.text = '性能测试数据 - PPT2'
        
        desc = slide.shapes.add_textbox(Inches(0.5), Inches(1.5), Inches(9), Inches(1.5))
        desc.text_frame.text = '这是一个用于性能测试的PPTX文件。\n文件大小：795KB'
        
        bmp_data, bmp_size = create_bmp_of_exact_size(img_target)
        img_buffer = io.BytesIO(bmp_data)
        slide.shapes.add_picture(img_buffer, Inches(1), Inches(3), width=Inches(8))
        
        os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
        prs.save(OUTPUT_PATH)
        
        final_size = os.path.getsize(OUTPUT_PATH)
        diff = final_size - TARGET_SIZE
        
        print(f'Attempt {attempt+1}: {final_size} bytes ({final_size/1024:.2f} KB), diff: {diff} bytes')
        
        if abs(diff) < 1024:
            print(f'[OK] 达到目标精度!')
            break
        
        img_target -= diff
        if img_target < 100 * 1024:
            img_target = 100 * 1024
    
    return final_size

def main():
    final_size = generate_with_adjustment()
    print(f'\n最终文件: {OUTPUT_PATH}')
    print(f'实际大小: {final_size} bytes ({final_size/1024:.4f} KB)')
    print(f'目标大小: {TARGET_SIZE} bytes ({TARGET_SIZE/1024:.4f} KB)')
    print(f'误差: {final_size - TARGET_SIZE} bytes ({(final_size - TARGET_SIZE)/1024:.4f} KB)')

if __name__ == '__main__':
    main()
