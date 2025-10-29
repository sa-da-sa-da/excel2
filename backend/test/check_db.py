import sqlite3
import os

# 连接到正确的数据库文件
db_file = os.path.join('instance', 'excel_scoring.db')
print(f"数据库文件: {db_file}")

# 检查文件是否存在
if os.path.exists(db_file):
    print(f"数据库文件存在，大小: {os.path.getsize(db_file)} 字节")
else:
    print("数据库文件不存在")
    exit(1)
    
# 连接到数据库
conn = sqlite3.connect(db_file)
cursor = conn.cursor()

# 查看所有表
print("\n数据库中的所有表:")
try:
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = cursor.fetchall()
    for table in tables:
        print(table[0])
except Exception as e:
    print(f"查询表列表出错: {e}")

# 查看templates表结构
print("\nTemplates表结构:")
try:
    cursor.execute("PRAGMA table_info(templates)")
    for row in cursor.fetchall():
        print(row)
except Exception as e:
    print(f"查询templates表结构出错: {e}")

print("\nScoring_points表结构:")
try:
    cursor.execute("PRAGMA table_info(scoring_points)")
    for row in cursor.fetchall():
        print(row)
except Exception as e:
    print(f"查询scoring_points表结构出错: {e}")

# 查看templates表中的数据
print("\nTemplates表数据:")
try:
    cursor.execute("SELECT * FROM templates")
    for row in cursor.fetchall():
        print(row)
except Exception as e:
    print(f"查询templates表数据出错: {e}")

# 查看scoring_points表中的数据
print("\nScoring_points表数据:")
try:
    cursor.execute("SELECT * FROM scoring_points")
    for row in cursor.fetchall():
        print(row)
except Exception as e:
    print(f"查询scoring_points表数据出错: {e}")

conn.close()