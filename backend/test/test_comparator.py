import os
import sys
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from app.services.file_comparator import FileComparator

# 创建测试文件对比服务的脚本
def test_comparator():
    # 这里可以添加测试代码来验证文件对比服务的功能
    print("FileComparator test script")
    
    # 创建FileComparator实例
    comparator = FileComparator()
    print("FileComparator instance created successfully")
    
    # 如果有测试文件，可以在这里添加对比测试
    # differences = comparator.compare_files('path/to/template.xlsx', 'path/to/task.xlsx')
    # print(f"Found {len(differences)} differences")

if __name__ == "__main__":
    test_comparator()