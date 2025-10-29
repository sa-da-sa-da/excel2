import sys
import os

# 添加当前目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

def border_analysis():
    try:
        # 初始化文件路径
        current_dir = os.path.dirname(__file__)
        template_path = os.path.join(current_dir, "2025 05 excel练习模板文件.xlsx")
        answer_path = os.path.join(current_dir, "2025 05 excel练习答案文件.xlsx")
        
        # 检查文件是否存在
        if not os.path.exists(template_path):
            print(f"模板文件不存在: {template_path}")
            return
            
        if not os.path.exists(answer_path):
            print(f"答案文件不存在: {answer_path}")
            return
            
        print("文件存在，开始边框分析...")
        
        # 使用Excel处理器提取数据
        from app.services.excel_processor import ExcelProcessor
        processor = ExcelProcessor()
        
        # 提取Excel数据
        template_data = processor.extract_excel_data(template_path)
        answer_data = processor.extract_excel_data(answer_path)
        
        print("Excel数据提取完成")
        
        # 分析边框信息
        print("\n=== 模板文件边框信息 ===")
        sheet_name = "成绩表"
        if sheet_name in template_data:
            cells = template_data[sheet_name]["cells"]
            border_counts = {}
            for coord, cell in cells.items():
                border = cell["format"]["border"]
                if border not in border_counts:
                    border_counts[border] = 0
                border_counts[border] += 1
            
            print(f"边框样式统计:")
            for border, count in border_counts.items():
                print(f"  {border}: {count} 个单元格")
        
        print("\n=== 答案文件边框信息 ===")
        if sheet_name in answer_data:
            cells = answer_data[sheet_name]["cells"]
            border_counts = {}
            for coord, cell in cells.items():
                border = cell["format"]["border"]
                if border not in border_counts:
                    border_counts[border] = 0
                border_counts[border] += 1
            
            print(f"边框样式统计:")
            for border, count in border_counts.items():
                print(f"  {border}: {count} 个单元格")
        
        # 使用文件对比器对比文件
        from app.services.file_comparator import FileComparator
        comparator = FileComparator()
        differences = comparator.compare_files(template_path, answer_path)
        
        print(f"\n文件对比完成，发现 {len(differences)} 个差异")
        
        # 筛选边框相关差异
        border_differences = [d for d in differences if d['type'] in ['cell_border', 'region_border_missing', 'region_border_mismatch', 'region_border_extra']]
        print(f"其中边框相关差异: {len(border_differences)} 个")
        
        # 显示边框差异
        for diff in border_differences:
            print(f"  {diff['type']}: {diff['description']}")
        
        print("\n=== 边框分析完成 ===")
        
    except Exception as e:
        print(f"分析过程中出错: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    border_analysis()