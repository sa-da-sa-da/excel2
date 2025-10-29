import sqlite3

# 连接到数据库
conn = sqlite3.connect('instance/excel_scoring.db')
cursor = conn.cursor()

# 检查assignments表是否存在
cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='assignments'")
result = cursor.fetchone()
print('Table exists:', result)

# 如果表存在，查看表结构
if result:
    cursor.execute('PRAGMA table_info(assignments)')
    columns = cursor.fetchall()
    print('Columns:')
    for col in columns:
        print(f'  {col[1]} ({col[2]})')

# 检查是否有数据
if result:
    cursor.execute('SELECT COUNT(*) FROM assignments')
    count = cursor.fetchone()[0]
    print(f'Number of assignments: {count}')
    
    if count > 0:
        # 查看第一条记录
        cursor.execute('SELECT * FROM assignments LIMIT 1')
        first_record = cursor.fetchone()
        print('First record:', first_record)

conn.close()