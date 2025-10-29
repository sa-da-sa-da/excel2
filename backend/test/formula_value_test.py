import sys
import os

# 添加当前目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

def formula_value_test():
    try:
        print("开始测试公式和值的检测...")
        
        # 创建包含公式和值的差异
        differences = []
        
        # 添加F3:F22区域（总计，使用SUM公式）
        for row in range(3, 23):
            coord = f"F{row}"
            differences.append({
                'type': 'cell_value',  # 单元格值差异
                'sheet': '成绩表',
                'cell': coord,
                'template_value': 100,  # 模板值
                'task_value': 95,       # 学生值
                'template_formula': '=SUM(C{0}:E{0})'.format(row),  # 模板公式
                'task_formula': '=SUM(C{0}:E{0})'.format(row),     # 学生公式
                'description': f'单元格 {coord} 值不匹配'
            })
        
        # 添加F23（最大值，使用MAX公式）
        differences.append({
            'type': 'cell_value',  # 单元格值差异
            'sheet': '成绩表',
            'cell': 'F23',
            'template_value': 95,   # 模板值
            'task_value': 90,       # 学生值
            'template_formula': '=MAX(C23:E23)',  # 模板公式
            'task_formula': '=MAX(C23:E23)',      # 学生公式
            'description': '单元格 F23 值不匹配'
        })
        
        # 添加F24（最小值，使用MIN公式）
        differences.append({
            'type': 'cell_value',  # 单元格值差异
            'sheet': '成绩表',
            'cell': 'F24',
            'template_value': 85,   # 模板值
            'task_value': 80,       # 学生值
            'template_formula': '=MIN(C24:E24)',  # 模板公式
            'task_formula': '=MIN(C24:E24)',      # 学生公式
            'description': '单元格 F24 值不匹配'
        })
        
        print(f"创建了 {len(differences)} 个差异")
        
        # 显示差异详情
        print("\n差异详情:")
        for diff in differences:
            print(f"  {diff['cell']}: 类型={diff['type']}, 值={diff['template_value']}->{diff['task_value']}")
            if diff.get('template_formula'):
                print(f"    公式: {diff['template_formula']}")
        
        # 使用文件对比器测试
        from app.services.file_comparator import FileComparator
        comparator = FileComparator()
        
        # 测试评分点生成
        merged_scoring_points = comparator.auto_generate_scoring_points_with_region_merge(differences)
        
        # 分类显示评分点
        formula_points = [p for p in merged_scoring_points if p['difference_type'] == '公式']
        value_points = [p for p in merged_scoring_points if p['difference_type'] == '单元格值']
        
        print(f"\n生成的公式评分点: {len(formula_points)} 个")
        for point in formula_points:
            print(f"  {point['name']}: {point['description']} (分值: {point['points']})")
        
        print(f"\n生成的单元格值评分点: {len(value_points)} 个")
        for point in value_points:
            print(f"  {point['name']}: {point['description']} (分值: {point['points']})")
        
        print(f"\n总评分点数: {len(merged_scoring_points)} 个")
        
        # 验证问题
        print(f"\n=== 问题验证 ===")
        if len(formula_points) == 0:
            print("❌ 问题确认：没有生成公式评分点")
        else:
            print("✅ 公式评分点已生成")
            
        if len(value_points) > 0:
            print("✅ 单元格值评分点已生成")
        else:
            print("❌ 没有生成单元格值评分点")
        
        print("\n=== 测试完成 ===")
        
    except Exception as e:
        print(f"测试过程中出错: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    formula_value_test()