import sys
import os

# 添加当前目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

def debug_difference_detection():
    try:
        print("开始调试差异识别功能...")
        
        # 使用文件对比器直接对比两个测试文件
        from app.services.file_comparator import FileComparator
        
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
            
        print("✅ 文件存在，开始对比...")
        
        # 创建文件对比器
        comparator = FileComparator()
        
        # 对比文件
        differences = comparator.compare_files(template_file, task_file)
        
        print(f"\n发现 {len(differences)} 个差异:")
        
        # 按类型统计差异
        type_count = {}
        for diff in differences:
            diff_type = diff.get('type', 'unknown')
            if diff_type not in type_count:
                type_count[diff_type] = 0
            type_count[diff_type] += 1
            
        print("\n差异类型统计:")
        for diff_type, count in type_count.items():
            print(f"  {diff_type}: {count} 个")
            
        # 显示前10个差异的详细信息
        print("\n前10个差异详情:")
        for i, diff in enumerate(differences[:10]):
            print(f"  {i+1}. 类型: {diff.get('type', 'unknown')}")
            print(f"     工作表: {diff.get('sheet', 'unknown')}")
            print(f"     单元格: {diff.get('cell', 'unknown')}")
            if 'description' in diff:
                print(f"     描述: {diff['description']}")
            if 'template_formula' in diff:
                print(f"     模板公式: {diff['template_formula']}")
            if 'task_formula' in diff:
                print(f"     答案公式: {diff['task_formula']}")
            print()
            
        # 检查是否有公式相关的差异
        formula_differences = [diff for diff in differences if diff.get('type') == 'cell_formula']
        value_differences = [diff for diff in differences if diff.get('type') == 'cell_value']
        
        print(f"=== 公式差异 ===")
        print(f"公式差异数量: {len(formula_differences)}")
        for diff in formula_differences[:5]:  # 显示前5个
            print(f"  {diff.get('cell', 'unknown')}: {diff.get('description', '')}")
            
        print(f"\n=== 值差异 ===")
        print(f"值差异数量: {len(value_differences)}")
        for diff in value_differences[:5]:  # 显示前5个
            print(f"  {diff.get('cell', 'unknown')}: {diff.get('description', '')}")
            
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
        for point_type, count in point_type_count.items():
            print(f"  {point_type}: {count} 个")
            
        # 显示评分点详情
        print("\n评分点详情:")
        for i, point in enumerate(scoring_points):
            print(f"  {i+1}. 名称: {point.get('name', 'unknown')}")
            print(f"     描述: {point.get('description', 'unknown')}")
            print(f"     类型: {point.get('difference_type', 'unknown')}")
            print(f"     分值: {point.get('points', 0)}")
            print(f"     地址: {point.get('cell_address', 'unknown')}")
            print()
        
        print("=== 调试完成 ===")
        
    except Exception as e:
        print(f"调试过程中出错: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    debug_difference_detection()