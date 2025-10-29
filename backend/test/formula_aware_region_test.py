import sys
import os

# 添加当前目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

def formula_aware_region_test():
    try:
        print("开始测试公式感知的区域合并...")
        
        # 模拟真实场景：
        # F3:F22 - 总计区域（使用SUM公式）
        # F23 - 最大值（使用MAX公式）
        # F24 - 最小值（使用MIN公式）
        # C23:E23 - 最大值区域
        # C24:E24 - 最小值区域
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
        
        # 添加C23:E23区域（最大值）
        for col in ['C', 'D', 'E']:
            coord = f"{col}23"
            differences.append({
                'type': 'cell_value',
                'sheet': '成绩表',
                'cell': coord,
                'description': f'单元格 {coord} 值不匹配'
            })
        
        # 添加C24:E24区域（最小值）
        for col in ['C', 'D', 'E']:
            coord = f"{col}24"
            differences.append({
                'type': 'cell_value',
                'sheet': '成绩表',
                'cell': coord,
                'description': f'单元格 {coord} 值不匹配'
            })
        
        print(f"创建了 {len(differences)} 个差异")
        
        # 显示差异详情
        print("\n差异详情:")
        for diff in differences:
            if diff['type'] == 'cell_formula':
                print(f"  {diff['cell']}: {diff['type']} - {diff['template_formula']}")
            else:
                print(f"  {diff['cell']}: {diff['type']}")
        
        # 使用文件对比器测试
        from app.services.file_comparator import FileComparator
        comparator = FileComparator()
        
        # 测试公式差异的区域合并
        merged_scoring_points = comparator.auto_generate_scoring_points_with_region_merge(differences)
        formula_scoring_points = [p for p in merged_scoring_points if p['difference_type'] == '公式']
        value_scoring_points = [p for p in merged_scoring_points if p['difference_type'] == '单元格值']
        
        print(f"\n生成的公式评分点: {len(formula_scoring_points)} 个")
        print("公式评分点详情:")
        for point in formula_scoring_points:
            print(f"  {point['name']}: {point['description']} (分值: {point['points']})")
        
        print(f"\n生成的单元格值评分点: {len(value_scoring_points)} 个")
        print("单元格值评分点详情:")
        for point in value_scoring_points:
            print(f"  {point['name']}: {point['description']} (分值: {point['points']})")
        
        # 验证是否正确分离了不同的公式功能
        print(f"\n=== 验证结果 ===")
        
        # 检查是否正确识别了三个不同的公式区域
        expected_formula_regions = ['F3:F22', 'F23', 'F24']
        actual_formula_regions = [point['name'] for point in formula_scoring_points]
        
        print(f"期望的公式区域: {expected_formula_regions}")
        print(f"实际的公式区域: {actual_formula_regions}")
        
        # 检查是否正确识别了两个值区域
        expected_value_regions = ['C23:E23', 'C24:E24']
        actual_value_regions = [point['cell_address'] for point in value_scoring_points]
        
        print(f"期望的值区域: {expected_value_regions}")
        print(f"实际的值区域: {actual_value_regions}")
        
        print("\n=== 公式感知区域合并测试完成 ===")
        
    except Exception as e:
        print(f"测试过程中出错: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    formula_aware_region_test()