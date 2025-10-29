import sys
import os

# 添加当前目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

def formula_value_check_test():
    try:
        print("开始测试公式和值的双重检查功能...")
        
        # 创建模拟的模板和学生数据
        template_data = {
            "Sheet1": {
                "cells": {
                    "A1": {
                        "value": 100,
                        "formula": "=B1+C1",  # 模板要求使用公式
                        "format": {"font": {}, "alignment": {}, "border": {}, "number_format": ""},
                        "merged_range": None
                    },
                    "A2": {
                        "value": 50,
                        "formula": None,  # 模板要求手动输入值
                        "format": {"font": {}, "alignment": {}, "border": {}, "number_format": ""},
                        "merged_range": None
                    },
                    "A3": {
                        "value": 75,
                        "formula": "=B3*0.5+C3*0.5",  # 模板要求使用公式
                        "format": {"font": {}, "alignment": {}, "border": {}, "number_format": ""},
                        "merged_range": None
                    }
                }
            }
        }
        
        # 测试场景1：学生正确使用公式并得到正确结果
        student_data_correct = {
            "Sheet1": {
                "cells": {
                    "A1": {
                        "value": 100,
                        "formula": "=B1+C1",  # 正确的公式
                        "format": {"font": {}, "alignment": {}, "border": {}, "number_format": ""},
                        "merged_range": None
                    },
                    "A2": {
                        "value": 50,
                        "formula": None,  # 正确，没有使用公式
                        "format": {"font": {}, "alignment": {}, "border": {}, "number_format": ""},
                        "merged_range": None
                    },
                    "A3": {
                        "value": 75,
                        "formula": "=B3*0.5+C3*0.5",  # 正确的公式
                        "format": {"font": {}, "alignment": {}, "border": {}, "number_format": ""},
                        "merged_range": None
                    }
                }
            }
        }
        
        # 测试场景2：学生手动输入正确值但没有使用公式
        student_data_no_formula = {
            "Sheet1": {
                "cells": {
                    "A1": {
                        "value": 100,
                        "formula": None,  # 错误：没有使用公式
                        "format": {"font": {}, "alignment": {}, "border": {}, "number_format": ""},
                        "merged_range": None
                    },
                    "A2": {
                        "value": 50,
                        "formula": None,  # 正确：没有使用公式
                        "format": {"font": {}, "alignment": {}, "border": {}, "number_format": ""},
                        "merged_range": None
                    },
                    "A3": {
                        "value": 75,
                        "formula": None,  # 错误：没有使用公式
                        "format": {"font": {}, "alignment": {}, "border": {}, "number_format": ""},
                        "merged_range": None
                    }
                }
            }
        }
        
        # 测试场景3：学生使用公式但结果错误
        student_data_wrong_result = {
            "Sheet1": {
                "cells": {
                    "A1": {
                        "value": 99,  # 错误的结果
                        "formula": "=B1+C1",  # 公式正确
                        "format": {"font": {}, "alignment": {}, "border": {}, "number_format": ""},
                        "merged_range": None
                    },
                    "A2": {
                        "value": 50,
                        "formula": None,
                        "format": {"font": {}, "alignment": {}, "border": {}, "number_format": ""},
                        "merged_range": None
                    },
                    "A3": {
                        "value": 75,
                        "formula": "=B3*0.5+C3*0.5",
                        "format": {"font": {}, "alignment": {}, "border": {}, "number_format": ""},
                        "merged_range": None
                    }
                }
            }
        }
        
        # 使用Excel处理器进行测试
        from app.services.excel_processor import ExcelProcessor
        processor = ExcelProcessor()
        
        print("=== 测试场景1：学生正确使用公式并得到正确结果 ===")
        result1 = processor.compare_data_entry(template_data, student_data_correct, "Sheet1")
        print(f"匹配度: {result1['match_ratio']}")
        print("错误信息:")
        for error in result1['errors']:
            print(f"  {error}")
        
        print("\n=== 测试场景2：学生手动输入正确值但没有使用公式 ===")
        result2 = processor.compare_data_entry(template_data, student_data_no_formula, "Sheet1")
        print(f"匹配度: {result2['match_ratio']}")
        print("错误信息:")
        for error in result2['errors']:
            print(f"  {error}")
        
        print("\n=== 测试场景3：学生使用公式但结果错误 ===")
        result3 = processor.compare_data_entry(template_data, student_data_wrong_result, "Sheet1")
        print(f"匹配度: {result3['match_ratio']}")
        print("错误信息:")
        for error in result3['errors']:
            print(f"  {error}")
        
        # 测试公式对比功能
        print("\n=== 测试公式对比功能 ===")
        formula_result1 = processor.compare_formulas(template_data, student_data_correct, "Sheet1")
        print(f"正确使用公式 - 匹配度: {formula_result1['match_ratio']}")
        for error in formula_result1['errors']:
            print(f"  {error}")
        
        formula_result2 = processor.compare_formulas(template_data, student_data_no_formula, "Sheet1")
        print(f"未使用公式 - 匹配度: {formula_result2['match_ratio']}")
        for error in formula_result2['errors']:
            print(f"  {error}")
        
        print("\n=== 公式和值双重检查测试完成 ===")
        
    except Exception as e:
        print(f"测试过程中出错: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    formula_value_check_test()