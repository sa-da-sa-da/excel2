import sys
import os

# 添加当前目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from app.services.excel_processor import ExcelProcessor

def test_conditional_fix():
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
            
        print("文件存在，开始测试修复后的条件格式提取...")
        
        # 使用Excel处理器提取数据
        processor = ExcelProcessor()
        
        print("\n=== 答案文件条件格式分析 ===")
        answer_data = processor.extract_excel_data(answer_path)
        
        # 检查特定范围的条件格式
        sheet_name = '成绩表'
        target_ranges = ['C3:C22', 'D3:D22', 'E3:E22']
        
        if sheet_name in answer_data and 'cells' in answer_data[sheet_name]:
            # 统计条件格式信息
            conditional_cells = {}
            for coord, cell_info in answer_data[sheet_name]['cells'].items():
                if 'conditional_formats' in cell_info and cell_info['conditional_formats']:
                    conditional_cells[coord] = cell_info['conditional_formats']
                    
            print(f"答案文件中找到 {len(conditional_cells)} 个包含条件格式的单元格")
            
            # 检查目标范围内的条件格式
            range_conditional_cells = {}
            for range_str in target_ranges:
                range_conditional_cells[range_str] = []
                
            from openpyxl.utils import range_boundaries, coordinate_to_tuple
            for coord, formats in conditional_cells.items():
                try:
                    cell_row, cell_col = coordinate_to_tuple(coord)
                    # 检查是否在目标范围内
                    for range_str in target_ranges:
                        min_col, min_row, max_col, max_row = range_boundaries(range_str)
                        # 确保所有值都不是None
                        if (min_row is not None and max_row is not None and 
                            min_col is not None and max_col is not None and
                            min_row <= cell_row <= max_row and min_col <= cell_col <= max_col):
                            range_conditional_cells[range_str].append((coord, formats))
                except Exception:
                    pass
                    
            # 输出每个范围的条件格式信息
            for range_str, cells in range_conditional_cells.items():
                print(f"\n范围 {range_str} 内的条件格式单元格:")
                if cells:
                    print(f"  找到 {len(cells)} 个单元格:")
                    for coord, formats in cells[:5]:  # 只显示前5个
                        print(f"    {coord}: {len(formats)} 个条件格式")
                        for i, cf in enumerate(formats):
                            print(f"      条件格式 {i+1}: 类型={cf.get('type', 'unknown')}, 公式={cf.get('formula', [])}")
                else:
                    print("  未找到条件格式单元格")
            
            # 检查几个具体单元格的条件格式
            print("\n=== 具体单元格条件格式详情 ===")
            sample_cells = ['C3', 'D5', 'E10', 'C22', 'D15', 'E22']
            for cell_coord in sample_cells:
                if cell_coord in answer_data[sheet_name]['cells']:
                    cell_info = answer_data[sheet_name]['cells'][cell_coord]
                    if 'conditional_formats' in cell_info and cell_info['conditional_formats']:
                        print(f"{cell_coord} 单元格条件格式:")
                        for i, cf in enumerate(cell_info['conditional_formats']):
                            print(f"  条件格式 {i+1}:")
                            print(f"    类型: {cf.get('type', 'unknown')}")
                            print(f"    公式: {cf.get('formula', [])}")
                            if 'dxf' in cf and cf['dxf']:
                                dxf = cf['dxf']
                                if 'font' in dxf and dxf['font']:
                                    print(f"    字体: {dxf['font']}")
                                if 'fill' in dxf and dxf['fill']:
                                    print(f"    填充: {dxf['fill']}")
                    else:
                        print(f"{cell_coord} 单元格无条件格式")
                else:
                    print(f"未找到 {cell_coord} 单元格")
        
        print("\n=== 测试完成 ===")
        
    except Exception as e:
        print(f"测试过程中出错: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_conditional_fix()