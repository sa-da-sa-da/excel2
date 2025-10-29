from functools import wraps
from flask import jsonify
from flask_jwt_extended import get_jwt_identity
from . import db
from ..models.user import User

def admin_required(f):
    """
    管理员权限验证装饰器
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        current_user_id = get_jwt_identity()
        user = User.query.get(current_user_id)
        if not user or user.role != 'admin':
            return jsonify({'message': '需要管理员权限'}), 403
        return f(*args, **kwargs)
    return decorated_function

def get_current_user():
    """
    获取当前登录用户
    """
    current_user_id = get_jwt_identity()
    return User.query.get(current_user_id)