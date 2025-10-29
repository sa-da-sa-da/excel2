import os
import sys
from app import create_app, db
from app.models.template import Template
from sqlalchemy import text

def migrate_templates_table():
    app = create_app()
    with app.app_context():
        # 检查表是否存在
        if not db.inspect(db.engine).has_table('templates'):
            print("表 templates 不存在，创建新表...")
            db.create_all()
            print("表创建完成")
        else:
            print("表 templates 已存在，检查列...")
            # 获取当前表结构
            inspector = db.inspect(db.engine)
            columns = [col['name'] for col in inspector.get_columns('templates')]
            print(f"当前列: {columns}")
            
            # 检查是否需要重新创建表（如果存在旧的filename列）
            if 'filename' in columns:
                print("检测到旧的表结构，需要重新创建表...")
                try:
                    # 由于SQLite不支持直接删除列，我们需要重新创建表
                    # 1. 创建新表
                    with db.engine.connect() as conn:
                        conn.execute(text('''
                            CREATE TABLE templates_new (
                                id INTEGER NOT NULL PRIMARY KEY,
                                original_filename VARCHAR(100) NOT NULL,
                                unique_filename VARCHAR(100) NOT NULL,
                                file_path VARCHAR(200) NOT NULL,
                                description TEXT,
                                created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
                            )
                        '''))
                        
                        # 2. 复制数据（如果有的话）
                        conn.execute(text('''
                            INSERT INTO templates_new (id, original_filename, unique_filename, file_path, description, created_at)
                            SELECT id, filename as original_filename, filename as unique_filename, file_path, description, created_at
                            FROM templates
                        '''))
                        
                        # 3. 删除旧表
                        conn.execute(text('DROP TABLE templates'))
                        
                        # 4. 重命名新表
                        conn.execute(text('ALTER TABLE templates_new RENAME TO templates'))
                        
                        conn.commit()
                    
                    print("表结构更新完成")
                except Exception as e:
                    print(f"重新创建表过程中出错: {e}")
            else:
                # 检查是否需要添加新列
                try:
                    if 'original_filename' not in columns:
                        print("添加 original_filename 列...")
                        with db.engine.connect() as conn:
                            conn.execute(text('ALTER TABLE templates ADD COLUMN original_filename VARCHAR(100)'))
                            conn.commit()
                        
                    if 'unique_filename' not in columns:
                        print("添加 unique_filename 列...")
                        with db.engine.connect() as conn:
                            conn.execute(text('ALTER TABLE templates ADD COLUMN unique_filename VARCHAR(100)'))
                            conn.commit()
                        
                    print("迁移完成")
                except Exception as e:
                    print(f"迁移过程中出错: {e}")
                    print("可能需要手动更新数据库表结构")

if __name__ == "__main__":
    migrate_templates_table()