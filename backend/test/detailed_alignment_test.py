import sys
import os

# 添加当前目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

def detailed_alignment_test():
    try:
        print("开始详细对齐方式测试...")
        
        # 模拟A1:F24区域的对齐方式差异
        alignment_differences = []
        for row in range(1, 25):  # 1-24行
            for col in ['A', 'B', 'C', 'D', 'E', 'F']:
                coord = f"{col}{row}"
                alignment_differences.append({
                    'type': 'cell_alignment',
                    'sheet': '成绩表',
                    'cell': coord,
                    'description': f'单元格 {coord} 对齐方式不匹配'
                })
        
        print(f"模拟了 {len(alignment_differences)} 个对齐方式差异")
        
        # 测试区域合并功能
        from app.services.file_comparator import FileComparator
        comparator = FileComparator()
        
        # 按坐标排序
        sorted_differences = sorted(alignment_differences, key=lambda x: comparator._parse_cell_coordinate(x['cell']))
        print(f"排序后的差异数量: {len(sorted_differences)}")
        
        # 尝试合并相邻单元格为区域
        regions = comparator._merge_adjacent_cells_to_regions(sorted_differences)
        print(f"合并后得到 {len(regions)} 个区域:")
        
        # 详细显示每个区域
        total_cells = 0
        for i, region in enumerate(regions):
            if isinstance(region, list):
                start_cell = region[0]['cell']
                end_cell = region[-1]['cell']
                cell_count = len(region)
                total_cells += cell_count
                print(f"  区域 {i+1}: {start_cell} - {end_cell} ({cell_count} 个单元格)")
            else:
                total_cells += 1
                print(f"  单元格 {i+1}: {region['cell']}")
        
        print(f"总单元格数: {total_cells}")
        
        # 检查是否可以进一步合并为一个大区域
        print("\n检查是否可以合并为一个大区域:")
        if len(regions) > 1:
            # 获取所有单元格坐标
            all_cells = []
            for region in regions:
                if isinstance(region, list):
                    for cell_info in region:
                        all_cells.append(cell_info['cell'])
                else:
                    all_cells.append(region['cell'])
            
            # 分析是否形成矩形区域
            region_info = comparator._analyze_rectangular_region(all_cells)
            if region_info:
                print(f"可以合并为一个大区域: {region_info['region']}")
                print(f"  起始列: {region_info['start_col']}, 结束列: {region_info['end_col']}")
                print(f"  起始行: {region_info['start_row']}, 结束行: {region_info['end_row']}")
            else:
                print("无法合并为一个大区域")
        else:
            print("已经是一个区域")
        
        print("\n=== 详细对齐方式测试完成 ===")
        
    except Exception as e:
        print(f"测试过程中出错: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    detailed_alignment_test()