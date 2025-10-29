import sys
import os

# 添加当前目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

def formula_equivalence_test():
    try:
        print("开始测试公式等效性识别功能...")
        
        # 使用文件对比服务
        from app.services.file_comparator import FileComparator
        comparator = FileComparator()
        
        # 创建模拟的模板和学生数据，用于测试公式等效性
        template_data = {
            "Sheet1": {
                "cells": {
                    "A1": {
                        "value": 100,
                        "formula": "=MAX(B1:D1)",  # 最高分公式
                        "format": {"font": {}, "alignment": {}, "border": {}, "number_format": ""}
                    },
                    "A2": {
                        "value": 60,
                        "formula": "=MIN(B2:D2)",  # 最低分公式
                        "format": {"font": {}, "alignment": {}, "border": {}, "number_format": ""}
                    },
                    "A3": {
                        "value": 79,
                        "formula": "=B3*0.5+C3*0.2+D3*0.3",  # 总分公式
                        "format": {"font": {}, "alignment": {}, "border": {}, "number_format": ""}
                    }
                }
            }
        }
        
        student_data = {
            "Sheet1": {
                "cells": {
                    "A1": {
                        "value": 100,
                        "formula": "=MAX(B1,C1,D1)",  # 等效的最高分公式（参数格式不同）
                        "format": {"font": {}, "alignment": {}, "border": {}, "number_format": ""}
                    },
                    "A2": {
                        "value": 60,
                        "formula": "=MIN(B2,C2,D2)",  # 等效的最低分公式（参数格式不同）
                        "format": {"font": {}, "alignment": {}, "border": {}, "number_format": ""}
                    },
                    "A3": {
                        "value": 79,
                        "formula": "=B3*50%+C3*20%+D3*30%",  # 等效的总分公式（百分比表示不同）
                        "format": {"font": {}, "alignment": {}, "border": {}, "number_format": ""}
                    }
                }
            }
        }
        
        # 使用Excel处理器的公式对比功能
        from app.services.excel_processor import ExcelProcessor
        processor = ExcelProcessor()
        
        # 对比公式
        result = processor.compare_formulas(template_data, student_data, "Sheet1")
        
        print(f"公式对比结果:")
        print(f"  匹配度: {result['match_ratio']}")
        print(f"  错误数量: {len(result['errors'])}")
        
        # 显示详细错误信息
        print(f"\n详细错误信息:")
        for error in result['errors']:
            print(f"  {error}")
        
        # 验证等效公式识别功能
        print(f"\n=== 等效公式识别验证 ===")
        if result['match_ratio'] > 0.5:  # 如果匹配度大于50%，说明等效公式被正确识别
            print("✓ 等效公式识别功能正常工作")
            print(f"  匹配度: {result['match_ratio']*100:.1f}% (等效公式按70%计分)")
        else:
            print("✗ 等效公式识别功能可能存在问题")
        
        print("\n=== 公式等效性测试完成 ===")
        
    except Exception as e:
        print(f"测试过程中出错: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    formula_equivalence_test()