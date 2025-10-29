from .. import db

class Report(db.Model):
    __tablename__ = 'reports'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    template_id = db.Column(db.Integer, db.ForeignKey('templates.id'), nullable=False)
    file_id = db.Column(db.Integer, db.ForeignKey('student_files.id'), nullable=False)
    assignment_id = db.Column(db.Integer, db.ForeignKey('assignments.id'), nullable=False)  # 添加任务ID
    score_details = db.Column(db.JSON, nullable=False)  # 评分详情
    total_score = db.Column(db.Float, nullable=False)   # 总分
    report_path = db.Column(db.String(200), nullable=False)
    is_hidden = db.Column(db.Boolean, default=False)  # 是否隐藏
    generated_at = db.Column(db.DateTime, nullable=False, default=db.func.current_timestamp())
    
    # 关联关系
    user = db.relationship('User', backref=db.backref('reports', lazy=True))
    template = db.relationship('Template', backref=db.backref('reports', lazy=True))
    student_file = db.relationship('StudentFile', backref=db.backref('reports', lazy=True))
    assignment = db.relationship('Assignment', backref=db.backref('reports', lazy=True))  # 关联任务
    
    def is_completed(self):
        """判断任务是否完成（得分80%以上）"""
        return self.total_score >= 80.0
    
    def to_dict(self):
        result = {
            'id': self.id,
            'user_id': self.user_id,
            'template_id': self.template_id,
            'file_id': self.file_id,
            'assignment_id': self.assignment_id,
            'user': self.user.to_dict() if self.user else None,
            'template': self.template.to_dict() if self.template else None,
            'student_file': self.student_file.to_dict() if self.student_file else None,
            'assignment': self.assignment.to_dict() if self.assignment else None,
            'score_details': self.score_details,
            'total_score': self.total_score,
            'report_path': self.report_path,
            'is_hidden': self.is_hidden,
            'is_completed': self.is_completed(),  # 添加完成状态
            'generated_at': self.generated_at.isoformat() if self.generated_at else None
        }
        return result