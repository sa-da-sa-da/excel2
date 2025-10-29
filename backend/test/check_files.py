import sys
import os

# 添加当前目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from app.services.file_comparator import FileComparator
from app.services.excel_processor import ExcelProcessor

def check_files():
    try:
        # 初始化文件路径（相对于当前脚本位置）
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
            
        print("文件存在，开始分析...")
        
        # 使用Excel处理器提取数据
        processor = ExcelProcessor()
        
        print("提取模板文件数据...")
        template_data = processor.extract_excel_data(template_path)
        
        print("提取答案文件数据...")
        answer_data = processor.extract_excel_data(answer_path)
        
        # 检查条件格式信息
        print("\n=== 模板文件条件格式信息 ===")
        if 'Sheet1' in template_data and 'cells' in template_data['Sheet1']:
            conditional_cells = []
            for coord, cell_info in template_data['Sheet1']['cells'].items():
                if 'conditional_formats' in cell_info and cell_info['conditional_formats']:
                    conditional_cells.append((coord, cell_info['conditional_formats']))
                    
            if conditional_cells:
                print(f"模板文件中找到 {len(conditional_cells)} 个包含条件格式的单元格:")
                for coord, formats in conditional_cells:
                    print(f"  单元格 {coord}: {formats}")
            else:
                print("模板文件中未找到条件格式")
        else:
            print("模板文件数据结构异常")
            
        print("\n=== 答案文件条件格式信息 ===")
        if 'Sheet1' in answer_data and 'cells' in answer_data['Sheet1']:
            conditional_cells = []
            for coord, cell_info in answer_data['Sheet1']['cells'].items():
                if 'conditional_formats' in cell_info and cell_info['conditional_formats']:
                    conditional_cells.append((coord, cell_info['conditional_formats']))
                    
            if conditional_cells:
                print(f"答案文件中找到 {len(conditional_cells)} 个包含条件格式的单元格:")
                for coord, formats in conditional_cells:
                    print(f"  单元格 {coord}: {formats}")
            else:
                print("答案文件中未找到条件格式")
        else:
            print("答案文件数据结构异常")
        
        # 使用文件对比器比较差异
        print("\n=== 文件对比结果 ===")
        comparator = FileComparator()
        differences = comparator.compare_files(template_path, answer_path)
        
        # 筛选条件格式差异
        conditional_diffs = [d for d in differences if d['type'] == 'conditional_format']
        
        print(f"发现 {len(differences)} 个总差异，其中条件格式差异 {len(conditional_diffs)} 个:")
        for diff in conditional_diffs:
            print(f"  - {diff['description']}")
            
        if len(conditional_diffs) == 0:
            print("未检测到条件格式差异，这可能意味着：")
            print("1. 两个文件的条件格式完全相同")
            print("2. 条件格式提取功能存在问题")
            print("3. 文件中实际上没有条件格式")
        
    except Exception as e:
        print(f"分析过程中出错: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    check_files()