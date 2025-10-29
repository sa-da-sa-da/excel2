import sys
import os

# 添加当前目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

def region_merge_debug():
    try:
        print("开始调试区域合并功能...")
        
        # 模拟您提到的场景：C23:F23（最大值区域）和C24:F24（最小值区域）
        # 以及F3:F22（总计区域）
        differences = []
        
        # 添加C23:F23区域的差异（最大值）
        for col in ['C', 'D', 'E', 'F']:
            coord = f"{col}23"
            differences.append({
                'type': 'cell_value',
                'sheet': '成绩表',
                'cell': coord,
                'description': f'单元格 {coord} 值不匹配'
            })
        
        # 添加C24:F24区域的差异（最小值）
        for col in ['C', 'D', 'E', 'F']:
            coord = f"{col}24"
            differences.append({
                'type': 'cell_value',
                'sheet': '成绩表',
                'cell': coord,
                'description': f'单元格 {coord} 值不匹配'
            })
        
        # 添加F3:F22区域的差异（总计）
        for row in range(3, 23):
            coord = f"F{row}"
            differences.append({
                'type': 'cell_value',
                'sheet': '成绩表',
                'cell': coord,
                'description': f'单元格 {coord} 值不匹配'
            })
        
        print(f"模拟了 {len(differences)} 个单元格值差异")
        
        # 使用文件对比器测试区域合并功能
        from app.services.file_comparator import FileComparator
        comparator = FileComparator()
        
        # 按坐标排序
        sorted_differences = sorted(differences, key=lambda x: comparator._parse_cell_coordinate(x['cell']))
        print(f"排序后的差异数量: {len(sorted_differences)}")
        
        # 显示排序后的前几个差异
        print("\n排序后的前10个差异:")
        for i, diff in enumerate(sorted_differences[:10]):
            print(f"  {i+1}. {diff['cell']}: {diff['description']}")
        
        # 尝试合并相邻单元格为区域
        regions = comparator._merge_adjacent_cells_to_regions(sorted_differences)
        print(f"\n合并后得到 {len(regions)} 个区域:")
        
        # 详细显示每个区域
        for i, region in enumerate(regions):
            if isinstance(region, list):
                start_cell = region[0]['cell']
                end_cell = region[-1]['cell']
                cell_count = len(region)
                print(f"  区域 {i+1}: {start_cell} - {end_cell} ({cell_count} 个单元格)")
            else:
                print(f"  单元格 {i+1}: {region['cell']}")
        
        # 测试区域合并功能
        merged_scoring_points = comparator.auto_generate_scoring_points_with_region_merge(differences)
        value_scoring_points = [p for p in merged_scoring_points if p['difference_type'] == '单元格值']
        print(f"\n生成的单元格值评分点: {len(value_scoring_points)} 个")
        
        # 显示评分点详情
        print("\n单元格值评分点详情:")
        region_count = 0
        cell_count = 0
        for point in value_scoring_points:
            if ':' in point['name']:
                region_count += 1
                print(f"  区域评分点: {point['name']}")
                print(f"    描述: {point['description']}")
                print(f"    分值: {point['points']}")
                print(f"    地址: {point['cell_address']}")
            else:
                cell_count += 1
                print(f"  单元格评分点: {point['name']} (分值: {point['points']})")
        
        print(f"\n=== 统计结果 ===")
        print(f"原始单元格值差异: {len(differences)} 个")
        print(f"合并后评分点: {len(value_scoring_points)} 个")
        print(f"区域评分点: {region_count} 个")
        print(f"单元格评分点: {cell_count} 个")
        print(f"减少数量: {len(differences) - len(value_scoring_points)} 个 ({(len(differences) - len(value_scoring_points))/len(differences)*100:.1f}%)")
        
        print("\n=== 区域合并调试完成 ===")
        
    except Exception as e:
        print(f"调试过程中出错: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    region_merge_debug()