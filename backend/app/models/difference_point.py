from .. import db

class DifferencePoint(db.Model):
    """
    差异点模型
    用于存储模板文件和任务文件之间的差异点，供教师选择组成评分点
    """
    __tablename__ = 'difference_points'
    
    id = db.Column(db.Integer, primary_key=True)
    assignment_id = db.Column(db.Integer, db.ForeignKey('assignments.id'), nullable=False)
    type = db.Column(db.String(50), nullable=False)  # 差异类型（如：missing_sheet, extra_sheet, cell_value, cell_format等）
    sheet_name = db.Column(db.String(100))  # 工作表名称
    cell_address = db.Column(db.String(20))  # 单元格地址
    description = db.Column(db.Text, nullable=False)  # 差异描述
    template_value = db.Column(db.Text)  # 模板值
    task_value = db.Column(db.Text)  # 任务值
    is_selected = db.Column(db.Boolean, default=False)  # 是否已被选中组成评分点
    created_at = db.Column(db.DateTime, nullable=False, default=db.func.current_timestamp())
    
    # 关联关系
    assignment = db.relationship('Assignment', backref=db.backref('difference_points', lazy=True))
    
    def to_dict(self):
        return {
            'id': self.id,
            'assignment_id': self.assignment_id,
            'type': self.type,
            'sheet_name': self.sheet_name,
            'cell_address': self.cell_address,
            'description': self.description,
            'template_value': self.template_value,
            'task_value': self.task_value,
            'is_selected': self.is_selected,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }