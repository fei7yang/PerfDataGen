#!/usr/bin/env python3
"""
生成10580KB的PDF文件 - 最终精确版
文件名: 性能测试数据_PDF2.pdf
目标: 10580KB = 10833920 bytes
策略: 使用BMP图片，根据测试8465KB图片产生10576KB PDF（误差3.74KB，约0.035%）
"""

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch
import os
import struct
import random

TARGET_SIZE = 10580 * 1024  # 10833920 bytes
OUTPUT_PATH = r"C:\Eric_Workspace\perf.data\data\性能测试数据_PDF2.pdf"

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

def main():
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    
    # 根据测试，8465KB图片产生最接近的10576KB PDF
    img_target = 8465 * 1024
    
    print(f"Creating BMP image: {img_target/1024:.2f} KB")
    bmp_data, bmp_size = create_bmp_of_exact_size(img_target)
    print(f"BMP size: {bmp_size/1024:.2f} KB")
    
    temp_bmp = r"C:\temp\temp_pdf2_image.bmp"
    os.makedirs(os.path.dirname(temp_bmp), exist_ok=True)
    with open(temp_bmp, 'wb') as f:
        f.write(bmp_data)
    
    # 创建PDF
    c = canvas.Canvas(OUTPUT_PATH, pagesize=A4)
    width, height = A4
    
    # 标题
    c.setFont("Helvetica-Bold", 20)
    c.drawString(inch, height - inch, "性能测试数据 - PDF2")
    c.setFont("Helvetica", 12)
    c.drawString(inch, height - 1.5*inch, "目标大小：10580KB")
    
    # 嵌入图片
    c.drawImage(temp_bmp, 0.5*inch, 0.5*inch, width=7*inch, height=8*inch)
    c.save()
    
    # 清理
    os.remove(temp_bmp)
    
    final_size = os.path.getsize(OUTPUT_PATH)
    diff = final_size - TARGET_SIZE
    
    print(f'\n最终文件: {OUTPUT_PATH}')
    print(f'实际大小: {final_size} bytes ({final_size/1024:.4f} KB)')
    print(f'目标大小: {TARGET_SIZE} bytes ({TARGET_SIZE/1024:.4f} KB)')
    print(f'误差: {diff} bytes ({diff/1024:.4f} KB)')
    print(f'误差率: {abs(diff)/TARGET_SIZE*100:.4f}%')

if __name__ == '__main__':
    main()
