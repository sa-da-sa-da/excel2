import os
import sys
from app import create_app, db
from sqlalchemy import text

def update_template_table():
    app = create_app()
    with app.app_context():
        # 添加templates表的file_type字段
        try:
            db.session.execute(text("ALTER TABLE templates ADD COLUMN file_type VARCHAR(20) DEFAULT 'template'"))
            print("添加file_type字段到templates表成功")
        except Exception as e:
            print(f"添加file_type字段失败（可能已存在）: {e}")
        
        # 提交更改
        db.session.commit()
        print("数据库表结构更新完成")

if __name__ == "__main__":
    update_template_table()