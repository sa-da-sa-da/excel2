from .. import db

class Template(db.Model):
    __tablename__ = 'templates'
    
    id = db.Column(db.Integer, primary_key=True)
    original_filename = db.Column(db.String(100), nullable=False)  # 原始文件名
    unique_filename = db.Column(db.String(100), nullable=False)   # 系统生成的唯一文件名
    file_path = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    file_type = db.Column(db.String(20), default='template')  # 文件类型：template 或 task_file
    task_file_id = db.Column(db.Integer, db.ForeignKey('templates.id'))  # 关联的任务文件ID
    created_at = db.Column(db.DateTime, nullable=False, default=db.func.current_timestamp())
    
    # 自关联关系
    task_file = db.relationship('Template', remote_side=[id], backref=db.backref('template_file', uselist=False))
    
    def to_dict(self):
        return {
            'id': self.id,
            'original_filename': self.original_filename,
            'unique_filename': self.unique_filename,
            'file_path': self.file_path,
            'description': self.description,
            'file_type': self.file_type,
            'task_file_id': self.task_file_id,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'task_file': self.task_file.to_dict() if self.task_file is not None else None
        }