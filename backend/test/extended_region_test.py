import sys
import os

# 添加当前目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

def extended_region_test():
    try:
        print("开始测试扩展的区域合并功能...")
        
        # 模拟多种类型的相邻差异
        test_differences = [
            # 条件格式差异 (C3:C5)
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
            
            # 单元格值差异 (D3:D5)
            {
                'type': 'cell_value',
                'sheet': '成绩表',
                'cell': 'D3',
                'description': '单元格 D3 值不匹配'
            },
            {
                'type': 'cell_value',
                'sheet': '成绩表',
                'cell': 'D4',
                'description': '单元格 D4 值不匹配'
            },
            {
                'type': 'cell_value',
                'sheet': '成绩表',
                'cell': 'D5',
                'description': '单元格 D5 值不匹配'
            },
            
            # 字体格式差异 (E3:E5)
            {
                'type': 'cell_format',
                'sheet': '成绩表',
                'cell': 'E3',
                'description': '单元格 E3 字体格式不匹配'
            },
            {
                'type': 'cell_format',
                'sheet': '成绩表',
                'cell': 'E4',
                'description': '单元格 E4 字体格式不匹配'
            },
            {
                'type': 'cell_format',
                'sheet': '成绩表',
                'cell': 'E5',
                'description': '单元格 E5 字体格式不匹配'
            },
            
            # 对齐方式差异 (F3:F5)
            {
                'type': 'cell_alignment',
                'sheet': '成绩表',
                'cell': 'F3',
                'description': '单元格 F3 对齐方式不匹配'
            },
            {
                'type': 'cell_alignment',
                'sheet': '成绩表',
                'cell': 'F4',
                'description': '单元格 F4 对齐方式不匹配'
            },
            {
                'type': 'cell_alignment',
                'sheet': '成绩表',
                'cell': 'F5',
                'description': '单元格 F5 对齐方式不匹配'
            },
            
            # 边框格式差异 (G3:G5)
            {
                'type': 'cell_border',
                'sheet': '成绩表',
                'cell': 'G3',
                'description': '单元格 G3 边框格式不匹配'
            },
            {
                'type': 'cell_border',
                'sheet': '成绩表',
                'cell': 'G4',
                'description': '单元格 G4 边框格式不匹配'
            },
            {
                'type': 'cell_border',
                'sheet': '成绩表',
                'cell': 'G5',
                'description': '单元格 G5 边框格式不匹配'
            },
            
            # 数字格式差异 (H3:H5)
            {
                'type': 'number_format',
                'sheet': '成绩表',
                'cell': 'H3',
                'description': '单元格 H3 数字格式不匹配'
            },
            {
                'type': 'number_format',
                'sheet': '成绩表',
                'cell': 'H4',
                'description': '单元格 H4 数字格式不匹配'
            },
            {
                'type': 'number_format',
                'sheet': '成绩表',
                'cell': 'H5',
                'description': '单元格 H5 数字格式不匹配'
            },
            
            # 公式差异 (I3:I5)
            {
                'type': 'cell_formula',
                'sheet': '成绩表',
                'cell': 'I3',
                'description': '单元格 I3 公式不匹配'
            },
            {
                'type': 'cell_formula',
                'sheet': '成绩表',
                'cell': 'I4',
                'description': '单元格 I4 公式不匹配'
            },
            {
                'type': 'cell_formula',
                'sheet': '成绩表',
                'cell': 'I5',
                'description': '单元格 I5 公式不匹配'
            },
            
            # 非连续的单个差异（不应合并）
            {
                'type': 'cell_value',
                'sheet': '成绩表',
                'cell': 'K10',
                'description': '单元格 K10 值不匹配'
            }
        ]
        
        print(f"模拟了 {len(test_differences)} 个差异")
        
        # 测试区域合并功能
        from app.services.file_comparator import FileComparator
        comparator = FileComparator()
        
        # 使用区域合并方法生成评分点
        merged_scoring_points = comparator.auto_generate_scoring_points_with_region_merge(test_differences)
        
        print(f"\n合并后生成了 {len(merged_scoring_points)} 个评分点:")
        
        # 按类型统计
        type_count = {}
        region_count = 0
        single_count = 0
        
        for point in merged_scoring_points:
            diff_type = point['difference_type']
            if diff_type not in type_count:
                type_count[diff_type] = 0
            type_count[diff_type] += 1
            
            # 判断是区域还是单个单元格
            if ':' in point['name']:
                region_count += 1
                print(f"  区域评分点: {point['name']} ({point['difference_type']}) - 分值: {point['points']}")
            else:
                single_count += 1
                print(f"  单元格评分点: {point['name']} ({point['difference_type']}) - 分值: {point['points']}")
        
        print(f"\n=== 统计结果 ===")
        print(f"原始差异数量: {len(test_differences)}")
        print(f"合并后评分点数量: {len(merged_scoring_points)}")
        print(f"减少数量: {len(test_differences) - len(merged_scoring_points)} ({(len(test_differences) - len(merged_scoring_points))/len(test_differences)*100:.1f}%)")
        print(f"区域评分点: {region_count} 个")
        print(f"单个单元格评分点: {single_count} 个")
        
        print("\n各类型评分点统计:")
        for diff_type, count in type_count.items():
            print(f"  {diff_type}: {count} 个")
        
        print("\n=== 扩展区域合并功能测试完成 ===")
        
    except Exception as e:
        print(f"测试过程中出错: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    extended_region_test()