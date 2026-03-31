#!/usr/bin/env python3
"""
生成33KB的XLSX文件 - data2
文件名: 性能测试数据_XLSX2_33KB.xlsx
目标: 33KB = 33792 bytes
"""

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
import os

TARGET_SIZE = 33 * 1024  # 33792 bytes
OUTPUT_PATH = r"C:\Eric_Workspace\perf.data\data\性能测试数据_XLSX2_33KB.xlsx"

def generate_with_adjustment():
    """通过迭代调整达到精确大小"""
    num_rows = 100  # 从100行开始
    
    for attempt in range(30):
        wb = Workbook()
        ws = wb.active
        ws.title = "性能测试数据"
        
        ws['A1'] = '性能测试数据 - XLSX2'
        ws['A1'].font = Font(size=14, bold=True)
        ws.merge_cells('A1:D1')
        
        ws['A2'] = '文件大小：33KB'
        ws['A2'].font = Font(italic=True)
        
        headers = ['ID', '测试项', '数值', '备注']
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=4, column=col, value=header)
            cell.font = Font(bold=True)
            cell.fill = PatternFill(start_color='CCCCCC', end_color='CCCCCC', fill_type='solid')
        
        actual_rows = min(num_rows, 100000)
        for row in range(5, 5 + actual_rows):
            ws.cell(row=row, column=1, value=row-4)
            ws.cell(row=row, column=2, value=f'测试项目_{row-4}_数据填充')
            ws.cell(row=row, column=3, value=row * 100)
            ws.cell(row=row, column=4, value='测试数据用于填充文件大小')
        
        os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
        wb.save(OUTPUT_PATH)
        
        final_size = os.path.getsize(OUTPUT_PATH)
        diff = final_size - TARGET_SIZE
        
        print(f'Attempt {attempt+1}: {final_size} bytes ({final_size/1024:.2f} KB), diff: {diff} bytes, rows: {actual_rows}')
        
        if abs(diff) < 1024:
            print(f'[OK] 达到目标精度!')
            break
        
        if diff > 0:
            reduction = max(1, int(diff / 35))
            num_rows = max(10, actual_rows - reduction)
        else:
            increase = max(1, int(-diff / 35))
            num_rows = actual_rows + increase
        
        if num_rows > 100000:
            print(f'警告: 达到最大行数限制')
            break
    
    return final_size

def main():
    final_size = generate_with_adjustment()
    print(f'\n最终文件: {OUTPUT_PATH}')
    print(f'实际大小: {final_size} bytes ({final_size/1024:.4f} KB)')
    print(f'目标大小: {TARGET_SIZE} bytes ({TARGET_SIZE/1024:.4f} KB)')
    print(f'误差: {final_size - TARGET_SIZE} bytes ({(final_size - TARGET_SIZE)/1024:.4f} KB)')

if __name__ == '__main__':
    main()
