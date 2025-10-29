import sys
import os

# 添加当前目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

def detailed_formula_test():
    try:
        print("开始详细公式差异测试...")
        
        # 使用文件对比器直接对比两个测试文件
        from app.services.file_comparator import FileComparator
        from app.services.excel_processor import ExcelProcessor
        
        # 使用您之前提供的测试文件路径
        template_file = r'd:\00同步文件\00程序\excel\backend\test\2025 05 excel练习模板文件.xlsx'
        task_file = r'd:\00同步文件\00程序\excel\backend\test\2025 05 excel练习答案文件.xlsx'
        
        print(f"模板文件: {template_file}")
        print(f"答案文件: {task_file}")
        
        # 检查文件是否存在
        if not os.path.exists(template_file):
            print(f"❌ 模板文件不存在: {template_file}")
            return
            
        if not os.path.exists(task_file):
            print(f"❌ 答案文件不存在: {task_file}")
            return
            
        print("✅ 文件存在，开始处理...")
        
        # 先测试Excel处理器是否能正确提取公式
        print("\n=== 测试Excel处理器公式提取 ===")
        processor = ExcelProcessor()
        
        # 处理模板文件
        template_data = processor.extract_excel_data(template_file)
        print("模板文件处理完成")
        
        # 处理答案文件
        task_data = processor.extract_excel_data(task_file)
        print("答案文件处理完成")
        
        # 检查特定单元格的公式提取情况
        sheet_name = "成绩表"
        test_cells = ["F3", "F4", "F5", "C23", "C24"]
        
        print(f"\n检查特定单元格的公式提取:")
        for cell in test_cells:
            template_cell = template_data.get(sheet_name, {}).get("cells", {}).get(cell)
            task_cell = task_data.get(sheet_name, {}).get("cells", {}).get(cell)
            
            if template_cell:
                template_formula = template_cell.get("formula")
                template_value = template_cell.get("value")
                print(f"  {cell} (模板): 公式={template_formula}, 值={template_value}")
                
            if task_cell:
                task_formula = task_cell.get("formula")
                task_value = task_cell.get("value")
                print(f"  {cell} (答案): 公式={task_formula}, 值={task_value}")
        
        # 现在测试文件对比器
        print(f"\n=== 测试文件对比器 ===")
        comparator = FileComparator()
        
        # 对比文件
        differences = comparator.compare_files(template_file, task_file)
        
        print(f"发现 {len(differences)} 个差异:")
        
        # 按类型统计差异
        type_count = {}
        for diff in differences:
            diff_type = diff.get('type', 'unknown')
            if diff_type not in type_count:
                type_count[diff_type] = 0
            type_count[diff_type] += 1
            
        print("\n差异类型统计:")
        for diff_type, count in sorted(type_count.items()):
            print(f"  {diff_type}: {count} 个")
            
        # 重点关注公式差异
        print(f"\n=== 公式差异详情 ===")
        formula_differences = [diff for diff in differences if diff.get('type') == 'cell_formula']
        value_differences = [diff for diff in differences if diff.get('type') == 'cell_value']
        
        print(f"公式差异数量: {len(formula_differences)}")
        for diff in formula_differences:
            print(f"  {diff.get('cell', 'unknown')}: {diff.get('description', '')}")
            if 'template_formula' in diff:
                print(f"    模板公式: {diff['template_formula']}")
            if 'task_formula' in diff:
                print(f"    答案公式: {diff['task_formula']}")
                
        print(f"\n值差异数量: {len(value_differences)}")
        # 显示前5个值差异
        for diff in value_differences[:5]:
            print(f"  {diff.get('cell', 'unknown')}: {diff.get('description', '')}")
            if 'template_formula' in diff:
                print(f"    模板公式: {diff['template_formula']}")
            if 'task_formula' in diff:
                print(f"    答案公式: {diff['task_formula']}")
            
        # 生成评分点建议
        print(f"\n=== 生成评分点建议 ===")
        scoring_points = comparator.auto_generate_scoring_points_with_region_merge(differences)
        
        print(f"生成了 {len(scoring_points)} 个评分点建议:")
        
        # 按类型统计评分点
        point_type_count = {}
        for point in scoring_points:
            point_type = point.get('difference_type', 'unknown')
            if point_type not in point_type_count:
                point_type_count[point_type] = 0
            point_type_count[point_type] += 1
            
        print("\n评分点类型统计:")
        for point_type, count in sorted(point_type_count.items()):
            print(f"  {point_type}: {count} 个")
            
        # 显示评分点详情，特别是公式相关的
        print("\n公式相关评分点:")
        formula_points = [p for p in scoring_points if p.get('difference_type') == '公式']
        value_points = [p for p in scoring_points if '涉及公式检测' in p.get('description', '')]
        
        print(f"公式评分点: {len(formula_points)} 个")
        for point in formula_points:
            print(f"  {point.get('name', 'unknown')}: {point.get('description', 'unknown')}")
            
        print(f"涉及公式检测的值评分点: {len(value_points)} 个")
        for point in value_points:
            print(f"  {point.get('name', 'unknown')}: {point.get('description', 'unknown')}")
        
        print("\n=== 详细公式测试完成 ===")
        
    except Exception as e:
        print(f"测试过程中出错: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    detailed_formula_test()