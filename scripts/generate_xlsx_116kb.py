#!/usr/bin/env python3
"""
生成116KB的XLSX文件
文件名: 性能测试数据_XLSX1.xlsx
"""

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
import os

TARGET_SIZE = 116 * 1024  # 116KB
OUTPUT_PATH = r"C:\Eric_Workspace\perf.data\data\perf_test_XLSX1.xlsx"

def main():
    wb = Workbook()
    ws = wb.active
    ws.title = "性能测试数据"
    
    # 标题
    ws['A1'] = '性能测试数据 - XLSX1'
    ws['A1'].font = Font(size=14, bold=True)
    ws.merge_cells('A1:D1')
    
    # 说明
    ws['A2'] = '文件大小：116KB'
    ws['A2'].font = Font(italic=True)
    
    # 表头
    headers = ['ID', '测试项', '数值', '备注']
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=4, column=col, value=header)
        cell.font = Font(bold=True)
        cell.fill = PatternFill(start_color='CCCCCC', end_color='CCCCCC', fill_type='solid')
    
    # 填充数据直到达到目标大小
    # XLSX是压缩格式，需要多填充一些
    row = 5
    while True:
        ws.cell(row=row, column=1, value=row-4)
        ws.cell(row=row, column=2, value=f'测试项目_{row-4}')
        ws.cell(row=row, column=3, value=row * 100)
        ws.cell(row=row, column=4, value='这是测试数据用于填充文件大小')
        
        # 每100行检查一次大小
        if row % 100 == 0:
            wb.save(OUTPUT_PATH)
            current_size = os.path.getsize(OUTPUT_PATH)
            if current_size >= TARGET_SIZE:
                break
        row += 1
        
        # 安全上限
        if row > 100000:
            break
    
    # 最终保存
    wb.save(OUTPUT_PATH)
    final_size = os.path.getsize(OUTPUT_PATH)
    
    print(f'Generated: {OUTPUT_PATH}')
    print(f'Size: {final_size} bytes ({final_size/1024:.2f} KB)')
    print(f'Target: {TARGET_SIZE} bytes ({TARGET_SIZE/1024:.2f} KB)')
    print(f'Rows: {row-4}')

if __name__ == '__main__':
    main()
