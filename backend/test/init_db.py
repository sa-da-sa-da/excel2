from app import create_app, db
import os

def init_db():
    # 设置数据库路径
    db_path = os.path.join(os.path.dirname(__file__), 'excel_scoring.db')
    print(f"数据库路径: {db_path}")
    
    app = create_app()
    with app.app_context():
        print("创建数据库表...")
        # 导入所有模型
        from app import models
        print("导入模型完成")
        
        # 检查数据库连接
        print(f"数据库URI: {db.engine.url}")
        
        # 创建所有表
        db.create_all()
        print("数据库表创建完成")
        
        # 检查表是否创建成功
        try:
            inspector = db.inspect(db.engine)
            tables = inspector.get_table_names()
            print(f"已创建的表: {tables}")
        except Exception as e:
            print(f"检查表时出错: {e}")

if __name__ == "__main__":
    init_db()