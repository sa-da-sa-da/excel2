import os
import sys
from app import create_app, db
from app.models.user import User
from sqlalchemy import text

def migrate_users_table():
    app = create_app()
    with app.app_context():
        # 检查表是否存在
        if not db.inspect(db.engine).has_table('users'):
            print("表 users 不存在，创建新表...")
            db.create_all()
            print("表创建完成")
        else:
            print("表 users 已存在，检查列...")
            # 获取当前表结构
            inspector = db.inspect(db.engine)
            columns = [col['name'] for col in inspector.get_columns('users')]
            print(f"当前列: {columns}")
            
            # 检查是否需要添加新列
            try:
                if 'school' not in columns:
                    print("添加 school 列...")
                    with db.engine.connect() as conn:
                        conn.execute(text('ALTER TABLE users ADD COLUMN school VARCHAR(100)'))
                        conn.commit()
                    
                if 'grade' not in columns:
                    print("添加 grade 列...")
                    with db.engine.connect() as conn:
                        conn.execute(text('ALTER TABLE users ADD COLUMN grade VARCHAR(20)'))
                        conn.commit()
                    
                if 'class_name' not in columns:
                    print("添加 class_name 列...")
                    with db.engine.connect() as conn:
                        conn.execute(text('ALTER TABLE users ADD COLUMN class_name VARCHAR(20)'))
                        conn.commit()
                    
                if 'school_type' not in columns:
                    print("添加 school_type 列...")
                    with db.engine.connect() as conn:
                        conn.execute(text('ALTER TABLE users ADD COLUMN school_type VARCHAR(20)'))
                        conn.commit()
                    
                if 'nickname' not in columns:
                    print("添加 nickname 列...")
                    with db.engine.connect() as conn:
                        conn.execute(text('ALTER TABLE users ADD COLUMN nickname VARCHAR(80)'))
                        conn.commit()
                    
                print("迁移完成")
            except Exception as e:
                print(f"迁移过程中出错: {e}")
                print("可能需要手动更新数据库表结构")

if __name__ == "__main__":
    migrate_users_table()