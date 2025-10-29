import sys
import os

# 添加当前目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from app.services.file_comparator import FileComparator
from app.services.excel_processor import ExcelProcessor

def integration_test():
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
            
        print("文件存在，开始集成测试...")
        
        # 测试Excel处理器
        print("\n=== 测试Excel处理器 ===")
        processor = ExcelProcessor()
        
        print("提取模板文件数据...")
        template_data = processor.extract_excel_data(template_path)
        
        print("提取答案文件数据...")
        answer_data = processor.extract_excel_data(answer_path)
        
        # 检查条件格式信息
        sheet_name = '成绩表'
        print(f"\n模板文件 {sheet_name} 条件格式统计:")
        if sheet_name in template_data and 'cells' in template_data[sheet_name]:
            conditional_count = 0
            for coord, cell_info in template_data[sheet_name]['cells'].items():
                if 'conditional_formats' in cell_info and cell_info['conditional_formats']:
                    conditional_count += 1
            print(f"  包含条件格式的单元格数量: {conditional_count}")
        
        print(f"\n答案文件 {sheet_name} 条件格式统计:")
        if sheet_name in answer_data and 'cells' in answer_data[sheet_name]:
            conditional_count = 0
            for coord, cell_info in answer_data[sheet_name]['cells'].items():
                if 'conditional_formats' in cell_info and cell_info['conditional_formats']:
                    conditional_count += 1
            print(f"  包含条件格式的单元格数量: {conditional_count}")
        
        # 测试文件对比器
        print("\n=== 测试文件对比器 ===")
        comparator = FileComparator()
        differences = comparator.compare_files(template_path, answer_path)
        
        # 统计各类差异
        diff_types = {}
        for diff in differences:
            diff_type = diff['type']
            if diff_type not in diff_types:
                diff_types[diff_type] = 0
            diff_types[diff_type] += 1
            
        print(f"发现 {len(differences)} 个总差异，分类统计:")
        for diff_type, count in diff_types.items():
            print(f"  {diff_type}: {count} 个")
        
        # 详细显示条件格式差异
        conditional_diffs = [d for d in differences if d['type'] == 'conditional_format']
        print(f"\n条件格式差异详情 (共{len(conditional_diffs)}个):")
        for i, diff in enumerate(conditional_diffs[:10]):  # 只显示前10个
            print(f"  {diff['cell']}: {diff['description']}")
            
        if len(conditional_diffs) > 10:
            print(f"  ... 还有 {len(conditional_diffs) - 10} 个条件格式差异")
        
        # 测试自动生成评分点
        print("\n=== 测试自动生成评分点 ===")
        scoring_points = comparator.auto_generate_scoring_points(differences)
        
        # 统计各类评分点
        point_types = {}
        for point in scoring_points:
            point_type = point['difference_type']
            if point_type not in point_types:
                point_types[point_type] = 0
            point_types[point_type] += 1
            
        print(f"生成了 {len(scoring_points)} 个评分点，分类统计:")
        for point_type, count in point_types.items():
            print(f"  {point_type}: {count} 个")
        
        # 显示条件格式评分点
        conditional_points = [p for p in scoring_points if p['difference_type'] == '条件格式']
        print(f"\n条件格式评分点 (共{len(conditional_points)}个):")
        for i, point in enumerate(conditional_points[:5]):  # 只显示前5个
            print(f"  {point['name']}: {point['description']}")
            
        if len(conditional_points) > 5:
            print(f"  ... 还有 {len(conditional_points) - 5} 个条件格式评分点")
        
        print("\n=== 测试完成 ===")
        
    except Exception as e:
        print(f"测试过程中出错: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    integration_test()