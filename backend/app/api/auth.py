from flask import request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from .. import db
from ..models.user import User
from . import api_bp

@api_bp.route('/auth/login', methods=['POST'])
def login():
    data = request.get_json()
    
    # 验证输入
    if not data or not data.get('username') or not data.get('password'):
        return jsonify({'message': '账号和密码不能为空'}), 400
    
    # 查找用户
    user = User.query.filter_by(username=data['username']).first()
    
    # 验证密码
    if user and user.check_password(data['password']):
        # 创建访问令牌，确保identity是整数类型
        access_token = create_access_token(identity=str(user.id))  # 转换为字符串
        return jsonify({
            'access_token': access_token,
            'user': user.to_dict()
        }), 200
    
    return jsonify({'message': '账号或密码错误'}), 401

@api_bp.route('/auth/logout', methods=['POST'])
@jwt_required()
def logout():
    # JWT令牌失效由前端处理
    return jsonify({'message': '登出成功'}), 200