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
    
    # 添加cell_address字段（如果不存在）
    if 'cell_address' not in column_names:
        try:
            cursor.execute("ALTER TABLE scoring_points ADD COLUMN cell_address VARCHAR(50)")
            print("添加cell_address字段成功")
        except Exception as e:
            print(f"添加cell_address字段失败: {e}")
    
    # 添加difference_type字段（如果不存在）
    if 'difference_type' not in column_names:
        try:
            cursor.execute("ALTER TABLE scoring_points ADD COLUMN difference_type VARCHAR(50)")
            print("添加difference_type字段成功")
        except Exception as e:
            print(f"添加difference_type字段失败: {e}")
    
    # 添加question_content字段（如果不存在）
    if 'question_content' not in column_names:
        try:
            cursor.execute("ALTER TABLE scoring_points ADD COLUMN question_content TEXT")
            print("添加question_content字段成功")
        except Exception as e:
            print(f"添加question_content字段失败: {e}")
    
    # 添加answer_content字段（如果不存在）
    if 'answer_content' not in column_names:
        try:
            cursor.execute("ALTER TABLE scoring_points ADD COLUMN answer_content TEXT")
            print("添加answer_content字段成功")
        except Exception as e:
            print(f"添加answer_content字段失败: {e}")
    
    conn.commit()
    conn.close()
    print("数据库更新完成")

if __name__ == "__main__":
    update_scoring_points_table()