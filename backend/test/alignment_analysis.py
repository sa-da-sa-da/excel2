import sys
import os

# 添加当前目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

def alignment_analysis():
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
            
        print("文件存在，开始对齐方式分析...")
        
        # 使用文件对比服务识别差异
        from app.services.file_comparator import FileComparator
        comparator = FileComparator()
        
        # 对比文件
        differences = comparator.compare_files(template_path, answer_path)
        print(f"对比完成，发现 {len(differences)} 个差异")
        
        # 筛选对齐方式相关差异
        alignment_differences = [d for d in differences if d['type'] == 'cell_alignment']
        print(f"其中对齐方式相关差异: {len(alignment_differences)} 个")
        
        # 显示对齐方式差异详情
        print("\n对齐方式差异详情:")
        for i, diff in enumerate(alignment_differences[:15]):  # 显示前15个
            print(f"  {diff['cell']}: {diff['description']}")
            
        if len(alignment_differences) > 15:
            print(f"  ... 还有 {len(alignment_differences) - 15} 个对齐方式差异")
        
        # 检查是否相邻
        print("\n检查相邻性:")
        if len(alignment_differences) > 1:
            first_cell = alignment_differences[0]['cell']
            second_cell = alignment_differences[1]['cell']
            adjacent = comparator._are_cells_adjacent(first_cell, second_cell)
            print(f"  {first_cell} 和 {second_cell} 是否相邻: {adjacent}")
        
        # 按坐标排序并尝试合并
        print("\n尝试区域合并:")
        sorted_differences = sorted(alignment_differences, key=lambda x: comparator._parse_cell_coordinate(x['cell']))
        regions = comparator._merge_adjacent_cells_to_regions(sorted_differences)
        
        print(f"合并后得到 {len(regions)} 个区域:")
        for i, region in enumerate(regions[:5]):  # 显示前5个区域
            if isinstance(region, list):
                print(f"  区域 {i+1}: {region[0]['cell']} - {region[-1]['cell']} ({len(region)} 个单元格)")
            else:
                print(f"  单元格 {i+1}: {region['cell']}")
        
        if len(regions) > 5:
            print(f"  ... 还有 {len(regions) - 5} 个区域")
        
        # 生成评分点
        scoring_points = comparator.auto_generate_scoring_points_with_region_merge(differences)
        alignment_scoring_points = [p for p in scoring_points if p['difference_type'] == '对齐方式']
        print(f"\n生成的对齐方式评分点: {len(alignment_scoring_points)} 个")
        
        # 显示评分点详情
        print("\n对齐方式评分点详情:")
        region_count = 0
        cell_count = 0
        for point in alignment_scoring_points:
            if ':' in point['name']:
                region_count += 1
                print(f"  区域评分点: {point['name']} (分值: {point['points']})")
            else:
                cell_count += 1
                print(f"  单元格评分点: {point['name']} (分值: {point['points']})")
        
        print(f"\n=== 统计结果 ===")
        print(f"原始对齐方式差异: {len(alignment_differences)} 个")
        print(f"合并后评分点: {len(alignment_scoring_points)} 个")
        print(f"区域评分点: {region_count} 个")
        print(f"单元格评分点: {cell_count} 个")
        print(f"减少数量: {len(alignment_differences) - len(alignment_scoring_points)} 个 ({(len(alignment_differences) - len(alignment_scoring_points))/len(alignment_differences)*100:.1f}%)")
        
        print("\n=== 对齐方式分析完成 ===")
        
    except Exception as e:
        print(f"分析过程中出错: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    alignment_analysis()