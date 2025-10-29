import os
import sys
from app import create_app, db
from sqlalchemy import text

def fix_updated_at_column():
    app = create_app()
    with app.app_context():
        # 添加scoring_points表的updated_at字段（不带默认值）
        try:
            db.session.execute(text("ALTER TABLE scoring_points ADD COLUMN updated_at DATETIME"))
            print("添加updated_at字段到scoring_points表成功")
        except Exception as e:
            print(f"添加updated_at字段失败（可能已存在）: {e}")
        
        # 提交更改
        db.session.commit()
        print("数据库表结构更新完成")

if __name__ == "__main__":
    fix_updated_at_column()