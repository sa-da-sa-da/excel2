import sqlite3
import os

def update_scoring_points_table():
    # 连接到正确的数据库文件
    db_file = os.path.join('instance', 'excel_scoring.db')
    print(f"数据库文件: {db_file}")
    
    # 检查文件是否存在
    if not os.path.exists(db_file):
        print("数据库文件不存在")
        return
    
    # 连接到数据库
    conn = sqlite3.connect(db_file)
    cursor = conn.cursor()
    
    # 检查当前表结构
    print("当前Scoring_points表结构:")
    cursor.execute("PRAGMA table_info(scoring_points)")
    current_columns = cursor.fetchall()
    for col in current_columns:
        print(col)
    
    # 检查是否需要更新表结构
    column_names = [col[1] for col in current_columns]
    
    # 如果有assignment_id字段，需要重新创建表
    if 'assignment_id' in column_names:
        print("需要重新创建表结构...")
        
        # 由于SQLite不支持直接修改表结构，我们需要：
        # 1. 创建新表
        # 2. 复制数据
        # 3. 删除旧表
        # 4. 重命名新表
        
        # 创建新表，基于当前模型定义
        create_table_sql = """
        CREATE TABLE scoring_points_new (
            id INTEGER NOT NULL PRIMARY KEY,
            template_id INTEGER,
            name VARCHAR(100) NOT NULL,
            description TEXT,
            points FLOAT NOT NULL DEFAULT 1.0,
            category VARCHAR(50),
            criteria TEXT,
            order_index INTEGER DEFAULT 0,
            is_active BOOLEAN DEFAULT 1,
            created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
        """
        cursor.execute(create_table_sql)
        
        # 复制数据（只复制需要的字段）
        cursor.execute("""
        INSERT INTO scoring_points_new 
        (id, template_id, name, description, points, category, criteria, order_index, is_active, created_at)
        SELECT id, template_id, name, description, points, category, criteria, order_index, is_active, created_at
        FROM scoring_points
        WHERE template_id IS NOT NULL
        """)
        
        # 删除旧表
        cursor.execute("DROP TABLE scoring_points")
        
        # 重命名新表
        cursor.execute("ALTER TABLE scoring_points_new RENAME TO scoring_points")
        
        print("表结构更新完成")
    
    # 添加template_id字段索引（如果不存在）
    try:
        # 检查索引是否已存在
        cursor.execute("SELECT name FROM sqlite_master WHERE type='index' AND name='idx_scoring_points_template_id'")
        if not cursor.fetchone():
            cursor.execute("CREATE INDEX idx_scoring_points_template_id ON scoring_points(template_id)")
            print("创建template_id索引成功")
        else:
            print("template_id索引已存在")
    except Exception as e:
        print(f"创建索引失败: {e}")
    
    conn.commit()
    conn.close()
    print("数据库更新完成")

if __name__ == "__main__":
    update_scoring_points_table()