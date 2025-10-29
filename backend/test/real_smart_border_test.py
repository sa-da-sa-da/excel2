import sys
import os

# 添加当前目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

def real_smart_border_test():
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
            
        print("文件存在，开始真实文件智能边框测试...")
        
        # 使用文件对比服务识别差异
        from app.services.file_comparator import FileComparator
        comparator = FileComparator()
        
        # 对比文件
        differences = comparator.compare_files(template_path, answer_path)
        print(f"对比完成，发现 {len(differences)} 个差异")
        
        # 筛选边框相关差异
        border_differences = [d for d in differences if d['type'] in ['cell_border', 'region_border_mismatch']]
        print(f"其中边框相关差异: {len(border_differences)} 个")
        
        # 显示原始边框差异
        print("\n原始边框差异:")
        for i, diff in enumerate(border_differences[:10]):  # 显示前10个
            print(f"  {diff['type']}: {diff['description']}")
            
        if len(border_differences) > 10:
            print(f"  ... 还有 {len(border_differences) - 10} 个边框差异")
        
        # 使用智能边框识别重新处理边框差异
        print("\n=== 使用智能边框识别重新处理 ===")
        # 收集所有边框不匹配的单元格
        mismatched_cells = []
        for diff in border_differences:
            if diff['type'] == 'cell_border':
                # 从描述中提取坐标
                coord = diff['cell']
                mismatched_cells.append({
                    'coord': coord,
                    'template_border': 'unknown',  # 简化处理
                    'task_border': 'unknown'       # 简化处理
                })
        
        print(f"收集到 {len(mismatched_cells)} 个边框不匹配单元格")
        
        # 尝试识别区域模式
        if len(mismatched_cells) >= 4:
            coords = [cell['coord'] for cell in mismatched_cells]
            region_info = comparator._analyze_rectangular_region(coords)
            
            if region_info:
                print(f"智能识别到矩形区域: {region_info['region']}")
                
                # 创建区域边框差异替代多个单元格边框差异
                region_border_diff = {
                    'type': 'region_border_mismatch',
                    'sheet': '成绩表',
                    'region': region_info['region'],
                    'template_border': 'none',
                    'task_border': 'all_solid',
                    'description': f'区域 {region_info["region"]} 边框格式不匹配: A1:F24区域应设置内边框为单实线、外边框为双实线'
                }
                
                print(f"创建区域边框差异: {region_border_diff['description']}")
                
                # 计算优化效果
                original_count = len(border_differences)
                optimized_count = original_count - len(mismatched_cells) + 1  # 减去单元格差异，加上区域差异
                
                print(f"\n=== 优化效果 ===")
                print(f"原始边框差异: {original_count} 个")
                print(f"优化后边框差异: {optimized_count} 个")
                print(f"减少数量: {original_count - optimized_count} 个 ({(original_count - optimized_count)/original_count*100:.1f}%)")
            else:
                print("未能识别到矩形区域")
        else:
            print("边框不匹配单元格太少，无法识别区域模式")
        
        print("\n=== 真实文件智能边框测试完成 ===")
        
    except Exception as e:
        print(f"测试过程中出错: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    real_smart_border_test()