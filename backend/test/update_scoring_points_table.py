import os
import sys
from app import create_app, db
from sqlalchemy import text

def update_scoring_points_table():
    app = create_app()
    with app.app_context():
        # 添加scoring_points表的template_id字段
        try:
            db.session.execute(text("ALTER TABLE scoring_points ADD COLUMN template_id INTEGER"))
            print("添加template_id字段到scoring_points表成功")
        except Exception as e:
            print(f"添加template_id字段失败（可能已存在）: {e}")
        
        # 添加外键约束（如果数据库支持）
        try:
            db.session.execute(text("CREATE INDEX IF NOT EXISTS idx_scoring_points_template_id ON scoring_points(template_id)"))
            print("创建template_id索引成功")
        except Exception as e:
            print(f"创建索引失败: {e}")
        
        # 提交更改
        db.session.commit()
        print("数据库表结构更新完成")

if __name__ == "__main__":
    update_scoring_points_table()