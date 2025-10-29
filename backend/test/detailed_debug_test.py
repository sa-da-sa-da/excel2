import sys
import os

# 添加当前目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

def detailed_debug_test():
    try:
        print("开始详细调试测试...")
        
        # 创建所有差异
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
        
        # 使用文件对比器测试
        from app.services.file_comparator import FileComparator
        comparator = FileComparator()
        
        # 按类型和工作表分组差异点
        grouped_differences = {}
        for diff in differences:
            key = (diff['type'], diff.get('sheet', ''))
            if key not in grouped_differences:
                grouped_differences[key] = []
            grouped_differences[key].append(diff)
        
        print(f"\n分组后的差异:")
        for key, group in grouped_differences.items():
            print(f"  {key}: {len(group)} 个差异")
        
        # 测试公式组的处理
        formula_group = grouped_differences[('cell_formula', '成绩表')]
        print(f"\n公式组包含 {len(formula_group)} 个差异")
        
        # 按单元格坐标排序
        sorted_group = sorted(formula_group, key=lambda x: comparator._parse_cell_coordinate(x['cell']))
        print(f"排序后的公式组包含 {len(sorted_group)} 个差异")
        
        # 测试公式分组和合并
        regions = comparator._group_and_merge_formulas(sorted_group)
        print(f"\n公式分组和合并后得到 {len(regions)} 个区域:")
        for i, region in enumerate(regions):
            if isinstance(region, list):
                start_cell = region[0]['cell']
                end_cell = region[-1]['cell']
                cell_count = len(region)
                print(f"  区域 {i+1}: {start_cell} - {end_cell} ({cell_count} 个单元格)")
            else:
                print(f"  单元格 {i+1}: {region['cell']}")
        
        # 测试完整的评分点生成
        print(f"\n=== 测试完整的评分点生成 ===")
        merged_scoring_points = comparator.auto_generate_scoring_points_with_region_merge(differences)
        
        # 分类显示评分点
        formula_points = [p for p in merged_scoring_points if p['difference_type'] == '公式']
        value_points = [p for p in merged_scoring_points if p['difference_type'] == '单元格值']
        
        print(f"公式评分点: {len(formula_points)} 个")
        for point in formula_points:
            print(f"  {point['name']}: {point['description']} (分值: {point['points']})")
        
        print(f"单元格值评分点: {len(value_points)} 个")
        for point in value_points:
            print(f"  {point['name']}: {point['description']} (分值: {point['points']})")
        
        print(f"\n总评分点数: {len(merged_scoring_points)} 个")
        
        print("\n=== 详细调试测试完成 ===")
        
    except Exception as e:
        print(f"调试过程中出错: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    detailed_debug_test()