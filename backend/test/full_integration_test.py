import sys
import os

# 添加当前目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

def full_integration_test():
    try:
        print("开始完整集成测试...")
        
        # 模拟API调用流程
        from app.services.file_comparator import FileComparator
        from app.models.scoring_point import ScoringPoint
        from app import db
        
        # 创建测试数据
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
        
        # 使用文件对比器生成评分点建议
        comparator = FileComparator()
        scoring_point_suggestions = comparator.auto_generate_scoring_points_with_region_merge(differences)
        
        print(f"\n生成了 {len(scoring_point_suggestions)} 个评分点建议:")
        for i, suggestion in enumerate(scoring_point_suggestions):
            print(f"  {i+1}. {suggestion['name']}: {suggestion['description']} ({suggestion['points']}分)")
            print(f"     类型: {suggestion['difference_type']}")
            print(f"     地址: {suggestion['cell_address']}")
        
        # 模拟API保存到数据库的逻辑
        print(f"\n=== 模拟数据库保存 ===")
        saved_scoring_points = []
        
        for i, suggestion in enumerate(scoring_point_suggestions):
            scoring_point = {
                'template_id': 1,  # 模拟模板ID
                'name': suggestion['name'],
                'description': suggestion['description'],
                'points': suggestion['points'],
                'is_auto': True,
                'auto_criteria': suggestion.get('auto_criteria', {}),
                'cell_address': suggestion.get('cell_address', ''),
                'difference_type': suggestion.get('difference_type', ''),
                'question_content': suggestion.get('question_content', ''),
                'answer_content': suggestion.get('answer_content', ''),
                'order_index': i
            }
            saved_scoring_points.append(scoring_point)
        
        print(f"保存了 {len(saved_scoring_points)} 个评分点到数据库:")
        for point in saved_scoring_points:
            print(f"  - {point['name']}: {point['description']} ({point['points']}分)")
            print(f"    类型: {point['difference_type']}")
        
        # 验证问题
        print(f"\n=== 问题验证 ===")
        formula_points = [p for p in saved_scoring_points if p['difference_type'] == '公式']
        value_points = [p for p in saved_scoring_points if p['difference_type'] == '单元格值']
        
        print(f"公式评分点: {len(formula_points)} 个")
        for point in formula_points:
            print(f"  {point['name']}: {point['description']}")
            
        print(f"单元格值评分点: {len(value_points)} 个")
        for point in value_points:
            print(f"  {point['name']}: {point['description']}")
        
        if len(formula_points) > 0 and len(value_points) > 0:
            print("✅ 问题已解决：同时生成了公式和单元格值评分点")
        else:
            print("❌ 问题仍然存在")
        
        print("\n=== 集成测试完成 ===")
        
    except Exception as e:
        print(f"测试过程中出错: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    full_integration_test()