import sys
import os

# 添加当前目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

def final_region_test():
    try:
        print("开始最终区域合并测试...")
        
        # 模拟真实的场景：
        # C23:F23 - 最大值区域
        # C24:F24 - 最小值区域  
        # F3:F22 - 总计区域
        # 我们希望将C23:F24识别为一个整体区域，F3:F22识别为另一个区域
        differences = []
        
        # 添加C23:F24区域（最大值和最小值）
        for row in range(23, 25):  # 23-24行
            for col in ['C', 'D', 'E', 'F']:  # C-F列
                coord = f"{col}{row}"
                differences.append({
                    'type': 'cell_value',
                    'sheet': '成绩表',
                    'cell': coord,
                    'description': f'单元格 {coord} 值不匹配'
                })
        
        # 添加F3:F22区域（总计）
        for row in range(3, 23):  # 3-22行
            coord = f"F{row}"
            differences.append({
                'type': 'cell_value',
                'sheet': '成绩表',
                'cell': coord,
                'description': f'单元格 {coord} 值不匹配'
            })
        
        print(f"创建了 {len(differences)} 个单元格差异")
        print(f"  C23:F24区域: 8个单元格（最大值和最小值）")
        print(f"  F3:F22区域: 20个单元格（总计）")
        
        # 使用文件对比器测试
        from app.services.file_comparator import FileComparator
        comparator = FileComparator()
        
        # 测试完整的区域合并功能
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
        
        # 验证是否正确识别了两个主要区域
        expected_regions = ['成绩表!F3:F22', '成绩表!C23:F24']
        actual_regions = [point['cell_address'] for point in value_scoring_points if ':' in point['name']]
        
        print(f"\n=== 验证结果 ===")
        print(f"期望的区域: {expected_regions}")
        print(f"实际的区域: {actual_regions}")
        
        # 检查是否识别到了F3:F22区域
        f3_f22_found = any('F3:F22' in region for region in actual_regions)
        print(f"F3:F22区域识别: {'✓' if f3_f22_found else '✗'}")
        
        # 检查是否识别到了C23:F24区域
        c23_f24_found = any('C23:F24' in region for region in actual_regions)
        print(f"C23:F24区域识别: {'✓' if c23_f24_found else '✗'}")
        
        print("\n=== 最终区域合并测试完成 ===")
        
    except Exception as e:
        print(f"测试过程中出错: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    final_region_test()