import sys
import os

# 添加当前目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

def final_border_test():
    try:
        # 初始化文件路径
        current_dir = os.path.dirname(__file__)
        template_path = os.path.join(current_dir, "2025 05 excel练习模板文件.xlsx")
        answer_path = os.path.join(current_dir, "2025 05 excel练习答案文件.xlsx")
        
        # 检查文件是否存在
        if not os.path.exists(template_path):
            print(f"模板文件不存在: {template_path}")
            return
            
        if not os.path.exists(answer_path):
            print(f"答案文件不存在: {answer_path}")
            return
            
        print("文件存在，开始最终边框测试...")
        
        # 使用文件对比服务识别差异
        from app.services.file_comparator import FileComparator
        comparator = FileComparator()
        
        # 对比文件
        differences = comparator.compare_files(template_path, answer_path)
        print(f"对比完成，发现 {len(differences)} 个差异")
        
        # 筛选边框相关差异
        border_differences = [d for d in differences if d['type'] in ['cell_border', 'region_border_missing', 'region_border_mismatch', 'region_border_extra']]
        print(f"其中边框相关差异: {len(border_differences)} 个")
        
        # 显示边框差异详情
        print("\n边框差异详情:")
        for diff in border_differences:
            print(f"  {diff['type']}: {diff['description']}")
        
        # 生成评分点
        scoring_points = comparator.auto_generate_scoring_points(differences)
        border_scoring_points = [p for p in scoring_points if p['difference_type'] in ['边框格式', '区域边框']]
        print(f"\n生成的边框相关评分点: {len(border_scoring_points)} 个")
        
        # 显示评分点详情
        print("\n边框评分点详情:")
        for point in border_scoring_points:
            print(f"  {point['name']}: {point['description']} (分值: {point['points']})")
        
        # 使用区域合并方法生成评分点
        merged_scoring_points = comparator.auto_generate_scoring_points_with_region_merge(differences)
        merged_border_points = [p for p in merged_scoring_points if p['difference_type'] in ['边框格式', '区域边框']]
        print(f"\n使用区域合并方法生成的边框评分点: {len(merged_border_points)} 个")
        
        # 显示合并后的评分点详情
        print("\n合并后的边框评分点详情:")
        region_count = 0
        cell_count = 0
        for point in merged_border_points:
            if ':' in point['name'] or point['difference_type'] == '区域边框':
                region_count += 1
                print(f"  区域评分点: {point['name']}")
                print(f"    描述: {point['description']}")
                print(f"    分值: {point['points']}")
            else:
                cell_count += 1
                print(f"  单元格评分点: {point['name']} (分值: {point['points']})")
        
        print(f"\n=== 统计结果 ===")
        print(f"原始边框差异: {len(border_differences)} 个")
        print(f"原始边框评分点: {len(border_scoring_points)} 个")
        print(f"合并后边框评分点: {len(merged_border_points)} 个")
        print(f"区域评分点: {region_count} 个")
        print(f"单元格评分点: {cell_count} 个")
        print(f"减少数量: {len(border_scoring_points) - len(merged_border_points)} 个 ({(len(border_scoring_points) - len(merged_border_points))/len(border_scoring_points)*100:.1f}%)")
        
        print("\n=== 最终边框测试完成 ===")
        
    except Exception as e:
        print(f"测试过程中出错: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    final_border_test()