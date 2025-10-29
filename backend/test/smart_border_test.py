import sys
import os

# 添加当前目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

def smart_border_test():
    try:
        print("开始测试智能边框识别功能...")
        
        # 模拟A1:F24区域的边框差异
        mismatched_cells = []
        for row in range(1, 25):  # 1-24行
            for col in ['A', 'B', 'C', 'D', 'E', 'F']:
                coord = f"{col}{row}"
                mismatched_cells.append({
                    'coord': coord,
                    'template_border': 'none',
                    'task_border': 'all_solid'
                })
        
        print(f"模拟了 {len(mismatched_cells)} 个边框差异单元格")
        
        # 测试区域识别
        from app.services.file_comparator import FileComparator
        comparator = FileComparator()
        
        # 测试矩形区域分析
        coords = [cell['coord'] for cell in mismatched_cells]
        region_info = comparator._analyze_rectangular_region(coords)
        
        if region_info:
            print(f"识别到矩形区域: {region_info['region']}")
            print(f"  起始列: {region_info['start_col']}, 结束列: {region_info['end_col']}")
            print(f"  起始行: {region_info['start_row']}, 结束行: {region_info['end_row']}")
        else:
            print("未识别到矩形区域")
        
        # 测试区域边框模式识别
        # 创建模拟的sheet_data（简化版）
        template_sheet_data = {"cells": {}}
        task_sheet_data = {"cells": {}}
        
        for cell_info in mismatched_cells:
            coord = cell_info['coord']
            template_sheet_data["cells"][coord] = {
                "format": {"border": cell_info['template_border']}
            }
            task_sheet_data["cells"][coord] = {
                "format": {"border": cell_info['task_border']}
            }
        
        patterns = comparator._identify_region_border_patterns(mismatched_cells, template_sheet_data, task_sheet_data)
        
        print(f"\n识别到 {len(patterns)} 个区域边框模式:")
        for pattern in patterns:
            print(f"  区域: {pattern['region']}")
            print(f"  描述: {pattern['description']}")
        
        print("\n=== 智能边框识别功能测试完成 ===")
        
    except Exception as e:
        print(f"测试过程中出错: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    smart_border_test()