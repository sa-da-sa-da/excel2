import os
import sys
from app import create_app, db
from sqlalchemy import text

def update_assignment_table():
    app = create_app()
    with app.app_context():
        # 添加assignments表的target_type字段
        try:
            db.session.execute(text("ALTER TABLE assignments ADD COLUMN target_type VARCHAR(20) DEFAULT 'all'"))
            print("添加target_type字段到assignments表成功")
        except Exception as e:
            print(f"添加target_type字段失败（可能已存在）: {e}")
        
        # 添加assignments表的target_id字段
        try:
            db.session.execute(text("ALTER TABLE assignments ADD COLUMN target_id INTEGER"))
            print("添加target_id字段到assignments表成功")
        except Exception as e:
            print(f"添加target_id字段失败（可能已存在）: {e}")
        
        # 提交更改
        db.session.commit()
        print("数据库表结构更新完成")

if __name__ == "__main__":
    update_assignment_table()