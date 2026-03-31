#!/usr/bin/env python3
"""
生成116KB的XLSX文件 - 最终精确版
文件名: 性能测试数据_XLSX1.xlsx
目标: 116KB = 118784 bytes
"""

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
import os

TARGET_SIZE = 116 * 1024  # 118784 bytes
OUTPUT_PATH = r"C:\Eric_Workspace\perf.data\data\性能测试数据_XLSX1.xlsx"

def generate_with_adjustment():
    """通过迭代调整达到精确大小"""
    # 从估计的行数开始
    num_rows = 400
    
    for attempt in range(30):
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
        
        # 填充数据行
        actual_rows = min(num_rows, 100000)  # 限制最大行数
        for row in range(5, 5 + actual_rows):
            ws.cell(row=row, column=1, value=row-4)
            ws.cell(row=row, column=2, value=f'测试项目_{row-4}_这是用于性能测试的数据填充内容')
            ws.cell(row=row, column=3, value=row * 100)
            ws.cell(row=row, column=4, value='这是测试数据用于填充文件大小以达到目标116KB')
        
        # 保存
        os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
        wb.save(OUTPUT_PATH)
        
        final_size = os.path.getsize(OUTPUT_PATH)
        diff = final_size - TARGET_SIZE
        
        print(f'Attempt {attempt+1}: {final_size} bytes ({final_size/1024:.2f} KB), diff: {diff} bytes, rows: {actual_rows}')
        
        if abs(diff) < 1024:  # 误差小于1KB
            print(f'[OK] 达到目标精度!')
            break
        
        # 调整行数 - 根据经验，每行大约产生30-40字节
        if diff > 0:  # 文件太大，减少行数
            reduction = max(1, int(diff / 35))
            num_rows = max(10, actual_rows - reduction)
        else:  # 文件太小，增加行数
            increase = max(1, int(-diff / 35))
            num_rows = actual_rows + increase
            
        # 安全检查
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
