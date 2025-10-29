import sqlite3
import os

# 获取数据库路径
db_path = os.path.join(os.path.dirname(__file__), 'instance', 'excel_scoring.db')
print(f"数据库路径: {db_path}")

# 检查文件是否存在
if not os.path.exists(db_path):
    print("数据库文件不存在")
    exit(1)

# 连接数据库
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# 获取所有表名
cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = cursor.fetchall()

print("\n数据库中的表:")
for table in tables:
    print(f"- {table[0]}")

# 获取每个表的结构
for table in tables:
    print(f"\n表 {table[0]} 的结构:")
    cursor.execute(f"PRAGMA table_info({table[0]});")
    columns = cursor.fetchall()
    for column in columns:
        print(f"  {column[1]} ({column[2]})")
        if column[3] == 1:
            print(f"    NOT NULL")
        if column[5] == 1:
            print(f"    PRIMARY KEY")

conn.close()