#!/usr/bin/env python3
"""
生成1039KB的DOCX文件 - 最终精确版
文件名: 性能测试数据_DOCX1.docx
目标: 1039KB = 1063936 bytes
"""

from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
import io
import os
import struct
import random

TARGET_SIZE = 1039 * 1024  # 1063936 bytes
OUTPUT_PATH = r"C:\Eric_Workspace\perf.data\data\性能测试数据_DOCX1.docx"

def create_bmp_of_exact_size(target_bytes):
    """创建指定大小的BMP图片"""
    header_size = 54
    pixel_data_size = target_bytes - header_size
    
    def calc_size(w, h):
        row_size = ((w * 3 + 3) // 4) * 4
        return header_size + row_size * h
    
    approx_pixels = pixel_data_size // 3
    width = int(approx_pixels ** 0.5)
    best_height = pixel_data_size // (((width * 3 + 3) // 4) * 4)
    
    current_size = calc_size(width, best_height)
    while current_size < target_bytes and best_height < 10000:
        best_height += 1
        current_size = calc_size(width, best_height)
    while current_size > target_bytes and best_height > 1:
        best_height -= 1
        current_size = calc_size(width, best_height)
    
    width, height = width, best_height
    row_size = ((width * 3 + 3) // 4) * 4
    padding = row_size - width * 3
    
    file_header = b'BM' + struct.pack('<I', current_size) + struct.pack('<HH', 0, 0) + struct.pack('<I', 54)
    dib_header = struct.pack('<I', 40) + struct.pack('<i', width) + struct.pack('<i', height)
    dib_header += struct.pack('<HH', 1, 24) + struct.pack('<I', 0) + struct.pack('<I', 0)
    dib_header += struct.pack('<i', 2835) + struct.pack('<i', 2835) + struct.pack('<I', 0) + struct.pack('<I', 0)
    
    random.seed(42)
    pixel_data = bytearray()
    for y in range(height):
        row = bytearray()
        for x in range(width):
            row.extend([random.randint(0, 255), random.randint(0, 255), random.randint(0, 255)])
        row.extend([0] * padding)
        pixel_data.extend(row)
    
    return bytes(file_header + dib_header + bytes(pixel_data)), current_size

def generate_with_adjustment():
    """通过迭代调整达到精确大小"""
    # DOCX基础结构约24KB，图片需要约1015KB
    img_target = 1015 * 1024
    
    for attempt in range(10):
        doc = Document()
        
        # 标题
        title = doc.add_heading('性能测试数据 - DOCX1', 0)
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER
        doc.add_paragraph(f'目标大小：1039KB')
        doc.add_paragraph()
        
        # 嵌入图片
        bmp_data, bmp_size = create_bmp_of_exact_size(img_target)
        img_buffer = io.BytesIO(bmp_data)
        doc.add_picture(img_buffer, width=Inches(6))
        
        # 保存
        os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
        doc.save(OUTPUT_PATH)
        
        final_size = os.path.getsize(OUTPUT_PATH)
        diff = final_size - TARGET_SIZE
        
        print(f'Attempt {attempt+1}: {final_size} bytes ({final_size/1024:.2f} KB), diff: {diff} bytes')
        
        if abs(diff) < 1024:  # 误差小于1KB
            print(f'[OK] 达到目标精度!')
            break
        
        # 调整图片目标大小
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
