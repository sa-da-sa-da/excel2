from app import create_app
from app.models.user import User
from app import db

# 创建Flask应用上下文
app = create_app()

with app.app_context():
    # 检查是否已存在管理员用户
    admin = User.query.filter_by(username='admin').first()
    
    if not admin:
        # 创建管理员用户
        admin = User(username='admin', role='admin')
        admin.set_password('admin123')  # 默认密码
        
        db.session.add(admin)
        db.session.commit()
        
        print("管理员用户创建成功！")
        print("用户名: admin")
        print("密码: admin123")
        print("请使用此账户登录系统")
    else:
        print("管理员用户已存在")
        print("用户名: admin")