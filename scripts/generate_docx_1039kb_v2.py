#!/usr/bin/env python3
"""
生成1039KB的DOCX文件 - V2
使用嵌入BMP图片
文件名: 性能测试数据_DOCX1.docx
"""

from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from PIL import Image
import io
import os
import struct
import random

TARGET_SIZE = 1039 * 1024  # 1039KB
OUTPUT_PATH = r"C:\Eric_Workspace\perf.data\data\perf_test_DOCX1.docx"

def create_bmp_image(target_bytes):
    """创建BMP图片"""
    header_size = 54
    pixel_data_size = target_bytes - header_size
    
    approx_pixels = pixel_data_size // 3
    width = int(approx_pixels ** 0.5)
    
    def calc_size(w, h):
        row_size = ((w * 3 + 3) // 4) * 4
        return header_size + row_size * h
    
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

def main():
    # DOCX结构本身约20KB，图片需要约1019KB
    img_target = 1015 * 1024
    
    print(f"Creating BMP image: {img_target/1024:.2f} KB")
    bmp_data, bmp_size = create_bmp_image(img_target)
    print(f"BMP size: {bmp_size/1024:.2f} KB")
    
    # 创建文档
    doc = Document()
    
    # 标题
    title = doc.add_heading('Performance Test Data - DOCX1', 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_paragraph(f'Target Size: 1039KB')
    doc.add_paragraph()
    
    # 添加图片
    img_buffer = io.BytesIO(bmp_data)
    doc.add_picture(img_buffer, width=Inches(6))
    
    # 保存
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    doc.save(OUTPUT_PATH)
    
    final_size = os.path.getsize(OUTPUT_PATH)
    print(f'Generated: {OUTPUT_PATH}')
    print(f'Size: {final_size} bytes ({final_size/1024:.2f} KB)')
    print(f'Target: {TARGET_SIZE} bytes ({TARGET_SIZE/1024:.2f} KB)')

if __name__ == '__main__':
    main()
