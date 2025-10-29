from .. import db

class TaskFile(db.Model):
    __tablename__ = 'task_files'
    
    id = db.Column(db.Integer, primary_key=True)
    original_filename = db.Column(db.String(100), nullable=False)  # 原始文件名
    unique_filename = db.Column(db.String(100), nullable=False)   # 系统生成的唯一文件名
    file_path = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    uploaded_at = db.Column(db.DateTime, nullable=False, default=db.func.current_timestamp())
    uploaded_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)  # 上传者
    
    # 关联关系
    uploader = db.relationship('User', backref=db.backref('task_files', lazy=True))
    
    def to_dict(self):
        return {
            'id': self.id,
            'original_filename': self.original_filename,
            'unique_filename': self.unique_filename,
            'file_path': self.file_path,
            'description': self.description,
            'uploaded_at': self.uploaded_at.isoformat() if self.uploaded_at else None,
            'uploaded_by': self.uploaded_by
        }