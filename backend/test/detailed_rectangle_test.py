import sys
import os

# 添加当前目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

def detailed_rectangle_test():
    try:
        print("开始详细测试矩形区域识别...")
        
        # 创建一个明确的C23:F24区域
        differences = []
        for row in range(23, 25):  # 23-24行
            for col in ['C', 'D', 'E', 'F']:  # C-F列
                coord = f"{col}{row}"
                differences.append({
                    'type': 'cell_value',
                    'sheet': '成绩表',
                    'cell': coord,
                    'description': f'单元格 {coord} 值不匹配'
                })
        
        print(f"创建了 {len(differences)} 个单元格差异 (C23:F24区域)")
        
        # 显示所有差异
        print("\n所有单元格差异:")
        for diff in differences:
            print(f"  {diff['cell']}: {diff['description']}")
        
        # 使用文件对比器测试
        from app.services.file_comparator import FileComparator
        comparator = FileComparator()
        
        # 测试坐标解析
        print("\n=== 坐标解析测试 ===")
        for diff in differences:
            coord = diff['cell']
            parsed = comparator._parse_cell_coordinate(coord)
            print(f"  {coord} -> 列:{parsed[0]}, 行:{parsed[1]}")
        
        # 测试矩形区域形成
        print("\n=== 矩形区域形成测试 ===")
        rect_regions = comparator._form_rectangular_regions(differences)
        print(f"形成 {len(rect_regions)} 个区域:")
        
        for i, region in enumerate(rect_regions):
            if isinstance(region, list):
                start_cell = region[0]['cell']
                end_cell = region[-1]['cell']
                cell_count = len(region)
                print(f"  矩形区域 {i+1}: {start_cell} - {end_cell} ({cell_count} 个单元格)")
                # 显示区域中的所有单元格
                print(f"    包含单元格: {[diff['cell'] for diff in region]}")
            else:
                print(f"  单元格 {i+1}: {region['cell']}")
        
        # 测试扩展到矩形的功能
        print("\n=== 扩展到矩形测试 ===")
        coords = {}
        for diff in differences:
            coord = diff['cell']
            parsed = comparator._parse_cell_coordinate(coord)
            coords[coord] = {'diff': diff, 'col': parsed[0], 'row': parsed[1]}
        
        processed = set()
        if differences:
            start_coord = differences[0]['cell']
            print(f"从 {start_coord} 开始扩展")
            rect_cells = comparator._expand_to_rectangle(start_coord, coords, processed)
            print(f"扩展得到 {len(rect_cells)} 个单元格: {rect_cells}")
        
        print("\n=== 详细矩形测试完成 ===")
        
    except Exception as e:
        print(f"测试过程中出错: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    detailed_rectangle_test()