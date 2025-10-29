import sys
import os

# 添加当前目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

def debug_formula_merge():
    try:
        print("开始调试公式合并功能...")
        
        # 创建公式差异
        formula_diffs = []
        
        # 添加F3:F22区域（总计，使用SUM公式）
        for row in range(3, 23):
            coord = f"F{row}"
            formula_diffs.append({
                'type': 'cell_formula',
                'sheet': '成绩表',
                'cell': coord,
                'template_formula': '=SUM(C{0}:E{0})'.format(row),
                'task_formula': '=SUM(C{0}:E{0})'.format(row),
                'description': f'单元格 {coord} 公式不匹配'
            })
        
        # 添加F23（最大值，使用MAX公式）
        formula_diffs.append({
            'type': 'cell_formula',
            'sheet': '成绩表',
            'cell': 'F23',
            'template_formula': '=MAX(C23:E23)',
            'task_formula': '=MAX(C23:E23)',
            'description': '单元格 F23 公式不匹配'
        })
        
        # 添加F24（最小值，使用MIN公式）
        formula_diffs.append({
            'type': 'cell_formula',
            'sheet': '成绩表',
            'cell': 'F24',
            'template_formula': '=MIN(C24:E24)',
            'task_formula': '=MIN(C24:E24)',
            'description': '单元格 F24 公式不匹配'
        })
        
        print(f"创建了 {len(formula_diffs)} 个公式差异")
        
        # 使用文件对比器测试
        from app.services.file_comparator import FileComparator
        comparator = FileComparator()
        
        # 测试公式分组和合并功能
        print("\n=== 测试公式分组和合并功能 ===")
        sorted_formulas = sorted(formula_diffs, key=lambda x: comparator._parse_cell_coordinate(x['cell']))
        
        # 调用_group_and_merge_formulas方法
        regions = comparator._group_and_merge_formulas(sorted_formulas)
        
        print(f"合并后得到 {len(regions)} 个区域:")
        for i, region in enumerate(regions):
            if isinstance(region, list):
                start_cell = region[0]['cell']
                end_cell = region[-1]['cell']
                cell_count = len(region)
                print(f"  区域 {i+1}: {start_cell} - {end_cell} ({cell_count} 个单元格)")
            else:
                print(f"  单元格 {i+1}: {region['cell']}")
        
        print("\n=== 调试完成 ===")
        
    except Exception as e:
        print(f"调试过程中出错: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    debug_formula_merge()