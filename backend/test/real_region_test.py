import sys
import os

# 添加当前目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

def real_region_test():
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
            
        print("文件存在，开始真实文件区域合并测试...")
        
        # 使用文件对比服务识别差异
        from app.services.file_comparator import FileComparator
        comparator = FileComparator()
        
        # 对比文件
        differences = comparator.compare_files(template_path, answer_path)
        print(f"对比完成，发现 {len(differences)} 个差异")
        
        # 筛选出条件格式差异
        conditional_differences = [d for d in differences if d['type'] == 'conditional_format']
        print(f"其中条件格式差异: {len(conditional_differences)} 个")
        
        # 显示原始的条件格式差异
        print("\n原始条件格式差异:")
        for i, diff in enumerate(conditional_differences[:10]):  # 显示前10个
            print(f"  {diff['cell']}: {diff['description']}")
            
        if len(conditional_differences) > 10:
            print(f"  ... 还有 {len(conditional_differences) - 10} 个条件格式差异")
        
        # 使用区域合并方法生成评分点
        print("\n=== 使用区域合并方法生成评分点 ===")
        merged_scoring_points = comparator.auto_generate_scoring_points_with_region_merge(differences)
        
        # 统计条件格式评分点
        merged_conditional_points = [p for p in merged_scoring_points if p['difference_type'] == '条件格式']
        print(f"合并后条件格式评分点: {len(merged_conditional_points)} 个")
        
        # 显示合并后的条件格式评分点
        print("\n合并后的条件格式评分点:")
        region_count = 0
        single_count = 0
        for i, point in enumerate(merged_conditional_points):
            if ':' in point['name']:  # 区域评分点
                region_count += 1
                print(f"  区域评分点 {region_count}: {point['name']}")
                print(f"    描述: {point['description']}")
                print(f"    分值: {point['points']}")
            else:  # 单个单元格评分点
                single_count += 1
                if single_count <= 5:  # 只显示前5个单个单元格评分点
                    print(f"  单元格评分点: {point['name']}")
        
        if single_count > 5:
            print(f"  ... 还有 {single_count - 5} 个单个单元格评分点")
        
        # 显示合并效果
        original_conditional_count = len(conditional_differences)
        merged_conditional_count = len(merged_conditional_points)
        reduction = original_conditional_count - merged_conditional_count
        
        print(f"\n=== 合并效果 ===")
        print(f"原始条件格式差异: {original_conditional_count} 个")
        print(f"合并后评分点: {merged_conditional_count} 个")
        print(f"减少数量: {reduction} 个 ({reduction/original_conditional_count*100:.1f}%)")
        print(f"区域评分点: {region_count} 个")
        print(f"单个单元格评分点: {single_count} 个")
        
        print("\n=== 真实文件区域合并测试完成 ===")
        
    except Exception as e:
        print(f"测试过程中出错: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    real_region_test()