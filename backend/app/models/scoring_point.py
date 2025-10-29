from .. import db

class ScoringPoint(db.Model):
    """
    评分点模型
    用于定义模板中的评分点
    """
    __tablename__ = 'scoring_points'
    
    id = db.Column(db.Integer, primary_key=True)
    template_id = db.Column(db.Integer, db.ForeignKey('templates.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)  # 评分点名称
    description = db.Column(db.Text)  # 评分点描述
    points = db.Column(db.Float, nullable=False, default=1.0)  # 分值
    category = db.Column(db.String(50))  # 分类（如：数据录入、公式函数、格式设置等）
    criteria = db.Column(db.Text)  # 评分标准描述
    order_index = db.Column(db.Integer, default=0)  # 排序索引
    is_active = db.Column(db.Boolean, default=True)  # 是否启用
    is_auto = db.Column(db.Boolean, default=False)  # 是否为自动识别的评分点
    auto_criteria = db.Column(db.JSON)  # 自动评分点的判断标准
    cell_address = db.Column(db.String(50))  # 单元格地址（如：Sheet1!B11）
    difference_type = db.Column(db.String(50))  # 差异类型（公式、数值、格式等）
    question_content = db.Column(db.Text)  # 题目内容
    answer_content = db.Column(db.Text)  # 答案内容
    created_at = db.Column(db.DateTime, nullable=False, default=db.func.current_timestamp())
    updated_at = db.Column(db.DateTime, nullable=False, default=db.func.current_timestamp(), onupdate=db.func.current_timestamp())
    
    # 关联关系
    template = db.relationship('Template', backref=db.backref('scoring_points', lazy=True, order_by='ScoringPoint.order_index'))
    
    def to_dict(self):
        return {
            'id': self.id,
            'template_id': self.template_id,
            'name': self.name,
            'description': self.description,
            'points': self.points,
            'category': self.category,
            'criteria': self.criteria,
            'order_index': self.order_index,
            'is_active': self.is_active,
            'is_auto': self.is_auto,
            'auto_criteria': self.auto_criteria,
            'cell_address': self.cell_address,
            'difference_type': self.difference_type,
            'question_content': self.question_content,
            'answer_content': self.answer_content,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

class ScoringItem(db.Model):
    """
    得分项模型
    用于将多个评分点组合为一个得分项
    """
    __tablename__ = 'scoring_items'
    
    id = db.Column(db.Integer, primary_key=True)
    template_id = db.Column(db.Integer, db.ForeignKey('templates.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)  # 得分项名称
    description = db.Column(db.Text)  # 得分项描述
    total_points = db.Column(db.Float, nullable=False, default=0.0)  # 总分
    order_index = db.Column(db.Integer, default=0)  # 排序索引
    is_active = db.Column(db.Boolean, default=True)  # 是否启用
    created_at = db.Column(db.DateTime, nullable=False, default=db.func.current_timestamp())
    updated_at = db.Column(db.DateTime, nullable=False, default=db.func.current_timestamp(), onupdate=db.func.current_timestamp())
    
    # 关联关系
    template = db.relationship('Template', backref=db.backref('scoring_items', lazy=True, order_by='ScoringItem.order_index'))
    
    def to_dict(self):
        return {
            'id': self.id,
            'template_id': self.template_id,
            'name': self.name,
            'description': self.description,
            'total_points': self.total_points,
            'order_index': self.order_index,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

class ScoringItemPoint(db.Model):
    """
    得分项与评分点关联模型
    用于记录得分项包含的评分点及其分值占比
    """
    __tablename__ = 'scoring_item_points'
    
    id = db.Column(db.Integer, primary_key=True)
    scoring_item_id = db.Column(db.Integer, db.ForeignKey('scoring_items.id'), nullable=False)
    scoring_point_id = db.Column(db.Integer, db.ForeignKey('scoring_points.id'), nullable=False)
    points = db.Column(db.Float, nullable=False, default=0.0)  # 该评分点在得分项中的分值
    order_index = db.Column(db.Integer, default=0)  # 排序索引
    created_at = db.Column(db.DateTime, nullable=False, default=db.func.current_timestamp())
    
    # 关联关系
    scoring_item = db.relationship('ScoringItem', backref=db.backref('scoring_item_points', lazy=True, order_by='ScoringItemPoint.order_index'))
    scoring_point = db.relationship('ScoringPoint')
    
    def to_dict(self):
        return {
            'id': self.id,
            'scoring_item_id': self.scoring_item_id,
            'scoring_point_id': self.scoring_point_id,
            'points': self.points,
            'order_index': self.order_index,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'scoring_point': self.scoring_point.to_dict() if self.scoring_point else None
        }