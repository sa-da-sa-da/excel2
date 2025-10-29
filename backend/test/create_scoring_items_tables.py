import sqlite3
import os

def create_scoring_items_tables():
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
    
    # 创建scoring_items表
    try:
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS scoring_items (
            id INTEGER NOT NULL PRIMARY KEY,
            template_id INTEGER,
            name VARCHAR(100) NOT NULL,
            description TEXT,
            total_points FLOAT NOT NULL DEFAULT 0.0,
            order_index INTEGER DEFAULT 0,
            is_active BOOLEAN DEFAULT 1,
            created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
        """)
        print("创建scoring_items表成功")
    except Exception as e:
        print(f"创建scoring_items表失败: {e}")
    
    # 创建scoring_item_points表
    try:
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS scoring_item_points (
            id INTEGER NOT NULL PRIMARY KEY,
            scoring_item_id INTEGER NOT NULL,
            scoring_point_id INTEGER NOT NULL,
            points FLOAT NOT NULL DEFAULT 0.0,
            order_index INTEGER DEFAULT 0,
            created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
        """)
        print("创建scoring_item_points表成功")
    except Exception as e:
        print(f"创建scoring_item_points表失败: {e}")
    
    # 为新表添加索引
    try:
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_scoring_items_template_id ON scoring_items(template_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_scoring_item_points_item_id ON scoring_item_points(scoring_item_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_scoring_item_points_point_id ON scoring_item_points(scoring_point_id)")
        print("创建索引成功")
    except Exception as e:
        print(f"创建索引失败: {e}")
    
    conn.commit()
    conn.close()
    print("数据库表创建完成")

if __name__ == "__main__":
    create_scoring_items_tables()