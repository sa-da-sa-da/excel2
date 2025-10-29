import os
import sys
from app import create_app, db
from sqlalchemy import text

def update_template_table():
    app = create_app()
    with app.app_context():
        # 添加templates表的task_file_id字段
        try:
            db.session.execute(text("ALTER TABLE templates ADD COLUMN task_file_id INTEGER"))
            print("添加task_file_id字段到templates表成功")
        except Exception as e:
            print(f"添加task_file_id字段失败（可能已存在）: {e}")
        
        # 添加外键约束（如果数据库支持）
        try:
            db.session.execute(text("CREATE INDEX IF NOT EXISTS idx_templates_task_file_id ON templates(task_file_id)"))
            print("创建task_file_id索引成功")
        except Exception as e:
            print(f"创建索引失败: {e}")
        
        # 提交更改
        db.session.commit()
        print("数据库表结构更新完成")

if __name__ == "__main__":
    update_template_table()