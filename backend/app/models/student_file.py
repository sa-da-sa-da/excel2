from .. import db

class StudentFile(db.Model):
    __tablename__ = 'student_files'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    original_filename = db.Column(db.String(100), nullable=False)  # 原始文件名
    unique_filename = db.Column(db.String(100), nullable=False)   # 系统生成的唯一文件名
    file_path = db.Column(db.String(200), nullable=False)
    uploaded_at = db.Column(db.DateTime, nullable=False, default=db.func.current_timestamp())
    
    # 关联用户
    user = db.relationship('User', backref=db.backref('student_files', lazy=True))
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'original_filename': self.original_filename,
            'unique_filename': self.unique_filename,
            'file_path': self.file_path,
            'uploaded_at': self.uploaded_at.isoformat() if self.uploaded_at else None
        }