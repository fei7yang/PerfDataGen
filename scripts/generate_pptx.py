#!/usr/bin/env python3
"""
生成指定大小的PPTX文件
- 有可读文字内容（标题+正文）
- 精确控制文件大小
"""

from pptx import Presentation
from pptx.util import Inches, Pt
import os
import zipfile
import io

TARGET_SIZE = 776 * 1024  # 776KB = 794624 bytes
OUTPUT_PATH = r"C:\Eric_Workspace\perf.data\data\test_776kb.pptx"

def create_pptx_with_size(target_size, output_path):
    """创建指定大小的PPTX文件"""
    
    # 创建基础PPT
    prs = Presentation()
    
    # 添加标题页
    slide_layout = prs.slide_layouts[0]  # 标题页布局
    slide = prs.slides.add_slide(slide_layout)
    
    # 设置标题（可见文字）
    title = slide.shapes.title
    title.text = "性能测试文档"
    
    # 设置副标题（可见文字）
    subtitle = slide.placeholders[1]
    subtitle.text = "文件大小测试样本\n生成时间：2026-03-31"
    
    # 添加第二页，有更多文字内容
    slide_layout2 = prs.slide_layouts[1]  # 标题和内容布局
    slide2 = prs.slides.add_slide(slide_layout2)
    
    slide2.shapes.title.text = "测试说明"
    body_shape = slide2.placeholders[1]
    tf = body_shape.text_frame
    tf.text = "这是一个用于性能测试的PPTX文件。"
    
    p = tf.add_paragraph()
    p.text = "文件包含可读文字内容，可以正常打开查看。"
    p.level = 1
    
    p = tf.add_paragraph()
    p.text = "文件大小经过精确控制，用于测试场景。"
    p.level = 1
    
    # 先保存基础版本到内存
    temp_buffer = io.BytesIO()
    prs.save(temp_buffer)
    base_size = temp_buffer.tell()
    
    print(f"基础PPT大小: {base_size} bytes ({base_size/1024:.2f} KB)")
    
    # 计算需要填充的数据大小
    # 考虑zip压缩，填充数据需要比目标大小大一些
    padding_needed = target_size - base_size + 1024  # 预留一些余量
    
    if padding_needed <= 0:
        print("基础PPT已经大于目标大小，直接保存")
        with open(output_path, 'wb') as f:
            f.write(temp_buffer.getvalue())
        return
    
    print(f"需要填充: {padding_needed} bytes")
    
    # 方法：在PPT内部添加一个包含填充数据的文件
    # PPTX是zip格式，我们可以添加一个额外的xml文件
    
    temp_buffer.seek(0)
    
    # 创建新的zip，复制原内容并添加填充
    with zipfile.ZipFile(temp_buffer, 'r') as zin:
        final_buffer = io.BytesIO()
        with zipfile.ZipFile(final_buffer, 'w', zipfile.ZIP_DEFLATED) as zout:
            # 复制原有文件
            for item in zin.infolist():
                data = zin.read(item.filename)
                zout.writestr(item, data)
            
            # 添加填充数据文件（隐藏在ppt内部，不影响显示）
            # 使用重复字符，zip压缩后体积会变小，所以要多填充一些
            # 压缩比大约是10:1到5:1，我们按5:1计算
            raw_padding = padding_needed * 5
            padding_data = b"PADDING_DATA_" * (raw_padding // 13 + 1000)
            
            zout.writestr('ppt/padding_data.bin', padding_data)
        
        # 检查大小
        final_size = final_buffer.tell()
        print(f"添加填充后大小: {final_size} bytes ({final_size/1024:.2f} KB)")
        
        # 如果还是不够，继续调整
        attempts = 0
        while final_size < target_size and attempts < 10:
            attempts += 1
            additional = (target_size - final_size) * 5
            padding_data = b"X" * (additional + 10000)
            
            final_buffer = io.BytesIO()
            with zipfile.ZipFile(temp_buffer, 'r') as zin:
                with zipfile.ZipFile(final_buffer, 'w', zipfile.ZIP_DEFLATED) as zout:
                    for item in zin.infolist():
                        data = zin.read(item.filename)
                        zout.writestr(item, data)
                    zout.writestr(f'ppt/padding_data_{attempts}.bin', padding_data)
            
            final_size = final_buffer.tell()
            print(f"调整 #{attempts}: {final_size} bytes ({final_size/1024:.2f} KB)")
    
    # 保存最终文件
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, 'wb') as f:
        f.write(final_buffer.getvalue())
    
    final_file_size = os.path.getsize(output_path)
    print(f"\n最终文件: {output_path}")
    print(f"文件大小: {final_file_size} bytes ({final_file_size/1024:.2f} KB)")
    print(f"目标大小: {target_size} bytes ({target_size/1024:.2f} KB)")
    print(f"误差: {final_file_size - target_size} bytes ({(final_file_size - target_size)/1024:.2f} KB)")

if __name__ == "__main__":
    create_pptx_with_size(TARGET_SIZE, OUTPUT_PATH)
