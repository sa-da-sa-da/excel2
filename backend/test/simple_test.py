from app import create_app
from app.api.admin import admin_download_user_template
import io
import sys

# 创建应用上下文
app = create_app()

# 测试用户模板下载功能
with app.app_context():
    try:
        print("开始测试用户模板下载功能...")
        # 直接调用函数
        result = admin_download_user_template()
        print(f"函数返回结果: {result}")
        print(f"返回类型: {type(result)}")
    except Exception as e:
        print(f"测试过程中出现错误: {str(e)}")
        import traceback
        traceback.print_exc()