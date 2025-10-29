from .. import db

class Submission(db.Model):
    __tablename__ = 'submissions'
    
    id = db.Column(db.Integer, primary_key=True)
    assignment_id = db.Column(db.Integer, db.ForeignKey('assignments.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    file_id = db.Column(db.Integer, db.ForeignKey('student_files.id'), nullable=False)
    submitted_at = db.Column(db.DateTime, nullable=False, default=db.func.current_timestamp())
    status = db.Column(db.String(20), nullable=False, default='pending')  # pending, processed, error
    
    # 关联关系
    assignment = db.relationship('Assignment', backref=db.backref('submissions', lazy=True))
    user = db.relationship('User', backref=db.backref('submissions', lazy=True))
    student_file = db.relationship('StudentFile', backref=db.backref('submissions', lazy=True))
    
    def to_dict(self):
        return {
            'id': self.id,
            'assignment_id': self.assignment_id,
            'user_id': self.user_id,
            'file_id': self.file_id,
            'submitted_at': self.submitted_at.isoformat() if self.submitted_at else None,
            'status': self.status
        }