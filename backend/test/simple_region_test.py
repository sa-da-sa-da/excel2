import sys
import os

# 添加当前目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

def simple_region_test():
    try:
        # 测试区域合并功能
        print("开始测试区域合并功能...")
        
        # 模拟一些相邻的条件格式差异
        test_differences = [
            {
                'type': 'conditional_format',
                'sheet': '成绩表',
                'cell': 'C3',
                'description': '单元格 C3 条件格式不匹配'
            },
            {
                'type': 'conditional_format',
                'sheet': '成绩表',
                'cell': 'C4',
                'description': '单元格 C4 条件格式不匹配'
            },
            {
                'type': 'conditional_format',
                'sheet': '成绩表',
                'cell': 'C5',
                'description': '单元格 C5 条件格式不匹配'
            },
            {
                'type': 'conditional_format',
                'sheet': '成绩表',
                'cell': 'D3',
                'description': '单元格 D3 条件格式不匹配'
            },
            {
                'type': 'conditional_format',
                'sheet': '成绩表',
                'cell': 'D4',
                'description': '单元格 D4 条件格式不匹配'
            },
            {
                'type': 'conditional_format',
                'sheet': '成绩表',
                'cell': 'E10',
                'description': '单元格 E10 条件格式不匹配'
            },
            {
                'type': 'conditional_format',
                'sheet': '成绩表',
                'cell': 'E11',
                'description': '单元格 E11 条件格式不匹配'
            }
        ]
        
        print(f"模拟了 {len(test_differences)} 个条件格式差异")
        
        # 测试坐标解析功能
        from app.services.file_comparator import FileComparator
        comparator = FileComparator()
        
        print("\n测试坐标解析:")
        for diff in test_differences:
            coord = comparator._parse_cell_coordinate(diff['cell'])
            print(f"  {diff['cell']} -> {coord}")
        
        print("\n测试相邻检查:")
        for i in range(len(test_differences)-1):
            cell1 = test_differences[i]['cell']
            cell2 = test_differences[i+1]['cell']
            adjacent = comparator._are_cells_adjacent(cell1, cell2)
            print(f"  {cell1} 和 {cell2} 是否相邻: {adjacent}")
        
        print("\n测试区域合并:")
        # 按单元格坐标排序
        sorted_differences = sorted(test_differences, key=lambda x: comparator._parse_cell_coordinate(x['cell']))
        regions = comparator._merge_adjacent_cells_to_regions(sorted_differences)
        
        print(f"合并后得到 {len(regions)} 个区域:")
        for i, region in enumerate(regions):
            if isinstance(region, list):
                print(f"  区域 {i+1}: {region[0]['cell']} - {region[-1]['cell']} ({len(region)} 个单元格)")
            else:
                print(f"  单元格 {i+1}: {region['cell']}")
        
        print("\n=== 区域合并功能测试完成 ===")
        
    except Exception as e:
        print(f"测试过程中出错: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    simple_region_test()