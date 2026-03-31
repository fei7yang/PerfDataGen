#!/usr/bin/env python3
"""
生成1039KB的DOCX文件
文件名: 性能测试数据_DOCX1.docx
"""

from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
import os

TARGET_SIZE = 1039 * 1024  # 1039KB
OUTPUT_PATH = r"C:\Eric_Workspace\perf.data\data\perf_test_DOCX1.docx"

def main():
    doc = Document()
    
    # 标题
    title = doc.add_heading('性能测试数据 - DOCX1', 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    # 说明
    doc.add_paragraph(f'文件大小：1039KB')
    doc.add_paragraph()
    
    # 填充段落直到达到目标大小
    para_count = 0
    while True:
        p = doc.add_paragraph()
        p.add_run(f'段落 {para_count + 1}: ').bold = True
        p.add_run('这是用于性能测试的文档内容。' * 20)
        
        para_count += 1
        
        # 每50段检查一次大小
        if para_count % 50 == 0:
            doc.save(OUTPUT_PATH)
            current_size = os.path.getsize(OUTPUT_PATH)
            print(f'Paragraphs: {para_count}, Size: {current_size/1024:.2f} KB')
            if current_size >= TARGET_SIZE:
                break
        
        if para_count > 10000:
            break
    
    doc.save(OUTPUT_PATH)
    final_size = os.path.getsize(OUTPUT_PATH)
    
    print(f'Generated: {OUTPUT_PATH}')
    print(f'Size: {final_size} bytes ({final_size/1024:.2f} KB)')
    print(f'Target: {TARGET_SIZE} bytes ({TARGET_SIZE/1024:.2f} KB)')
    print(f'Paragraphs: {para_count}')

if __name__ == '__main__':
    main()
