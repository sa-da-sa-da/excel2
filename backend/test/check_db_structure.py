import sqlite3
import os

# 连接到数据库
db_path = os.path.join('instance', 'excel_scoring.db')
print(f"数据库文件: {db_path}\n")

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# 检查scoring_points表结构
print("Scoring_points表结构:")
cursor.execute("PRAGMA table_info(scoring_points)")
for row in cursor.fetchall():
    print(row)

# 检查scoring_points表数据示例
print("\nScoring_points表数据示例(前5条):")
cursor.execute("SELECT * FROM scoring_points LIMIT 5")
for row in cursor.fetchall():
    print(row)

# 检查scoring_items表结构
print("\nScoring_items表结构:")
cursor.execute("PRAGMA table_info(scoring_items)")
for row in cursor.fetchall():
    print(row)

# 检查scoring_item_points表结构
print("\nScoring_item_points表结构:")
cursor.execute("PRAGMA table_info(scoring_item_points)")
for row in cursor.fetchall():
    print(row)

# 检查templates表结构
print("\nTemplates表结构:")
cursor.execute("PRAGMA table_info(templates)")
for row in cursor.fetchall():
    print(row)

# 检查templates表数据示例
print("\nTemplates表数据示例(前5条):")
cursor.execute("SELECT * FROM templates LIMIT 5")
for row in cursor.fetchall():
    print(row)

conn.close()