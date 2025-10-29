import pandas as pd
from io import BytesIO
import sys
import os

# 添加项目路径到Python路径
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

try:
    # 创建模板数据（只包含标题行）
    template_data = {
        'username': [''],  # 用户名
        'password': [''],  # 密码
        'nickname': [''],  # 昵称
        'role': ['student'],  # 角色（默认学生）
        'school': [''],  # 学校
        'grade': [''],  # 年级
        'class_name': [''],  # 班级
        'school_type': ['']  # 学校类型
    }

    df = pd.DataFrame(template_data)
    print("DataFrame created successfully")

    # 将DataFrame写入内存中的Excel文件
    output = BytesIO()
    df.to_excel(output, index=False, sheet_name='用户导入模板')
    output.seek(0)
    print("Excel file created successfully")

    # 读取生成的Excel文件内容
    content = output.getvalue()
    print(f"File size: {len(content)} bytes")

    # 保存到文件进行测试
    with open('test_template_fixed.xlsx', 'wb') as f:
        f.write(content)
    print("Test file saved successfully")
    
except Exception as e:
    print(f"Error occurred: {str(e)}")
    import traceback
    traceback.print_exc()