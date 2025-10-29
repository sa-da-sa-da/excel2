import os
import sys
from app.services.excel_processor import ExcelProcessor

def test_excel_processor():
    # 创建一个简单的测试Excel文件
    try:
        # 创建测试目录
        test_dir = "test_files"
        os.makedirs(test_dir, exist_ok=True)
        
        # 初始化文件路径
        template_path = ""
        student_path = ""
        
        # 创建简单的测试Excel文件
        import openpyxl
        from openpyxl.styles import Font, Alignment, Border, Side
        
        # 创建模板文件
        template_wb = openpyxl.Workbook()
        template_ws = template_wb.active
        if template_ws is not None:
            template_ws.title = "Sheet1"
            
            # 添加一些测试数据
            template_ws['A1'] = "姓名"
            template_ws['B1'] = "年龄"
            template_ws['C1'] = "成绩"
            
            template_ws['A2'] = "张三"
            template_ws['B2'] = 25
            template_ws['C2'] = 85
            
            template_ws['A3'] = "李四"
            template_ws['B3'] = 30
            template_ws['C3'] = 92
            
            # 添加一些格式
            header_font = Font(bold=True)
            for cell in ['A1', 'B1', 'C1']:
                template_ws[cell].font = header_font
                
            # 保存模板文件
            template_path = os.path.join(test_dir, "template.xlsx")
            template_wb.save(template_path)
            print(f"模板文件已创建: {template_path}")
        
        # 创建学生文件（与模板相同）
        student_wb = openpyxl.Workbook()
        student_ws = student_wb.active
        if student_ws is not None:
            student_ws.title = "Sheet1"
            
            # 添加相同的数据
            student_ws['A1'] = "姓名"
            student_ws['B1'] = "年龄"
            student_ws['C1'] = "成绩"
            
            student_ws['A2'] = "张三"
            student_ws['B2'] = 25
            student_ws['C2'] = 85
            
            student_ws['A3'] = "李四"
            student_ws['B3'] = 30
            student_ws['C3'] = 92
            
            # 添加相同的格式
            header_font = Font(bold=True)
            for cell in ['A1', 'B1', 'C1']:
                student_ws[cell].font = header_font
                
            # 保存学生文件
            student_path = os.path.join(test_dir, "student.xlsx")
            student_wb.save(student_path)
            print(f"学生文件已创建: {student_path}")
        
        # 使用Excel处理器处理文件
        if template_path and student_path:
            processor = ExcelProcessor()
            print("开始处理Excel文件...")
            
            result = processor.process_single_file(template_path, student_path)
            print("处理完成!")
            print(f"评分结果: {result}")
            
            # 验证结果
            if result and "scores" in result:
                total_score = result["scores"].get("total", 0)
                print(f"总分: {total_score}")
                
                # 验证各模块得分
                for module, score_info in result["scores"].items():
                    if module != "total":
                        print(f"{module}: 匹配度 {score_info.get('match_ratio', 0)}, 得分 {score_info.get('score', 0)}")
            
            # 清理测试文件
            os.remove(template_path)
            os.remove(student_path)
            os.rmdir(test_dir)
            print("测试文件已清理")
        else:
            print("文件创建失败")
        
    except Exception as e:
        print(f"测试过程中出错: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_excel_processor()