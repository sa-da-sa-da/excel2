import sys
import os

# 添加当前目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

def real_merged_test():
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
            
        print("文件存在，开始真实文件合并单元格测试...")
        
        # 使用文件对比服务识别差异
        from app.services.file_comparator import FileComparator
        from app.services.excel_processor import ExcelProcessor
        
        # 提取Excel数据
        processor = ExcelProcessor()
        template_data = processor.extract_excel_data(template_path)
        answer_data = processor.extract_excel_data(answer_path)
        
        print("Excel数据提取完成")
        
        # 显示合并单元格信息
        print("\n=== 模板文件合并单元格信息 ===")
        for sheet_name, sheet_data in template_data.items():
            merged_cells = [v["merged_range"] for v in sheet_data["cells"].values() if v["merged_range"]]
            if merged_cells:
                print(f"工作表 {sheet_name}:")
                for merged_range in set(merged_cells):  # 去重
                    cells = [k for k, v in sheet_data["cells"].items() if v["merged_range"] == merged_range]
                    print(f"  合并范围: {merged_range} (包含 {len(cells)} 个单元格)")
        
        print("\n=== 答案文件合并单元格信息 ===")
        for sheet_name, sheet_data in answer_data.items():
            merged_cells = [v["merged_range"] for v in sheet_data["cells"].values() if v["merged_range"]]
            if merged_cells:
                print(f"工作表 {sheet_name}:")
                for merged_range in set(merged_cells):  # 去重
                    cells = [k for k, v in sheet_data["cells"].items() if v["merged_range"] == merged_range]
                    print(f"  合并范围: {merged_range} (包含 {len(cells)} 个单元格)")
        
        # 使用文件对比器对比文件
        comparator = FileComparator()
        differences = comparator.compare_files(template_path, answer_path)
        
        print(f"\n文件对比完成，发现 {len(differences)} 个差异")
        
        # 筛选合并单元格相关差异
        merged_differences = [d for d in differences if d['type'] in ['missing_merged_range', 'extra_merged_range']]
        print(f"其中合并单元格相关差异: {len(merged_differences)} 个")
        
        # 显示合并单元格差异
        for diff in merged_differences:
            print(f"  {diff['type']}: {diff['description']}")
        
        # 生成评分点
        scoring_points = comparator.auto_generate_scoring_points(differences)
        merged_scoring_points = [p for p in scoring_points if p['difference_type'] == '合并单元格']
        print(f"\n生成的合并单元格评分点: {len(merged_scoring_points)} 个")
        
        for point in merged_scoring_points:
            print(f"  {point['name']}: {point['description']} (分值: {point['points']})")
        
        print("\n=== 真实文件合并单元格测试完成 ===")
        
    except Exception as e:
        print(f"测试过程中出错: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    real_merged_test()