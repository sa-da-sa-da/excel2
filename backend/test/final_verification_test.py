import sys
import os

# 添加当前目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

def final_verification_test():
    try:
        print("开始最终验证测试...")
        
        # 模拟完整的系统流程
        from app.services.file_comparator import FileComparator
        
        # 创建测试数据 - 模拟真实场景
        differences = []
        
        # 添加F3:F22区域（总计，使用SUM公式）- 这些单元格既有值差异也有公式
        for row in range(3, 23):
            coord = f"F{row}"
            differences.append({
                'type': 'cell_value',  # 单元格值差异类型
                'sheet': '成绩表',
                'cell': coord,
                'template_value': 100,  # 模板值
                'task_value': 95,       # 学生值
                'template_formula': '=SUM(C{0}:E{0})'.format(row),  # 模板公式
                'task_formula': '=SUM(C{0}:E{0})'.format(row),     # 学生公式
                'description': f'单元格 {coord} 值不匹配'
            })
        
        # 添加F23（最大值，使用MAX公式）- 单个单元格
        differences.append({
            'type': 'cell_value',  # 单元格值差异类型
            'sheet': '成绩表',
            'cell': 'F23',
            'template_value': 95,   # 模板值
            'task_value': 90,       # 学生值
            'template_formula': '=MAX(C23:E23)',  # 模板公式
            'task_formula': '=MAX(C23:E23)',      # 学生公式
            'description': '单元格 F23 值不匹配'
        })
        
        # 添加F24（最小值，使用MIN公式）- 单个单元格
        differences.append({
            'type': 'cell_value',  # 单元格值差异类型
            'sheet': '成绩表',
            'cell': 'F24',
            'template_value': 85,   # 模板值
            'task_value': 80,       # 学生值
            'template_formula': '=MIN(C24:E24)',  # 模板公式
            'task_formula': '=MIN(C24:E24)',      # 学生公式
            'description': '单元格 F24 值不匹配'
        })
        
        # 添加一些纯值差异（无公式）
        for col in ['C', 'D', 'E']:
            coord = f"{col}23"
            differences.append({
                'type': 'cell_value',  # 单元格值差异类型
                'sheet': '成绩表',
                'cell': coord,
                'template_value': 95,   # 模板值
                'task_value': 90,       # 学生值
                'description': f'单元格 {coord} 值不匹配'
            })
        
        for col in ['C', 'D', 'E']:
            coord = f"{col}24"
            differences.append({
                'type': 'cell_value',  # 单元格值差异类型
                'sheet': '成绩表',
                'cell': coord,
                'template_value': 85,   # 模板值
                'task_value': 80,       # 学生值
                'description': f'单元格 {coord} 值不匹配'
            })
        
        print(f"创建了 {len(differences)} 个差异")
        
        # 使用文件对比器生成评分点建议
        comparator = FileComparator()
        scoring_point_suggestions = comparator.auto_generate_scoring_points_with_region_merge(differences)
        
        print(f"\n生成了 {len(scoring_point_suggestions)} 个评分点建议:")
        for i, suggestion in enumerate(scoring_point_suggestions):
            print(f"  {i+1}. {suggestion['name']}")
            print(f"     描述: {suggestion['description']}")
            print(f"     分值: {suggestion['points']}分")
            print(f"     类型: {suggestion['difference_type']}")
            print(f"     地址: {suggestion['cell_address']}")
            print()
        
        # 验证生成的评分点类型
        print("=== 评分点类型验证 ===")
        formula_points = [p for p in scoring_point_suggestions if p['difference_type'] == '公式']
        value_points_with_formula = [p for p in scoring_point_suggestions if '涉及公式检测' in p['description']]
        pure_value_points = [p for p in scoring_point_suggestions if p['difference_type'] == '单元格值' and '涉及公式检测' not in p['description']]
        
        print(f"公式评分点: {len(formula_points)} 个")
        for point in formula_points:
            print(f"  - {point['name']}: {point['description']}")
            
        print(f"单元格值评分点（涉及公式检测）: {len(value_points_with_formula)} 个")
        for point in value_points_with_formula:
            print(f"  - {point['name']}: {point['description']}")
            
        print(f"纯单元格值评分点: {len(pure_value_points)} 个")
        for point in pure_value_points:
            print(f"  - {point['name']}: {point['description']}")
        
        # 验证是否满足要求
        print(f"\n=== 最终验证结果 ===")
        if len(formula_points) > 0 and len(value_points_with_formula) > 0:
            print("✅ 成功：同时生成了公式评分点和单元格值评分点")
            print("✅ 成功：实现了Excel公式与值双重检测")
        else:
            print("❌ 失败：没有同时生成公式和单元格值评分点")
            
        # 验证区域合并功能
        print(f"\n=== 区域合并功能验证 ===")
        # 检查是否有区域（包含多个单元格）
        region_points = [p for p in scoring_point_suggestions if ':' in p['name']]
        single_cell_points = [p for p in scoring_point_suggestions if ':' not in p['name']]
        
        print(f"区域评分点: {len(region_points)} 个")
        for point in region_points:
            print(f"  - {point['name']}: {point['description']}")
            
        print(f"单个单元格评分点: {len(single_cell_points)} 个")
        for point in single_cell_points:
            print(f"  - {point['name']}: {point['description']}")
        
        if len(region_points) > 0:
            print("✅ 成功：实现了区域合并功能")
        else:
            print("❌ 失败：没有实现区域合并功能")
        
        print("\n=== 最终验证测试完成 ===")
        
    except Exception as e:
        print(f"测试过程中出错: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    final_verification_test()