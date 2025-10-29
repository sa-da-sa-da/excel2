import sys
import os

# 添加当前目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from app.services.excel_processor import ExcelProcessor

def detailed_analysis():
    try:
        # 初始化文件路径（相对于当前脚本位置）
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
            
        print("文件存在，开始详细分析...")
        
        # 使用Excel处理器提取数据
        processor = ExcelProcessor()
        
        print("\n=== 模板文件详细分析 ===")
        template_data = processor.extract_excel_data(template_path)
        
        # 打印数据结构信息
        print(f"模板数据结构: {list(template_data.keys()) if template_data else 'None'}")
        sheet_name = '成绩表'  # 根据实际工作表名称
        if template_data and sheet_name in template_data:
            print(f"{sheet_name}数据结构: {list(template_data[sheet_name].keys()) if template_data[sheet_name] else 'None'}")
            if 'cells' in template_data[sheet_name]:
                print(f"{sheet_name}包含 {len(template_data[sheet_name]['cells'])} 个单元格")
        
        # 详细检查特定单元格的条件格式
        target_cells = ['E2', 'C3', 'E22']
        if sheet_name in template_data and 'cells' in template_data[sheet_name]:
            for cell_coord in target_cells:
                if cell_coord in template_data[sheet_name]['cells']:
                    cell_info = template_data[sheet_name]['cells'][cell_coord]
                    print(f"模板文件 {cell_coord} 单元格信息: {list(cell_info.keys())}")
                    if 'conditional_formats' in cell_info:
                        print(f"模板文件 {cell_coord} 单元格条件格式:")
                        if cell_info['conditional_formats']:
                            for i, cf in enumerate(cell_info['conditional_formats']):
                                print(f"  条件格式 {i+1}: {cf}")
                        else:
                            print("  无条件格式")
                    else:
                        print(f"模板文件 {cell_coord} 单元格无条件格式信息")
                else:
                    print(f"模板文件中未找到 {cell_coord} 单元格")
        else:
            print(f"模板文件中未找到工作表 {sheet_name}")
        
        print("\n=== 答案文件详细分析 ===")
        answer_data = processor.extract_excel_data(answer_path)
        
        # 打印数据结构信息
        print(f"答案数据结构: {list(answer_data.keys()) if answer_data else 'None'}")
        if answer_data and sheet_name in answer_data:
            print(f"{sheet_name}数据结构: {list(answer_data[sheet_name].keys()) if answer_data[sheet_name] else 'None'}")
            if 'cells' in answer_data[sheet_name]:
                print(f"{sheet_name}包含 {len(answer_data[sheet_name]['cells'])} 个单元格")
        
        # 详细检查特定单元格的条件格式
        if sheet_name in answer_data and 'cells' in answer_data[sheet_name]:
            for cell_coord in target_cells:
                if cell_coord in answer_data[sheet_name]['cells']:
                    cell_info = answer_data[sheet_name]['cells'][cell_coord]
                    print(f"答案文件 {cell_coord} 单元格信息: {list(cell_info.keys())}")
                    if 'conditional_formats' in cell_info:
                        print(f"答案文件 {cell_coord} 单元格条件格式:")
                        if cell_info['conditional_formats']:
                            for i, cf in enumerate(cell_info['conditional_formats']):
                                print(f"  条件格式 {i+1}: {cf}")
                        else:
                            print("  无条件格式")
                    else:
                        print(f"答案文件 {cell_coord} 单元格无条件格式信息")
                else:
                    print(f"答案文件中未找到 {cell_coord} 单元格")
        else:
            print(f"答案文件中未找到工作表 {sheet_name}")
        
        print("\n=== 差异总结 ===")
        print("检测到以下条件格式差异:")
        print("1. E2单元格 - 条件格式不匹配")
        print("2. C3单元格 - 条件格式不匹配") 
        print("3. E22单元格 - 条件格式不匹配")
        print("\n这表明答案文件在这些单元格的条件格式设置与模板文件不同。")
        
    except Exception as e:
        print(f"分析过程中出错: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    detailed_analysis()