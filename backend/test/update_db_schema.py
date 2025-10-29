import os
import sys
from app import create_app, db
from sqlalchemy import text

def update_database_schema():
    app = create_app()
    with app.app_context():
        # 添加scoring_points表的category字段
        try:
            db.session.execute(text("ALTER TABLE scoring_points ADD COLUMN category VARCHAR(50)"))
            print("添加category字段到scoring_points表成功")
        except Exception as e:
            print(f"添加category字段失败（可能已存在）: {e}")
        
        # 添加scoring_points表的criteria字段
        try:
            db.session.execute(text("ALTER TABLE scoring_points ADD COLUMN criteria TEXT"))
            print("添加criteria字段到scoring_points表成功")
        except Exception as e:
            print(f"添加criteria字段失败（可能已存在）: {e}")
        
        # 添加scoring_points表的order_index字段
        try:
            db.session.execute(text("ALTER TABLE scoring_points ADD COLUMN order_index INTEGER DEFAULT 0"))
            print("添加order_index字段到scoring_points表成功")
        except Exception as e:
            print(f"添加order_index字段失败（可能已存在）: {e}")
        
        # 添加scoring_points表的updated_at字段
        try:
            db.session.execute(text("ALTER TABLE scoring_points ADD COLUMN updated_at DATETIME DEFAULT CURRENT_TIMESTAMP"))
            print("添加updated_at字段到scoring_points表成功")
        except Exception as e:
            print(f"添加updated_at字段失败（可能已存在）: {e}")
        
        # 添加difference_points表的相关字段
        try:
            db.session.execute(text("ALTER TABLE difference_points ADD COLUMN type VARCHAR(50)"))
            print("添加type字段到difference_points表成功")
        except Exception as e:
            print(f"添加type字段失败（可能已存在）: {e}")
        
        try:
            db.session.execute(text("ALTER TABLE difference_points ADD COLUMN sheet_name VARCHAR(100)"))
            print("添加sheet_name字段到difference_points表成功")
        except Exception as e:
            print(f"添加sheet_name字段失败（可能已存在）: {e}")
        
        try:
            db.session.execute(text("ALTER TABLE difference_points ADD COLUMN cell_address VARCHAR(20)"))
            print("添加cell_address字段到difference_points表成功")
        except Exception as e:
            print(f"添加cell_address字段失败（可能已存在）: {e}")
        
        try:
            db.session.execute(text("ALTER TABLE difference_points ADD COLUMN template_value TEXT"))
            print("添加template_value字段到difference_points表成功")
        except Exception as e:
            print(f"添加template_value字段失败（可能已存在）: {e}")
        
        try:
            db.session.execute(text("ALTER TABLE difference_points ADD COLUMN task_value TEXT"))
            print("添加task_value字段到difference_points表成功")
        except Exception as e:
            print(f"添加task_value字段失败（可能已存在）: {e}")
        
        try:
            db.session.execute(text("ALTER TABLE difference_points ADD COLUMN is_selected BOOLEAN DEFAULT 0"))
            print("添加is_selected字段到difference_points表成功")
        except Exception as e:
            print(f"添加is_selected字段失败（可能已存在）: {e}")
        
        try:
            db.session.execute(text("ALTER TABLE difference_points ADD COLUMN created_at DATETIME DEFAULT CURRENT_TIMESTAMP"))
            print("添加created_at字段到difference_points表成功")
        except Exception as e:
            print(f"添加created_at字段失败（可能已存在）: {e}")
        
        # 提交更改
        db.session.commit()
        print("数据库表结构更新完成")

if __name__ == "__main__":
    update_database_schema()