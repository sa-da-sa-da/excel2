import os
import sys
from app import create_app, db
from app.models.assignment import Assignment
from app.models.task_file import TaskFile
from sqlalchemy import text

def migrate_assignments_table():
    app = create_app()
    with app.app_context():
        # 创建任务文件表
        if not db.inspect(db.engine).has_table('task_files'):
            print("创建任务文件表...")
            db.create_all()
            print("任务文件表创建完成")
        
        # 检查assignments表
        if db.inspect(db.engine).has_table('assignments'):
            print("表 assignments 已存在，检查列...")
            # 获取当前表结构
            inspector = db.inspect(db.engine)
            columns = [col['name'] for col in inspector.get_columns('assignments')]
            print(f"当前列: {columns}")
            
            # 检查是否需要添加task_file_id列
            try:
                if 'task_file_id' not in columns:
                    print("添加 task_file_id 列...")
                    with db.engine.connect() as conn:
                        conn.execute(text('ALTER TABLE assignments ADD COLUMN task_file_id INTEGER'))
                        conn.commit()
                    print("task_file_id 列添加完成")
                else:
                    print("task_file_id 列已存在")
            except Exception as e:
                print(f"添加 task_file_id 列时出错: {e}")
        else:
            print("表 assignments 不存在，创建新表...")
            db.create_all()
            print("表 assignments 创建完成")

if __name__ == "__main__":
    migrate_assignments_table()