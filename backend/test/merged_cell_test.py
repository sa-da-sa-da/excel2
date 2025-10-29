import sys
import os

# 添加当前目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

def merged_cell_test():
    try:
        print("开始测试合并单元格识别功能...")
        
        # 模拟合并单元格差异
        test_differences = [
            {
                'type': 'missing_merged_range',
                'sheet': '成绩表',
                'merged_range': 'A1:F1',
                'description': '任务文件缺少合并单元格: A1:F1'
            },
            {
                'type': 'extra_merged_range',
                'sheet': '成绩表',
                'merged_range': 'B2:D2',
                'description': '任务文件包含额外的合并单元格: B2:D2'
            }
        ]
        
        print(f"模拟了 {len(test_differences)} 个合并单元格差异")
        
        # 测试评分点生成
        from app.services.file_comparator import FileComparator
        comparator = FileComparator()
        
        # 使用原有方法生成评分点
        original_scoring_points = comparator.auto_generate_scoring_points(test_differences)
        print(f"\n使用原有方法生成了 {len(original_scoring_points)} 个评分点:")
        for point in original_scoring_points:
            print(f"  {point['name']}: {point['description']} (分值: {point['points']})")
        
        # 使用区域合并方法生成评分点
        merged_scoring_points = comparator.auto_generate_scoring_points_with_region_merge(test_differences)
        print(f"\n使用区域合并方法生成了 {len(merged_scoring_points)} 个评分点:")
        for point in merged_scoring_points:
            print(f"  {point['name']}: {point['description']} (分值: {point['points']})")
        
        print("\n=== 合并单元格识别功能测试完成 ===")
        
    except Exception as e:
        print(f"测试过程中出错: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    merged_cell_test()