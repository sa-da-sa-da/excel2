from .. import db
from werkzeug.security import generate_password_hash, check_password_hash

class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)  # 账号
    nickname = db.Column(db.String(80))  # 昵称
    password_hash = db.Column(db.String(120), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='student')  # admin, teacher, student
    school = db.Column(db.String(100))  # 学校
    grade = db.Column(db.String(20))    # 年级
    class_name = db.Column(db.String(20))  # 班级
    school_type = db.Column(db.String(20))  # 学校类型（高中、初中、小学等）
    created_at = db.Column(db.DateTime, nullable=False, default=db.func.current_timestamp())
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'nickname': self.nickname,
            'role': self.role,
            'school': self.school,
            'grade': self.grade,
            'class_name': self.class_name,
            'school_type': self.school_type,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }