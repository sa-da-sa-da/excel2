import os
import sys
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from app.services.excel_processor import ExcelProcessor
from app.services.file_comparator import FileComparator
import openpyxl
from openpyxl.styles import Font, PatternFill, Color
from openpyxl.formatting.rule import ColorScaleRule, CellIsRule, FormulaRule

def test_advanced_conditional_formatting():
    """测试高级条件格式识别功能"""
    try:
        # 创建测试目录
        test_dir = "test_files"
        os.makedirs(test_dir, exist_ok=True)
        
        # 初始化文件路径
        template_path = ""
        student_path = ""
        
        # 创建模板文件（包含多种条件格式）
        template_wb = openpyxl.Workbook()
        template_ws = template_wb.active
        if template_ws is not None:
            template_ws.title = "Sheet1"
            
            # 添加测试数据
            template_ws['A1'] = "数值"
            template_ws['B1'] = "文本"
            template_ws['A2'] = 10
            template_ws['B2'] = "优秀"
            template_ws['A3'] = 50
            template_ws['B3'] = "良好"
            template_ws['A4'] = 90
            template_ws['B4'] = "及格"
            
            # 添加多种条件格式
            # 1. 值大于30的单元格标红
            red_fill = PatternFill(start_color='FFFF0000', end_color='FFFF0000', fill_type='solid')
            rule1 = CellIsRule(operator='greaterThan', formula=['30'], fill=red_fill)
            template_ws.conditional_formatting.add('A2:A4', rule1)
            
            # 2. 文本包含"优秀"的单元格标绿
            green_fill = PatternFill(start_color='FF00FF00', end_color='FF00FF00', fill_type='solid')
            rule2 = FormulaRule(formula=['ISNUMBER(SEARCH("优秀", B2))'], fill=green_fill)
            template_ws.conditional_formatting.add('B2:B4', rule2)
            
            # 3. 颜色刻度条件格式
            rule3 = ColorScaleRule(start_type='min', start_color='FF00FF00',
                                  end_type='max', end_color='FFFF0000')
            template_ws.conditional_formatting.add('A2:A4', rule3)
            
            # 保存模板文件
            template_path = os.path.join(test_dir, "template_advanced_conditional.xlsx")
            template_wb.save(template_path)
            print(f"模板文件已创建: {template_path}")
        
        # 创建学生文件（只包含部分条件格式）
        student_wb = openpyxl.Workbook()
        student_ws = student_wb.active
        if student_ws is not None:
            student_ws.title = "Sheet1"
            
            # 添加相同的数据
            student_ws['A1'] = "数值"
            student_ws['B1'] = "文本"
            student_ws['A2'] = 10
            student_ws['B2'] = "优秀"
            student_ws['A3'] = 50
            student_ws['B3'] = "良好"
            student_ws['A4'] = 90
            student_ws['B4'] = "及格"
            
            # 只添加部分条件格式（缺少颜色刻度）
            red_fill = PatternFill(start_color='FFFF0000', end_color='FFFF0000', fill_type='solid')
            rule1 = CellIsRule(operator='greaterThan', formula=['30'], fill=red_fill)
            student_ws.conditional_formatting.add('A2:A4', rule1)
            
            # 文本条件格式不同
            blue_fill = PatternFill(start_color='FF0000FF', end_color='FF0000FF', fill_type='solid')  # 蓝色而不是绿色
            rule2 = FormulaRule(formula=['ISNUMBER(SEARCH("良好", B2))'], fill=blue_fill)  # 匹配"良好"而不是"优秀"
            student_ws.conditional_formatting.add('B2:B4', rule2)
            
            # 保存学生文件
            student_path = os.path.join(test_dir, "student_partial_conditional.xlsx")
            student_wb.save(student_path)
            print(f"学生文件已创建: {student_path}")
        
        # 测试Excel处理器
        if template_path and student_path:
            print("\n=== 测试Excel处理器 ===")
            processor = ExcelProcessor()
            
            # 提取模板数据
            print("提取模板数据...")
            template_data = processor.extract_excel_data(template_path)
            print("模板数据提取完成")
            
            # 检查条件格式信息
            print("\n模板文件条件格式信息:")
            if 'Sheet1' in template_data and 'cells' in template_data['Sheet1']:
                for coord, cell_info in template_data['Sheet1']['cells'].items():
                    if 'conditional_formats' in cell_info and cell_info['conditional_formats']:
                        print(f"  单元格 {coord} 的条件格式: {cell_info['conditional_formats']}")
            
            # 提取学生数据
            print("\n提取学生数据...")
            student_data = processor.extract_excel_data(student_path)
            print("学生数据提取完成")
            
            # 检查学生文件中的条件格式信息
            print("\n学生文件条件格式信息:")
            if 'Sheet1' in student_data and 'cells' in student_data['Sheet1']:
                for coord, cell_info in student_data['Sheet1']['cells'].items():
                    if 'conditional_formats' in cell_info and cell_info['conditional_formats']:
                        print(f"  单元格 {coord} 的条件格式: {cell_info['conditional_formats']}")
                    elif 'conditional_formats' in cell_info:
                        print(f"  单元格 {coord} 无条件格式")
            
            # 测试文件对比器
            print("\n=== 测试文件对比器 ===")
            comparator = FileComparator()
            differences = comparator.compare_files(template_path, student_path)
            
            print(f"\n发现 {len(differences)} 个差异:")
            conditional_format_diffs = []
            for diff in differences:
                print(f"  - {diff['type']}: {diff['description']}")
                if diff['type'] == 'conditional_format':
                    conditional_format_diffs.append(diff)
            
            print(f"\n条件格式相关差异: {len(conditional_format_diffs)} 个")
            
            # 测试自动生成评分点
            print("\n=== 测试自动生成评分点 ===")
            scoring_points = comparator.auto_generate_scoring_points(differences)
            conditional_scoring_points = [p for p in scoring_points if p['difference_type'] == '条件格式']
            print(f"生成了 {len(scoring_points)} 个评分点，其中条件格式评分点 {len(conditional_scoring_points)} 个:")
            for point in conditional_scoring_points:
                print(f"  - {point['name']}: {point['description']} (类型: {point['difference_type']})")
            
            # 清理测试文件
            os.remove(template_path)
            os.remove(student_path)
            os.rmdir(test_dir)
            print("\n测试文件已清理")
        else:
            print("文件创建失败")
        
    except Exception as e:
        print(f"测试过程中出错: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_advanced_conditional_formatting()