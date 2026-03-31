# PerfDataGen - 精确文件大小生成工具

一个用于生成指定大小性能测试文件的 Python 工具集。支持 PPTX、XLSX、DOCX、PDF 格式，误差控制在 1% 以内。

## 功能特性

- **多格式支持**: PPTX、XLSX、DOCX、PDF
- **精确控制**: 使用 BMP 图片（无压缩）精确控制文件大小
- **自动优化**: 迭代调整算法自动逼近目标大小
- **中文内容**: 生成的文件包含可读的中文标题和说明
- **命名规范**: 文件名包含目标大小，便于识别

## 项目结构

```
perf.data/
├── data/              # 生成的测试文件
├── scripts/           # 生成脚本
└── README.md          # 本文件
```

## 使用方法

### 环境要求

```bash
pip install python-pptx openpyxl python-docx reportlab pillow
```

### 生成文件

```bash
cd scripts
python generate_pptx_795kb_data2.py    # 生成 795KB PPT
python generate_xlsx_33kb_data2.py     # 生成 33KB Excel
python generate_docx_988kb_data2.py    # 生成 988KB Word
python generate_pdf_4016kb_data2.py    # 生成 4MB PDF
python generate_pdf_12685kb_data2.py   # 生成 12MB PDF
```

## 生成示例

### Data1 组（旧命名格式）

| 文件名 | 目标大小 | 实际大小 | 误差 |
|--------|----------|----------|------|
| 性能测试数据_PPT1.pptx | 776 KB | 775.94 KB | -0.06 KB |
| 性能测试数据_XLSX1.xlsx | 116 KB | 115.04 KB | -0.96 KB |
| 性能测试数据_DOCX1.docx | 1039 KB | 1038.06 KB | -0.94 KB |
| 性能测试数据_PDF1.pdf | 6132 KB | 6131.08 KB | -0.92 KB |
| 性能测试数据_PDF2.pdf | 10580 KB | 10576.26 KB | -3.74 KB |

### Data2 组（新命名格式）

| 文件名 | 目标大小 | 实际大小 | 误差 |
|--------|----------|----------|------|
| 性能测试数据_PPT2_795KB.pptx | 795 KB | 794.81 KB | -0.19 KB |
| 性能测试数据_XLSX2_33KB.xlsx | 33 KB | 32.32 KB | -0.68 KB |
| 性能测试数据_DOCX2_988KB.docx | 988 KB | 987.88 KB | -0.12 KB |
| 性能测试数据_PDF3_4016KB.pdf | 4016 KB | 4017.64 KB | +1.64 KB |
| 性能测试数据_PDF4_12685KB.pdf | 12685 KB | 12682.09 KB | -2.91 KB |

## 技术原理

### 核心算法

1. **BMP 图片填充**: 使用无压缩的 BMP 格式图片，文件大小与像素数量呈线性关系
2. **迭代调整**: 根据实际生成大小与目标大小的差距，动态调整图片尺寸
3. **误差收敛**: 通常 3-5 次迭代即可将误差控制在 1% 以内

### 代码示例

```python
def generate_pptx_with_size(target_size_kb, output_path):
    """生成指定大小的 PPTX 文件"""
    target_bytes = target_size_kb * 1024
    
    # 初始估计：图片约占文件大小的 80%
    img_ratio = 0.80
    
    for iteration in range(10):
        # 计算需要的图片大小
        img_bytes = int((target_bytes - base_size) / img_ratio)
        
        # 生成 BMP 图片（每像素 3 字节 RGB）
        pixels = img_bytes // 3
        width = int((pixels ** 0.5) * 1.5)
        height = pixels // width
        
        # 创建文件...
        
        # 检查实际大小并调整比例
        actual_size = os.path.getsize(output_path)
        diff = actual_size - target_bytes
        
        if abs(diff) < 1024:  # 误差小于 1KB
            break
            
        img_ratio = img_bytes / (actual_size - base_size)
```

## 注意事项

1. **PDF 精度**: 由于 reportlab 对 BMP 图片嵌入存在"阶梯效应"，超大 PDF 文件（>10MB）的误差可能达到 3-5KB
2. **文件内容**: 所有生成的文件都包含可读的中文标题和说明，不是空白文件
3. **跨平台**: 脚本在 Windows/Linux/macOS 上均可运行

## 许可证

MIT License
