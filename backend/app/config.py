import os
from datetime import timedelta

class Config:
    # 数据库配置
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'sqlite:///excel_scoring.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # JWT配置
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY') or 'excel-scoring-secret-key'
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=24)  # 24小时，延长过期时间
    JWT_ERROR_MESSAGE_KEY = 'message'  # 自定义错误消息键
    
    # 文件上传配置
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB
    
    # 项目根目录
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    
    # 文件存储目录
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
    TEMPLATE_FOLDER = os.path.join(BASE_DIR, 'templates')
    REPORT_FOLDER = os.path.join(BASE_DIR, 'reports')
    
    # 确保存储目录存在
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    os.makedirs(TEMPLATE_FOLDER, exist_ok=True)
    os.makedirs(REPORT_FOLDER, exist_ok=True)

class DevelopmentConfig(Config):
    DEBUG = True

class ProductionConfig(Config):
    DEBUG = False

config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}