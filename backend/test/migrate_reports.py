import os
import sys
from app import create_app, db
from app.models.report import Report
from sqlalchemy import text

def migrate_reports_table():
    app = create_app()
    with app.app_context():
        # 检查表是否存在
        if not db.inspect(db.engine).has_table('reports'):
            print("表 reports 不存在，创建新表...")
            db.create_all()
            print("表创建完成")
        else:
            print("表 reports 已存在，检查列...")
            # 获取当前表结构
            inspector = db.inspect(db.engine)
            columns = [col['name'] for col in inspector.get_columns('reports')]
            print(f"当前列: {columns}")
            
            # 检查是否需要添加新列
            try:
                if 'assignment_id' not in columns:
                    print("添加 assignment_id 列...")
                    with db.engine.connect() as conn:
                        conn.execute(text('ALTER TABLE reports ADD COLUMN assignment_id INTEGER'))
                        conn.commit()
                    
                if 'is_hidden' not in columns:
                    print("添加 is_hidden 列...")
                    with db.engine.connect() as conn:
                        conn.execute(text('ALTER TABLE reports ADD COLUMN is_hidden BOOLEAN DEFAULT 0'))
                        conn.commit()
                    
                print("迁移完成")
            except Exception as e:
                print(f"迁移过程中出错: {e}")
                print("可能需要手动更新数据库表结构")

if __name__ == "__main__":
    migrate_reports_table()