from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from .config import config

# 初始化扩展
db = SQLAlchemy()
jwt = JWTManager()

def create_app(config_name='default'):
    app = Flask(__name__)
    
    # 加载配置
    app.config.from_object(config[config_name])
    
    # 启用CORS - 支持特定的前端域名
    CORS(app, resources={
        r"/api/*": {
            "origins": ["http://localhost:5175", "http://localhost:5177", "http://127.0.0.1:5175", "http://127.0.0.1:5177"],
            "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
            "allow_headers": ["Content-Type", "Authorization"]
        }
    })
    
    # 配置JSON解析
    app.config['JSON_AS_ASCII'] = False
    app.config['JSON_SORT_KEYS'] = False
    
    # 初始化扩展
    db.init_app(app)
    jwt.init_app(app)
    
    # JWT错误处理
    @jwt.expired_token_loader
    def expired_token_callback(jwt_header, jwt_payload):
        return jsonify({'message': '令牌已过期'}), 401
    
    @jwt.invalid_token_loader
    def invalid_token_callback(error):
        return jsonify({'message': '无效的令牌'}), 401
    
    @jwt.unauthorized_loader
    def missing_token_callback(error):
        return jsonify({'message': '缺少访问令牌'}), 401
    
    @jwt.revoked_token_loader
    def revoked_token_callback(jwt_header, jwt_payload):
        return jsonify({'message': '令牌已被撤销'}), 401
    
    # 注册蓝图
    from .api import api_bp
    app.register_blueprint(api_bp, url_prefix='/api')
    
    # 创建数据库表
    with app.app_context():
        # 延迟导入所有模型
        from . import models
        db.create_all()
    
    # 添加请求处理前的钩子，用于调试
    @app.before_request
    def log_request_info():
        print(f"Request: {request.method} {request.url}")
        print(f"Headers: {request.headers}")
        if request.is_json:
            print(f"JSON Data: {request.get_json()}")
    
    # 添加错误处理，捕获422错误
    @app.errorhandler(422)
    def handle_unprocessable_entity(error):
        print(f"422 Error: {error}")
        return jsonify({'message': '请求数据格式不正确'}), 422
    
    return app