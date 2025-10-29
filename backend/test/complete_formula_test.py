import sys
import os

# 添加当前目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

def complete_formula_test():
    try:
        print("开始完整测试公式感知的区域合并...")
        
        # 创建包含所有相关单元格的完整差异列表
        differences = []
        
        # 添加F3:F22区域（总计，使用SUM公式）
        for row in range(3, 23):
            coord = f"F{row}"
            differences.append({
                'type': 'cell_formula',
                'sheet': '成绩表',
                'cell': coord,
                'template_formula': '=SUM(C{0}:E{0})'.format(row),
                'task_formula': '=SUM(C{0}:E{0})'.format(row),
                'description': f'单元格 {coord} 公式不匹配'
            })
        
        # 添加F23（最大值，使用MAX公式）
        differences.append({
            'type': 'cell_formula',
            'sheet': '成绩表',
            'cell': 'F23',
            'template_formula': '=MAX(C23:E23)',
            'task_formula': '=MAX(C23:E23)',
            'description': '单元格 F23 公式不匹配'
        })
        
        # 添加F24（最小值，使用MIN公式）
        differences.append({
            'type': 'cell_formula',
            'sheet': '成绩表',
            'cell': 'F24',
            'template_formula': '=MIN(C24:E24)',
            'task_formula': '=MIN(C24:E24)',
            'description': '单元格 F24 公式不匹配'
        })
        
        # 添加C23:E23区域（最大值数据）
        for col in ['C', 'D', 'E']:
            coord = f"{col}23"
            differences.append({
                'type': 'cell_value',
                'sheet': '成绩表',
                'cell': coord,
                'description': f'单元格 {coord} 值不匹配'
            })
        
        # 添加C24:E24区域（最小值数据）
        for col in ['C', 'D', 'E']:
            coord = f"{col}24"
            differences.append({
                'type': 'cell_value',
                'sheet': '成绩表',
                'cell': coord,
                'description': f'单元格 {coord} 值不匹配'
            })
        
        print(f"创建了 {len(differences)} 个差异")
        
        # 显示所有公式差异
        print("\n公式差异详情:")
        formula_diffs = [diff for diff in differences if diff['type'] == 'cell_formula']
        for diff in formula_diffs:
            print(f"  {diff['cell']}: {diff['template_formula']}")
        
        # 使用文件对比器测试
        from app.services.file_comparator import FileComparator
        comparator = FileComparator()
        
        # 测试公式分组功能
        print("\n=== 测试公式分组功能 ===")
        sorted_formulas = sorted(formula_diffs, key=lambda x: comparator._parse_cell_coordinate(x['cell']))
        function_groups = {}
        for diff in sorted_formulas:
            formula = diff.get('template_formula', '') or diff.get('task_formula', '')
            func_name = comparator._extract_formula_function(formula)
            if func_name not in function_groups:
                function_groups[func_name] = []
            function_groups[func_name].append(diff)
        
        print(f"按函数分组:")
        for func_name, group in function_groups.items():
            cells = [diff['cell'] for diff in group]
            print(f"  {func_name}: {cells}")
        
        # 测试完整的区域合并功能
        merged_scoring_points = comparator.auto_generate_scoring_points_with_region_merge(differences)
        formula_scoring_points = [p for p in merged_scoring_points if p['difference_type'] == '公式']
        value_scoring_points = [p for p in merged_scoring_points if p['difference_type'] == '单元格值']
        
        print(f"\n生成的公式评分点: {len(formula_scoring_points)} 个")
        print("公式评分点详情:")
        for point in formula_scoring_points:
            print(f"  {point['name']}: {point['description']} (分值: {point['points']})")
            print(f"    地址: {point['cell_address']}")
        
        print(f"\n生成的单元格值评分点: {len(value_scoring_points)} 个")
        print("单元格值评分点详情:")
        for point in value_scoring_points:
            print(f"  {point['name']}: {point['description']} (分值: {point['points']})")
            print(f"    地址: {point['cell_address']}")
        
        print("\n=== 完整公式测试完成 ===")
        
    except Exception as e:
        print(f"测试过程中出错: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    complete_formula_test()