from .. import db
from .task_file import TaskFile
from .template import Template

class Assignment(db.Model):
    __tablename__ = 'assignments'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    template_id = db.Column(db.Integer, db.ForeignKey('templates.id'), nullable=False)  # 模板文件ID
    task_file_id = db.Column(db.Integer, db.ForeignKey('templates.id'))  # 任务文件ID（可选）
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=db.func.current_timestamp())
    deadline = db.Column(db.DateTime)
    target_type = db.Column(db.String(20), default='all')  # 发布目标类型：all, school, grade, class, student
    target_id = db.Column(db.Integer)  # 发布目标ID（根据target_type确定具体含义）
    
    # 关联关系
    template = db.relationship('Template', foreign_keys=[template_id], backref=db.backref('template_assignments', lazy=True))
    task_file = db.relationship('Template', foreign_keys=[task_file_id], backref=db.backref('task_file_assignments', lazy=True))
    creator = db.relationship('User', backref=db.backref('created_assignments', lazy=True))
    
    def to_dict(self):
        # 获取任务文件信息
        task_file_info = None
        task_file_id = self.task_file_id
        
        # 如果任务直接关联了任务文件
        if self.task_file_id and self.task_file_id != 0:
            # 首先尝试从TaskFile表查找
            task_file = TaskFile.query.get(self.task_file_id)
            # 如果找不到，尝试从Template表查找
            if not task_file:
                task_file = Template.query.filter_by(id=self.task_file_id, file_type='task_file').first()
            if task_file:
                task_file_info = task_file.to_dict()
        # 如果任务没有直接关联任务文件，但模板有关联的任务文件
        elif self.template and self.template.task_file_id:
            task_file_id = self.template.task_file_id
            task_file = TaskFile.query.get(self.template.task_file_id)
            # 如果找不到，尝试从Template表查找
            if not task_file:
                task_file = Template.query.filter_by(id=self.template.task_file_id, file_type='task_file').first()
            if task_file:
                task_file_info = task_file.to_dict()
        
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'template_id': self.template_id,
            'task_file_id': task_file_id if task_file_id else None,
            'created_by': self.created_by,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'deadline': self.deadline.isoformat() if self.deadline else None,
            'target_type': self.target_type,
            'target_id': self.target_id,
            'template': self.template.to_dict() if self.template else None,
            'task_file': task_file_info
        }