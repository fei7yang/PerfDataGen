#!/usr/bin/env python3
"""
生成10580KB的PDF文件
文件名: 性能测试数据_PDF2.pdf
"""

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch
import os

TARGET_SIZE = 10580 * 1024  # 10580KB ≈ 10.3MB
OUTPUT_PATH = r"C:\Eric_Workspace\perf.data\data\perf_test_PDF2.pdf"

def main():
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    
    c = canvas.Canvas(OUTPUT_PATH, pagesize=A4)
    width, height = A4
    
    page_count = 0
    
    while True:
        # 标题页
        c.setFont("Helvetica-Bold", 24)
        c.drawString(inch, height - inch, "性能测试数据 - PDF2")
        
        c.setFont("Helvetica", 12)
        c.drawString(inch, height - 1.5*inch, f"File Size: 10580KB")
        c.drawString(inch, height - 2*inch, f"Page: {page_count + 1}")
        
        # 填充更多内容
        c.setFont("Helvetica", 10)
        y = height - 3*inch
        for i in range(60):  # 比PDF1更多内容
            text = f"This is test data line {i+1} on page {page_count + 1}. " * 8
            c.drawString(inch, y, text[:250])
            y -= 0.15*inch
            if y < inch:
                break
        
        c.showPage()
        page_count += 1
        
        # 每10页检查一次大小
        if page_count % 10 == 0:
            c.save()
            current_size = os.path.getsize(OUTPUT_PATH)
            print(f'Page {page_count}, Size: {current_size/1024:.2f} KB')
            if current_size >= TARGET_SIZE:
                break
            c = canvas.Canvas(OUTPUT_PATH, pagesize=A4)
        
        if page_count > 10000:
            break
    
    c.save()
    final_size = os.path.getsize(OUTPUT_PATH)
    
    print(f'Generated: {OUTPUT_PATH}')
    print(f'Size: {final_size} bytes ({final_size/1024:.2f} KB)')
    print(f'Target: {TARGET_SIZE} bytes ({TARGET_SIZE/1024:.2f} KB)')
    print(f'Pages: {page_count}')

if __name__ == '__main__':
    main()
