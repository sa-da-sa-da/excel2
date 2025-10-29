import pandas as pd
from io import BytesIO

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

# 保存到文件进行测试
with open('test_template.xlsx', 'wb') as f:
    f.write(output.getvalue())
print("Test file saved successfully")