import sys
import os

# 添加当前目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

def precise_region_test():
    try:
        print("开始精确测试区域合并...")
        
        # 创建明确的三个区域：
        # 1. C23:F23 (最大值区域)
        # 2. C24:F24 (最小值区域)
        # 3. F3:F22 (总计区域)
        differences = []
        
        # 添加C23:F23区域（最大值）
        for col in ['C', 'D', 'E', 'F']:
            coord = f"{col}23"
            differences.append({
                'type': 'cell_value',
                'sheet': '成绩表',
                'cell': coord,
                'description': f'单元格 {coord} 值不匹配'
            })
        
        # 添加C24:F24区域（最小值）
        for col in ['C', 'D', 'E', 'F']:
            coord = f"{col}24"
            differences.append({
                'type': 'cell_value',
                'sheet': '成绩表',
                'cell': coord,
                'description': f'单元格 {coord} 值不匹配'
            })
        
        # 添加F3:F22区域（总计）
        for row in range(3, 23):
            coord = f"F{row}"
            differences.append({
                'type': 'cell_value',
                'sheet': '成绩表',
                'cell': coord,
                'description': f'单元格 {coord} 值不匹配'
            })
        
        print(f"创建了 {len(differences)} 个单元格差异")
        print(f"  C23:F23区域: 4个单元格")
        print(f"  C24:F24区域: 4个单元格")
        print(f"  F3:F22区域: 20个单元格")
        
        # 显示所有差异
        print("\n所有单元格差异:")
        for diff in differences:
            print(f"  {diff['cell']}: {diff['description']}")
        
        # 使用文件对比器测试
        from app.services.file_comparator import FileComparator
        comparator = FileComparator()
        
        # 按坐标排序
        sorted_differences = sorted(differences, key=lambda x: comparator._parse_cell_coordinate(x['cell']))
        print(f"\n排序后的差异数量: {len(sorted_differences)}")
        
        # 显示排序后的前几个差异
        print("\n排序后的前10个差异:")
        for i, diff in enumerate(sorted_differences[:10]):
            print(f"  {i+1}. {diff['cell']}: {diff['description']}")
        
        # 测试完整的区域合并功能
        regions = comparator._merge_adjacent_cells_to_regions(sorted_differences)
        print(f"\n合并后得到 {len(regions)} 个区域:")
        
        # 详细显示每个区域
        for i, region in enumerate(regions):
            if isinstance(region, list):
                start_cell = region[0]['cell']
                end_cell = region[-1]['cell']
                cell_count = len(region)
                print(f"  区域 {i+1}: {start_cell} - {end_cell} ({cell_count} 个单元格)")
                # 显示区域中的部分单元格
                cell_list = [diff['cell'] for diff in region]
                if len(cell_list) > 10:
                    print(f"    包含单元格: {cell_list[:5]} ... {cell_list[-5:]}")
                else:
                    print(f"    包含单元格: {cell_list}")
            else:
                print(f"  单元格 {i+1}: {region['cell']}")
        
        print("\n=== 精确区域测试完成 ===")
        
    except Exception as e:
        print(f"测试过程中出错: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    precise_region_test()