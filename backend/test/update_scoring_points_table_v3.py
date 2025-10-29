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
    
    # 检查是否需要添加新字段
    column_names = [col[1] for col in current_columns]
    
    # 添加is_auto字段（如果不存在）
    if 'is_auto' not in column_names:
        try:
            cursor.execute("ALTER TABLE scoring_points ADD COLUMN is_auto BOOLEAN DEFAULT 0")
            print("添加is_auto字段成功")
        except Exception as e:
            print(f"添加is_auto字段失败: {e}")
    
    # 添加auto_criteria字段（如果不存在）
    if 'auto_criteria' not in column_names:
        try:
            cursor.execute("ALTER TABLE scoring_points ADD COLUMN auto_criteria JSON")
            print("添加auto_criteria字段成功")
        except Exception as e:
            print(f"添加auto_criteria字段失败: {e}")
    
    # 添加updated_at字段（如果不存在）
    if 'updated_at' not in column_names:
        try:
            cursor.execute("ALTER TABLE scoring_points ADD COLUMN updated_at DATETIME")
            print("添加updated_at字段成功")
        except Exception as e:
            print(f"添加updated_at字段失败: {e}")
    
    conn.commit()
    conn.close()
    print("数据库更新完成")

if __name__ == "__main__":
    update_scoring_points_table()